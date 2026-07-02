"""Multi-source session discovery + parsing (Codex, Gemini).

Claude Code remains the primary source (handled in :mod:`parser`). This module
adds two more coding agents whose transcripts live on disk in different shapes:

* **Codex** — ``~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl``. Each line is a
  ``{type, timestamp, payload}`` envelope; ``session_meta`` carries id + cwd,
  ``response_item`` carries messages and tool calls.
* **Gemini CLI** — ``~/.gemini/tmp/<project>/chats/session-*.jsonl``. A header
  line carries the session id + timestamps; ``type: user|gemini`` lines carry
  messages. The real cwd lives in a sibling ``.project_root`` file.

Every parser emits the **same metadata + message dict shape** the Claude parser
does (see :mod:`parser`), so the store, stats, and frontend stay source-agnostic.
`source` is the discriminator and defaults to ``"claude"`` everywhere.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import List, Optional

from .parser import parse_full_conversation


# ---------------------------------------------------------------------------
# Discovery
# ---------------------------------------------------------------------------


def scan_codex_files() -> List[Path]:
    base = Path(os.path.expanduser("~/.codex/sessions"))
    if not base.exists():
        return []
    return sorted(base.rglob("rollout-*.jsonl"))


def scan_gemini_files() -> List[Path]:
    base = Path(os.path.expanduser("~/.gemini/tmp"))
    if not base.exists():
        return []
    return sorted(base.glob("*/chats/session-*.jsonl"))


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def _slug_path(path: str) -> str:
    """Encode an absolute cwd into a stable project slug (like Claude does)."""
    return (path or "").replace("/", "-").replace("\\", "-") or "unknown"


def _join_text(content) -> str:
    """Join text from a message ``content`` (str or list of ``{text}`` blocks)."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            b["text"] for b in content
            if isinstance(b, dict) and isinstance(b.get("text"), str)
        )
    return ""


def _is_system_text(t: str) -> bool:
    """True for Codex system/preamble user text that shouldn't become a title."""
    s = (t or "").lstrip()
    if not s:
        return True
    low = s[:64].lower()
    if s.startswith("<") and any(
        k in low for k in ("environment_context", "permissions", "user_instructions", "<system")
    ):
        return True
    if low.startswith("# agents.md") or "agents.md instructions" in low:
        return True
    if low.startswith("the following is the codex agent history"):
        return True
    return False


def _all_text(obj) -> str:
    """Recursively collect text from any JSONL line shape (claude/codex/gemini).

    Used by content search so a single walker matches every source.
    """
    out: List[str] = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "text" and isinstance(v, str):
                    out.append(v)
                elif k == "content" and isinstance(v, str):
                    out.append(v)
                else:
                    walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)

    walk(obj)
    return " ".join(out)


def _base_meta(**kw) -> dict:
    """Fill the full target metadata schema, defaulting non-Claude-only fields."""
    meta = {
        "total_cache_creation": 0,
        "total_cache_read": 0,
        "version": None,
        "estimated_cost_usd": 0.0,  # no reliable pricing for non-Claude models
    }
    meta.update(kw)
    return meta


# ---------------------------------------------------------------------------
# Codex
# ---------------------------------------------------------------------------


def parse_codex_metadata(filepath: Path) -> Optional[dict]:
    stem = filepath.stem
    # Fallback id when session_meta is absent: the full stem sans the
    # "rollout-" prefix (unique), not just the trailing UUID fragment.
    session_id = stem[len("rollout-"):] if stem.startswith("rollout-") else stem
    cwd = None
    title = None
    preview = None
    first_ts = last_ts = None
    models: set = set()
    user_n = asst_n = 0
    in_tok = out_tok = 0
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if not isinstance(obj, dict):
                    continue
                ts = obj.get("timestamp")
                if ts:
                    if first_ts is None:
                        first_ts = ts
                    last_ts = ts
                typ = obj.get("type")
                p = obj.get("payload", {}) or {}
                if typ == "session_meta":
                    session_id = p.get("id") or session_id
                    cwd = p.get("cwd") or cwd
                elif typ == "turn_context":
                    if p.get("model"):
                        models.add(p["model"])
                elif typ == "response_item" and p.get("type") == "message":
                    role = p.get("role")
                    if role == "user":
                        text = _join_text(p.get("content"))
                        if text and not _is_system_text(text):
                            user_n += 1
                            if title is None:
                                title = re.sub(r"\s+", " ", text).strip()[:120]
                                preview = re.sub(r"\s+", " ", text).strip()[:220]
                    elif role == "assistant":
                        asst_n += 1
                elif typ == "event_msg" and p.get("type") == "token_count":
                    # token_count carries cumulative `total_token_usage` and
                    # per-turn `last_token_usage`; sum the per-turn deltas so the
                    # total isn't multiplied by the number of events. `info` is
                    # null on rate-limit-only events.
                    info = p.get("info") or {}
                    lt = info.get("last_token_usage") or {}
                    in_tok += lt.get("input_tokens", 0) or 0
                    out_tok += lt.get("output_tokens", 0) or 0
    except (OSError, PermissionError):
        return None

    if user_n == 0 and asst_n == 0:
        return None
    return _base_meta(
        id=session_id,
        source="codex",
        project=("codex:" + _slug_path(cwd)) if cwd else "codex",
        project_path=cwd or "(unknown)",
        title=title or "(no title)",
        preview=preview or title or "(no title)",
        first_timestamp=first_ts,
        last_timestamp=last_ts,
        models=sorted(models) or ["codex"],
        total_input_tokens=in_tok,
        total_output_tokens=out_tok,
        user_messages=user_n,
        assistant_messages=asst_n,
        total_messages=user_n + asst_n,
        cwd=cwd,
        file_path=str(filepath),
    )


def parse_codex_full(filepath: Path) -> list:
    messages = []
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if not isinstance(obj, dict) or obj.get("type") != "response_item":
                    continue
                ts = obj.get("timestamp")
                p = obj.get("payload", {}) or {}
                ptype = p.get("type")
                if ptype == "message":
                    role = p.get("role")
                    if role not in ("user", "assistant"):
                        continue
                    text = _join_text(p.get("content"))
                    if not text or (role == "user" and _is_system_text(text)):
                        continue
                    messages.append({
                        "role": role,
                        "timestamp": ts,
                        "content": [{"type": "text", "text": text}],
                    })
                elif ptype in ("function_call", "local_shell_call", "custom_tool_call"):
                    name = p.get("name") or p.get("type")
                    args = p.get("arguments")
                    try:
                        args = json.loads(args) if isinstance(args, str) else (args or {})
                    except (json.JSONDecodeError, TypeError):
                        args = {"raw": str(args)[:2000]}
                    messages.append({
                        "role": "assistant",
                        "timestamp": ts,
                        "content": [{"type": "tool_use", "name": name, "id": p.get("call_id", ""), "input": args}],
                    })
                elif ptype in ("function_call_output", "custom_tool_call_output"):
                    out = p.get("output")
                    if isinstance(out, dict):
                        out = out.get("content") or json.dumps(out)
                    messages.append({
                        "role": "user",
                        "timestamp": ts,
                        "content": [{"type": "tool_result", "tool_use_id": p.get("call_id", ""), "content": str(out)[:5000]}],
                    })
    except (OSError, PermissionError):
        pass
    return messages


# ---------------------------------------------------------------------------
# Gemini
# ---------------------------------------------------------------------------


def parse_gemini_metadata(filepath: Path) -> Optional[dict]:
    project = filepath.parent.parent.name  # ~/.gemini/tmp/<project>/chats/session-*.jsonl
    # The real working directory is recorded next to the chats; needed so a
    # resume lands in the right project (Gemini sessions are directory-scoped).
    real_cwd = project
    try:
        pr = filepath.parent.parent / ".project_root"
        if pr.exists():
            real_cwd = pr.read_text(encoding="utf-8", errors="replace").strip() or project
    except (OSError, PermissionError):
        pass
    session_id = filepath.stem
    title = None
    preview = None
    first_ts = last_ts = None
    models: set = set()
    user_n = asst_n = 0
    in_tok = out_tok = cache_tok = 0
    seen_ids: set = set()
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if not isinstance(obj, dict):
                    continue
                if obj.get("sessionId"):
                    session_id = obj["sessionId"]
                    first_ts = first_ts or obj.get("startTime")
                    last_ts = obj.get("lastUpdated") or last_ts
                    continue
                if "$set" in obj:
                    if isinstance(obj["$set"], dict) and obj["$set"].get("lastUpdated"):
                        last_ts = obj["$set"]["lastUpdated"]
                    continue
                ts = obj.get("timestamp")
                if ts:
                    if first_ts is None:
                        first_ts = ts
                    last_ts = ts
                typ = obj.get("type")
                # One logical turn can span several JSONL lines sharing a single
                # `id` (text on one line, toolCalls on the next, each repeating
                # the same token snapshot). Count the turn + its tokens once.
                oid = obj.get("id")
                dup = oid is not None and oid in seen_ids
                if oid is not None:
                    seen_ids.add(oid)
                if typ == "user":
                    if not dup:
                        user_n += 1
                    if title is None:
                        text = _join_text(obj.get("content"))
                        if text:
                            title = re.sub(r"\s+", " ", text).strip()[:120]
                            preview = re.sub(r"\s+", " ", text).strip()[:220]
                elif typ == "gemini" and not dup:
                    asst_n += 1
                    if obj.get("model"):
                        models.add(obj["model"])
                    tk = obj.get("tokens") or {}
                    if isinstance(tk, dict):
                        in_tok += tk.get("input", 0) or 0
                        out_tok += tk.get("output", 0) or 0
                        cache_tok += tk.get("cached", 0) or 0
    except (OSError, PermissionError):
        return None

    if user_n == 0 and asst_n == 0:
        return None
    return _base_meta(
        id=session_id,
        source="gemini",
        project="gemini:" + real_cwd,
        project_path=real_cwd,
        title=title or "(no title)",
        preview=preview or title or "(no title)",
        first_timestamp=first_ts,
        last_timestamp=last_ts,
        models=sorted(models) or ["gemini"],
        total_input_tokens=in_tok,
        total_output_tokens=out_tok,
        total_cache_read=cache_tok,
        user_messages=user_n,
        assistant_messages=asst_n,
        total_messages=user_n + asst_n,
        cwd=real_cwd,
        file_path=str(filepath),
    )


def parse_gemini_full(filepath: Path) -> list:
    messages = []
    by_id: dict = {}  # id -> assistant entry, to merge fragments of one turn
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if not isinstance(obj, dict):
                    continue
                typ = obj.get("type")
                ts = obj.get("timestamp")
                oid = obj.get("id")
                if typ == "user":
                    text = _join_text(obj.get("content"))
                    if text:
                        messages.append({
                            "role": "user",
                            "timestamp": ts,
                            "content": [{"type": "text", "text": text}],
                        })
                elif typ == "gemini":
                    blocks = []
                    text = _join_text(obj.get("content"))
                    if text:
                        blocks.append({"type": "text", "text": text})
                    # Gemini "thinking" turns carry an empty content and the real
                    # reasoning in a thoughts[] array — surface it as thinking.
                    for th in obj.get("thoughts") or []:
                        if isinstance(th, dict):
                            subj = (th.get("subject") or "").strip()
                            desc = (th.get("description") or "").strip()
                            body = (subj + "\n" + desc).strip() if subj else desc
                            if body:
                                blocks.append({"type": "thinking", "text": body})
                    for tc in obj.get("toolCalls") or []:
                        if isinstance(tc, dict):
                            blocks.append({
                                "type": "tool_use",
                                "name": tc.get("name", "tool"),
                                "id": tc.get("id", ""),
                                "input": tc.get("args", tc.get("input", {})),
                            })
                    if not blocks:
                        continue
                    # Merge fragments of one logical turn (shared id) into one bubble.
                    if oid is not None and oid in by_id:
                        by_id[oid]["content"].extend(blocks)
                    else:
                        entry = {"role": "assistant", "timestamp": ts, "content": blocks}
                        if obj.get("model"):
                            entry["model"] = obj["model"]
                        messages.append(entry)
                        if oid is not None:
                            by_id[oid] = entry
    except (OSError, PermissionError):
        pass
    return messages


# ---------------------------------------------------------------------------
# Dispatch
# ---------------------------------------------------------------------------


def parse_full_for_source(filepath: Path, source: str) -> list:
    """Dispatch full-conversation parsing by source (defaults to Claude)."""
    if source == "codex":
        return parse_codex_full(filepath)
    if source == "gemini":
        return parse_gemini_full(filepath)
    return parse_full_conversation(filepath)
