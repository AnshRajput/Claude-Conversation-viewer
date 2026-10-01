# Graph Report - claude-conversation-viewer  (2026-09-12)

## Corpus Check
- 32 files · ~36,482 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 428 nodes · 734 edges · 24 communities (20 shown, 4 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 12 edges (avg confidence: 0.67)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1a75e8ba`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]
- [[_COMMUNITY_Community 10|Community 10]]
- [[_COMMUNITY_Community 11|Community 11]]
- [[_COMMUNITY_Community 12|Community 12]]
- [[_COMMUNITY_Community 13|Community 13]]
- [[_COMMUNITY_Community 14|Community 14]]
- [[_COMMUNITY_Community 16|Community 16]]
- [[_COMMUNITY_Community 17|Community 17]]
- [[_COMMUNITY_Community 18|Community 18]]
- [[_COMMUNITY_Community 22|Community 22]]
- [[_COMMUNITY_Community 23|Community 23]]

## God Nodes (most connected - your core abstractions)
1. `classify_turn()` - 22 edges
2. `parse_period()` - 18 edges
3. `build_dashboard()` - 16 edges
4. `in_range()` - 16 edges
5. `1. Full feature inventory of codeburn` - 16 edges
6. `Ledger — Documentation` - 16 edges
7. `_turn()` - 15 edges
8. `ConversationStore` - 12 edges
9. `main()` - 11 edges
10. `get_model_pricing()` - 11 edges

## Surprising Connections (you probably didn't know these)
- `test_aggregator_empty_returns_zeros()` --calls--> `build_dashboard()`  [EXTRACTED]
  tests/test_dashboard.py → claude_conversation_viewer/dashboard/aggregator.py
- `test_compare_empty_returns_empty_models()` --calls--> `build_compare()`  [EXTRACTED]
  tests/test_dashboard.py → claude_conversation_viewer/dashboard/compare.py
- `test_pricing_known_model()` --calls--> `get_model_pricing()`  [INFERRED]
  tests/test_web.py → claude_conversation_viewer/pricing.py
- `test_pricing_unknown_model_returns_defaults()` --calls--> `get_model_pricing()`  [INFERRED]
  tests/test_web.py → claude_conversation_viewer/pricing.py
- `test_pricing_sonnet()` --calls--> `get_model_pricing()`  [INFERRED]
  tests/test_web.py → claude_conversation_viewer/pricing.py

## Communities (24 total, 4 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.08
Nodes (40): BaseHTTPRequestHandler, bytes, get_bookmarks_path(), get_cache_path(), get_claude_dir(), get_plan_path(), get_projects_dir(), load_bookmarks() (+32 more)

### Community 1 - "Community 1"
Cohesion: 0.08
Nodes (45): _classify_by_tool_pattern(), _classify_conversation(), classify_turn(), count_retries(), _has_any(), _has_mcp(), bool, int (+37 more)

### Community 2 - "Community 2"
Cohesion: 0.05
Nodes (40): 1.10 Currency, 1.11 Model aliases, 1.12 Filtering, 1.13 JSON output, 1.14 Menu bar (macOS only), 1.15 Providers (16), 1.1 Command surface (TUI + flags), 1.2 Cost-tracking primitives (+32 more)

### Community 3 - "Community 3"
Cohesion: 0.10
Nodes (35): float, int, str, float, int, str, str, bool (+27 more)

### Community 4 - "Community 4"
Cohesion: 0.05
Nodes (37): CLI, CLI command-line options, code:block1 (~/.claude/projects/<project-slug>/<session-id>.jsonl       #), code:block13 (Overview   Optimize   Compare   Yield   Plan), code:bash (ccvc                              # interactive browser), code:bash (ccvc --list), code:bash (ccvc --resume 4925f6c7), code:bash (ccvc --check-update                                         ) (+29 more)

### Community 5 - "Community 5"
Cohesion: 0.16
Nodes (19): estimate_cost(), estimate_turn_cost(), get_model_pricing(), float, str, Cost for a full conversation metadata blob., Cost for a single assistant turn., Pricing (+11 more)

### Community 6 - "Community 6"
Cohesion: 0.14
Nodes (30): Box, C, format_date(), format_tokens(), get_claude_dir(), get_projects_dir(), get_terminal_width(), interactive_mode() (+22 more)

### Community 7 - "Community 7"
Cohesion: 0.08
Nodes (23): code:bash (curl -fsSL https://raw.githubusercontent.com/AnshRajput/clau), code:powershell (iwr https://raw.githubusercontent.com/AnshRajput/claude-chat), code:bash (pipx install claude-chats-and-analytics-viewer      # recomm), code:bash (ccv                        # start Ledger (opens browser)), code:bash (ccvc                              # interactive browser), code:block6 (~/.claude/projects/<project-slug>/<session-id>.jsonl), code:block7 (claude_conversation_viewer/), code:bash (ls ~/.claude/projects/) (+15 more)

### Community 8 - "Community 8"
Cohesion: 0.10
Nodes (19): 10. Friday Operating Notes, 1. Project Identity, 2. Tech Stack, 3. Architecture Map, 4. How To Run / Develop, 5. Testing / Quality, 6. Environment / External Services, 7. Current Git State (+11 more)

### Community 9 - "Community 9"
Cohesion: 0.19
Nodes (19): int, Path, str, build_optimize(), _detect_bash_output_waste(), _detect_cache_overhead(), _detect_claudemd_bloat(), _detect_duplicate_reads() (+11 more)

### Community 10 - "Community 10"
Cohesion: 0.13
Nodes (15): Background service, Bookmarks, code:bash (ccv --install               # default port 5005), code:bash (ccv --uninstall), code:bash (ccv --install-systemd), code:bash (ccv), code:bash (ccv --port 8080           # custom port), Exporting conversations (+7 more)

### Community 11 - "Community 11"
Cohesion: 0.14
Nodes (14): Alternatives (no pipx needed), code:bash (brew install pipx && pipx ensurepath          # once), code:bash (python3 -m pip install --user pipx), code:powershell (pip install pipx), code:bash (uvx claude-chats-and-analytics-viewer                     # ), code:bash (git clone https://github.com/AnshRajput/claude-chats-and-ana), code:bash (ccv --help), Install from source (+6 more)

### Community 12 - "Community 12"
Cohesion: 0.15
Nodes (13): code:bash (ls ~/.claude/projects/), code:bash (ccv --port 8080), code:bash (export PATH="$(python3 -m site --user-base)/bin:$PATH"    # ), code:bash (python3 -m claude_conversation_viewer.web), code:bash (rm "$TMPDIR/claude-viewer-cache-v3.json"    # macOS / Linux), Commands not found after install, Dashboard cache seems stale, "No conversations found" (+5 more)

### Community 13 - "Community 13"
Cohesion: 0.31
Nodes (9): check_for_update_sync(), _do_check(), _parse_version(), bool, str, Update checker for Claude Code Conversation Viewer. Compares installed version a, Parse version string into comparable tuple., _read_cache() (+1 more)

### Community 22 - "Community 22"
Cohesion: 0.32
Nodes (13): bool, int, Path, str, build_yield(), _classify_session(), _commits_in_range(), _git() (+5 more)

### Community 23 - "Community 23"
Cohesion: 0.29
Nodes (6): claude-conversation-viewer (Ledger) — Review, Kill criterion, Pricing, State, Verdict — the quiet winner of the dormant set: already distributed, and nobody was told, What to do — one day, then let it run

## Knowledge Gaps
- **133 isolated node(s):** `install.sh script`, `allow`, `str`, `int`, `Box` (+128 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **4 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `check_for_update_sync()` connect `Community 13` to `Community 0`, `Community 6`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Why does `datetime` connect `Community 3` to `Community 1`, `Community 6`, `Community 22`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Why does `Ledger — Documentation` connect `Community 4` to `Community 10`, `Community 11`, `Community 12`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **What connects `install.sh script`, `Tests for the dashboard data layer — classifier, aggregator, optimize.`, `allow` to the rest of the system?**
  _171 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.07957393483709273 - nodes in this community are weakly interconnected._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.08333333333333333 - nodes in this community are weakly interconnected._
- **Should `Community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.04878048780487805 - nodes in this community are weakly interconnected._