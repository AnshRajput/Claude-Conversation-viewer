"""Tests for the multi-source (Codex + Gemini) parsers.

These use small synthetic fixtures that mirror the real on-disk formats, so the
suite is hermetic (no dependency on the developer's ~/.codex or ~/.gemini data).
"""

from __future__ import annotations

import json

from claude_conversation_viewer.parser import parse_conversation_metadata
from claude_conversation_viewer.sources import (
    parse_codex_metadata,
    parse_codex_full,
    parse_gemini_metadata,
    parse_gemini_full,
)


def _write(path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(o) for o in lines), encoding="utf-8")
    return path


# ── Codex ───────────────────────────────────────────────────────────────────


def _codex_lines():
    return [
        {"timestamp": "2026-05-02T16:00:00Z", "type": "session_meta",
         "payload": {"id": "codex-abc", "cwd": "/Users/x/proj"}},
        {"timestamp": "2026-05-02T16:00:01Z", "type": "turn_context",
         "payload": {"model": "gpt-5.5"}},
        {"timestamp": "2026-05-02T16:00:02Z", "type": "response_item",
         "payload": {"type": "message", "role": "user",
                     "content": [{"type": "input_text", "text": "hello codex"}]}},
        {"timestamp": "2026-05-02T16:00:03Z", "type": "response_item",
         "payload": {"type": "message", "role": "assistant",
                     "content": [{"type": "output_text", "text": "hi there"}]}},
        # Cumulative total climbs; per-turn deltas are what we must sum.
        {"timestamp": "2026-05-02T16:00:04Z", "type": "event_msg",
         "payload": {"type": "token_count", "info": {
             "total_token_usage": {"input_tokens": 100, "output_tokens": 10},
             "last_token_usage": {"input_tokens": 100, "output_tokens": 10}}}},
        {"timestamp": "2026-05-02T16:00:05Z", "type": "event_msg",
         "payload": {"type": "token_count", "info": {
             "total_token_usage": {"input_tokens": 250, "output_tokens": 25},
             "last_token_usage": {"input_tokens": 150, "output_tokens": 15}}}},
        # rate-limit-only event: info is null and must not crash.
        {"timestamp": "2026-05-02T16:00:06Z", "type": "event_msg",
         "payload": {"type": "token_count", "info": None}},
        {"timestamp": "2026-05-02T16:00:07Z", "type": "response_item",
         "payload": {"type": "function_call", "name": "shell",
                     "arguments": "{\"cmd\": \"ls\"}", "call_id": "c1"}},
        {"timestamp": "2026-05-02T16:00:08Z", "type": "response_item",
         "payload": {"type": "function_call_output", "output": "file.txt", "call_id": "c1"}},
    ]


def test_codex_metadata_token_totals_sum_per_turn(tmp_path):
    f = _write(tmp_path / "2026" / "05" / "02" / "rollout-x.jsonl", _codex_lines())
    m = parse_codex_metadata(f)
    assert m is not None
    # Per-turn deltas summed (100+150 / 10+15) — NOT cumulative (would be 350/35)
    # and NOT zero (the old top-level-key bug).
    assert m["total_input_tokens"] == 250
    assert m["total_output_tokens"] == 25


def test_codex_metadata_fields(tmp_path):
    f = _write(tmp_path / "rollout-x.jsonl", _codex_lines())
    m = parse_codex_metadata(f)
    assert m["source"] == "codex"
    assert m["id"] == "codex-abc"
    assert m["project"] == "codex:-Users-x-proj"   # namespaced like gemini
    assert m["project_path"] == "/Users/x/proj"
    assert m["models"] == ["gpt-5.5"]
    assert m["user_messages"] == 1
    assert m["assistant_messages"] == 1
    assert m["title"] == "hello codex"


def test_codex_full_blocks(tmp_path):
    f = _write(tmp_path / "rollout-x.jsonl", _codex_lines())
    msgs = parse_codex_full(f)
    types = [b["type"] for msg in msgs for b in msg["content"]]
    assert "text" in types and "tool_use" in types and "tool_result" in types
    tool = next(b for msg in msgs for b in msg["content"] if b["type"] == "tool_use")
    assert tool["name"] == "shell" and tool["input"] == {"cmd": "ls"}


# ── Gemini ──────────────────────────────────────────────────────────────────


def _gemini_session(tmp_path, project="proj", cwd="/Users/x/realproj"):
    (tmp_path / project).mkdir(parents=True, exist_ok=True)
    (tmp_path / project / ".project_root").write_text(cwd, encoding="utf-8")
    lines = [
        {"sessionId": "gem-1", "startTime": "2026-05-01T00:00:00Z",
         "lastUpdated": "2026-05-01T01:00:00Z", "kind": "main"},
        {"id": "u1", "timestamp": "2026-05-01T00:00:01Z", "type": "user",
         "content": [{"text": "hi gemini"}]},
        # One logical turn (g1) split across two lines that repeat the token snapshot.
        {"id": "g1", "timestamp": "2026-05-01T00:00:02Z", "type": "gemini",
         "content": [{"text": "hello"}], "model": "gemini-2.5",
         "tokens": {"input": 100, "output": 20, "cached": 5}},
        {"id": "g1", "timestamp": "2026-05-01T00:00:03Z", "type": "gemini",
         "content": "", "toolCalls": [{"name": "grep", "id": "t1", "args": {"q": "x"}}],
         "tokens": {"input": 100, "output": 20, "cached": 5}},
        # A thinking-only turn: empty content, reasoning in thoughts[].
        {"id": "g2", "timestamp": "2026-05-01T00:00:04Z", "type": "gemini",
         "content": "", "thoughts": [{"subject": "Plan", "description": "thinking..."}],
         "tokens": {"input": 50, "output": 5, "cached": 0}},
    ]
    return _write(tmp_path / project / "chats" / "session-x.jsonl", lines)


def test_gemini_metadata_dedups_by_id(tmp_path):
    m = parse_gemini_metadata(_gemini_session(tmp_path))
    assert m is not None
    # g1 appears twice but is one turn: 2 assistant turns (g1, g2), not 3.
    assert m["assistant_messages"] == 2
    assert m["user_messages"] == 1
    # Tokens counted once per turn: 100 (g1) + 50 (g2), not 250.
    assert m["total_input_tokens"] == 150
    assert m["total_output_tokens"] == 25
    assert m["total_cache_read"] == 5


def test_gemini_metadata_fields(tmp_path):
    m = parse_gemini_metadata(_gemini_session(tmp_path))
    assert m["source"] == "gemini"
    assert m["id"] == "gem-1"
    assert m["project_path"] == "/Users/x/realproj"   # from .project_root
    assert m["project"] == "gemini:/Users/x/realproj"
    assert m["title"] == "hi gemini"


def test_gemini_full_merges_and_surfaces_thoughts(tmp_path):
    msgs = parse_gemini_full(_gemini_session(tmp_path))
    assert [m["role"] for m in msgs] == ["user", "assistant", "assistant"]
    # g1's text + toolCall merged into one bubble.
    g1 = msgs[1]["content"]
    assert [b["type"] for b in g1] == ["text", "tool_use"]
    # g2's thoughts surfaced as a thinking block.
    g2 = msgs[2]["content"]
    assert g2[0]["type"] == "thinking" and "thinking..." in g2[0]["text"]


# ── Robustness + schema parity ───────────────────────────────────────────────


def test_non_dict_lines_do_not_crash(tmp_path):
    bad = [[1, 2, 3], "just a string", {"type": "session_meta", "payload": {"id": "z", "cwd": "/c"}},
           {"type": "response_item", "payload": {"type": "message", "role": "user",
            "content": [{"type": "input_text", "text": "ok"}]}}]
    f = tmp_path / "rollout-bad.jsonl"
    f.write_text("\n".join(json.dumps(x) for x in bad), encoding="utf-8")
    m = parse_codex_metadata(f)
    assert m is not None and m["id"] == "z"
    assert parse_codex_full(f) is not None


def test_metadata_schema_parity(tmp_path):
    """Codex + Gemini must emit the exact key set the Claude parser does."""
    claude_file = tmp_path / "proj" / "sess.jsonl"
    _write(claude_file, [
        {"timestamp": "2026-05-01T00:00:00Z", "type": "user",
         "message": {"role": "user", "content": "hello claude"},
         "cwd": "/Users/x/proj", "version": "1.0"},
        {"timestamp": "2026-05-01T00:00:01Z", "type": "assistant",
         "message": {"role": "assistant", "model": "claude-x",
                     "usage": {"input_tokens": 10, "output_tokens": 5}}},
    ])
    claude = parse_conversation_metadata(claude_file)
    codex = parse_codex_metadata(_write(tmp_path / "rollout-y.jsonl", _codex_lines()))
    gemini = parse_gemini_metadata(_gemini_session(tmp_path, project="proj2"))
    assert set(codex) == set(claude), set(codex) ^ set(claude)
    assert set(gemini) == set(claude), set(gemini) ^ set(claude)
