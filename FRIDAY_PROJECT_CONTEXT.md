# FRIDAY Project Context: claude-conversation-viewer
_Last updated: 2026-06-04 by Claude Agent for Friday._

---

## 1. Project Identity

**Name:** Ledger (internal branding) / `claude-chats-and-analytics-viewer` (PyPI)
**One-line purpose:** Browser and terminal viewer for Claude Code conversation history — browse, search, resume sessions, and track spending/usage analytics.
**Current status:** v3.0.1 — actively maintained, Beta (Development Status :: 4 - Beta). Recent rebranding to "Ledger" in v3.0.0 with a CRED-style dashboard redesign.

---

## 2. Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.7+ |
| Web server | Python stdlib `http.server.HTTPServer` (no Flask/FastAPI — zero deps) |
| Frontend | Inline HTML/CSS/JS served from `web.py` (no bundler, no npm) |
| CLI | `argparse` + ANSI escape codes via a custom `C` color class |
| Data format | JSONL (Claude Code session files at `~/.claude/projects/`) |
| Package manager | `pip` / `setuptools` |
| CI/CD | GitHub Actions (CI: pytest matrix; publish: PyPI via `twine` on `v*` tags) |
| Package registry | PyPI: `claude-chats-and-analytics-viewer` |

**Notable design choice:** No runtime dependencies beyond the Python stdlib. Everything ships in one package.

---

## 3. Architecture Map

```
claude-conversation-viewer/
├── claude_conversation_viewer/       # Main package
│   ├── __init__.py                  # Version string ("3.0.1") + Ledger tagline
│   ├── web.py                       # HTTP server + all REST API endpoints + embedded HTML UI (142 KB — the bulk of the app)
│   ├── cli.py                       # Terminal TUI browser (interactive + non-interactive modes)
│   ├── parser.py                    # JSONL → metadata / per-turn / full-message parsing
│   ├── store.py                     # ConversationStore: scans ~/.claude/projects/, caches in memory
│   ├── cache.py                     # mtime-keyed disk cache (tmp JSON), bookmarks, plan persistence
│   ├── classifier.py                # 13-category deterministic task classifier (regex + tool-set, no LLM)
│   ├── pricing.py                   # Model pricing table (Claude + GPT) + cost estimation
│   ├── update_checker.py            # PyPI version check; sync (web) + async (CLI startup) variants
│   └── dashboard/                   # Analytics sub-package
│       ├── aggregator.py            # /api/dashboard payload builder (overview, charts, projects, models)
│       ├── compare.py               # Period-over-period comparison
│       ├── export.py                # Dashboard data export
│       ├── optimize.py              # Cost optimization suggestions
│       ├── period.py                # Date range parsing utilities
│       ├── plans.py                 # Usage plan presets
│       └── yield_tracker.py         # Tokens-per-dollar yield tracking
├── tests/
│   ├── test_web.py                  # Pricing, cost, parsing, ConversationStore tests
│   ├── test_dashboard.py            # Dashboard aggregator tests
│   └── test_version.py              # Version string sanity check
├── .github/workflows/
│   ├── ci.yml                       # pytest on Python 3.9/3.11/3.13 on push/PR to main
│   └── publish.yml                  # Build + twine upload on v* tags or manual dispatch
├── pyproject.toml                   # PEP 517 build config, entry points, metadata
├── setup.cfg                        # Legacy setuptools metadata (kept for compatibility)
├── CLAUDE.md                        # Project-specific Claude Code instructions (release steps, commit style)
├── DOCS.md                          # Full user-facing documentation
├── README.md                        # PyPI/GitHub readme
├── DASHBOARD-PLAN.md                # Planning doc for the Dashboard feature
├── install.sh / install.ps1         # One-liner install scripts for macOS/Linux and Windows
└── claude_conversation_viewer.py    # Legacy shim entry points (kept for backwards compat)
```

**Data source:** `~/.claude/projects/` — one subdirectory per Claude Code project, each containing JSONL session files.
**Cache:** `$TMPDIR/claude-viewer-cache-v3.json` (mtime + size keyed, cache version 3).
**Bookmarks:** `~/.claude/viewer-bookmarks.json`
**Plans:** `~/.claude/viewer-plan.json`

---

## 4. How To Run / Develop

### Install (published package)
```bash
pip install claude-chats-and-analytics-viewer
```

### CLI entry points (after install)
```bash
ccv                        # Web UI (opens browser, serves on localhost)
ccvc                       # Terminal TUI
ccv --check-update         # Check for new version
ccvc --search "auth"       # Search conversations
ccvc --project "rent"      # Filter by project
ccvc --view <id>           # View a conversation
ccvc --resume <id>         # Resume in Claude Code
ccvc --list                # Non-interactive list
ccvc -v / --version        # Show version
```

### Development (inferred — from install scripts + CI)
```bash
pip install -e .           # Editable install for local development
pytest tests/ -v           # Run test suite
```

### Release (from CLAUDE.md)
1. Bump version in `__init__.py`, `pyproject.toml`, `setup.cfg`
2. Commit + push to main
3. `git tag vX.Y.Z && git push origin vX.Y.Z` — triggers GitHub Actions publish

---

## 5. Testing / Quality

- **Framework:** `pytest`
- **Test files:** `tests/test_web.py`, `tests/test_dashboard.py`, `tests/test_version.py`
- **Coverage:** Pricing table, cost estimation, JSONL parsing, ConversationStore, dashboard aggregator, version string
- **CI matrix:** Python 3.9, 3.11, 3.13 on Ubuntu via GitHub Actions
- **No linter/formatter configured** (no `.flake8`, `ruff.toml`, `mypy.ini`, or `pyproject.toml` lint section found)
- **CodeRabbit:** `.coderabbit.yaml` present — automated PR review is enabled

---

## 6. Environment / External Services

- **No `.env` files or secrets needed at runtime.** The app reads only `~/.claude/projects/` (local Claude Code data).
- **PyPI API token** exists as GitHub Actions secret `PYPI_API_TOKEN` — used only in CI publish workflow.
- **No database, no cloud backend, no auth.** Fully local, single-user tool.
- **Update check:** Makes a read-only HTTP call to PyPI JSON API at startup (cached 1 hour in `$TMPDIR/claude-viewer-update-check-v2`).

---

## 7. Current Git State

- **Branch:** `main` (clean working tree as of session start)
- **Remote:** `git@github.com:AnshRajput/claude-chats-and-analytics-viewer.git`
- **Other branches:** `feat/update-check-improvements`, `test/verify-pipeline` (local only)
- **Latest tag:** v3.0.1
- **No uncommitted changes** at session start.

---

## 8. Product / Domain Notes

Ledger is a **local developer tool** for Claude Code power users who want visibility into their AI assistant usage. It solves two problems:

1. **Conversation browser:** Claude Code stores sessions as JSONL but has no built-in history viewer. Ledger provides search, filter-by-project, bookmarks, and a "resume" shortcut that reopens a session in Claude Code.

2. **Cost/usage analytics dashboard:** Tracks token spend across models, categorizes work into 13 activity types (coding, debugging, feature, refactoring, testing, exploration, planning, delegation, git, build/deploy, brainstorming, conversation, general), identifies expensive sessions, charts daily costs, and surfaces optimization opportunities.

**Key features:**
- Zero-dependency Python package; works on macOS, Windows, Linux
- Web UI (browser) + terminal TUI (curses-style)
- 13-category deterministic classifier (no LLM calls — fast and private)
- Pricing table covers Claude 3/4 family + GPT-4/4o/5
- Bookmarks and plan presets
- Period comparison, yield tracking, export
- Auto-update checker with 1-hour cache

---

## 9. Risks / Unknowns / TODOs

- **No linting/formatting tooling** configured. Code style is manually maintained.
- **`web.py` is 142 KB** — a single monolithic file that contains the entire HTTP handler and embedded HTML/JS/CSS. Any frontend work is constrained to editing this one file.
- **No type checking** (`mypy` not configured). `from __future__ import annotations` is used but not enforced.
- **`DASHBOARD-PLAN.md`** in the root suggests the dashboard was recently planned and shipped; may still have rough edges.
- **Two legacy `.egg-info` directories** (`claude_chats_and_analytics_viewer.egg-info` and `claude_conversation_viewer.egg-info`) suggest a package rename at some point — worth cleaning up.
- **`claude_conversation_viewer.py` / `claude_conversations_cli.py`** in the root are legacy shims; unclear if they're actively needed or dead weight.
- **Pricing table** is hardcoded in `pricing.py` — will go stale as Anthropic updates pricing. No mechanism for auto-refresh.
- **`.playwright-mcp/`** directory at root (gitignored) suggests Playwright MCP was used during development sessions but is not part of the app.
- **Python 3.7 minimum** is declared but CI only tests 3.9+. 3.7/3.8 compatibility is unverified.

---

## 10. Friday Operating Notes

**When Ansh asks about the project:**
- Current version is **3.0.1**; PyPI package is `claude-chats-and-analytics-viewer`.
- CLI aliases: `ccv` (web) and `ccvc` (terminal). Both are equivalent to `claude-conversations` / `claude-conversations-cli`.
- Data source is always `~/.claude/projects/` — no config needed.

**When Ansh wants to release:**
- Bump version in all 3 places: `__init__.py`, `pyproject.toml`, `setup.cfg`
- Commit → push → tag `vX.Y.Z` → push tag. CI does the rest.
- Never add `Co-Authored-By` footers to commits (project rule in CLAUDE.md).

**When Ansh wants UI changes:**
- The entire web UI lives inside `web.py` as embedded strings. There is no separate HTML/CSS/JS file.
- Use Playwright MCP to visually verify changes (see global CLAUDE.md Rule 2).

**When Ansh wants to add a new model's pricing:**
- Edit `claude_conversation_viewer/pricing.py` — `MODEL_PRICING` dict, format is `(input, output, cache_write, cache_read)` in USD per 1M tokens.

**When Ansh asks about analytics categories:**
- The 13 categories are defined in `classifier.py:CATEGORIES`. Classifier is pure regex/tool-set matching — no LLM calls.

**Key file to update for each release:**
1. `claude_conversation_viewer/__init__.py` — `__version__`
2. `pyproject.toml` — `version`
3. `setup.cfg` — `version`
