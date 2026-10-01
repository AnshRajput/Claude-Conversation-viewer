# claude-conversation-viewer (Ledger) — Review

**Date:** 2026-09-11 · **Method:** repo + vault survey and direct review. Unlike the eight major products, this project did not get a full 3-agent council pass — its scale did not warrant one. Portfolio index: `/Users/ansh/engineering/docs/PORTFOLIO-REVIEW-2026-09-11.md`.

## State
Browser + CLI + dashboard analytics for Claude Code conversation history: reads local JSONL sessions (nothing leaves disk) and reports token usage, cost, activity, waste patterns, model comparison, git-correlated productivity yield and a task classifier. **Python 3.7+, zero dependencies, stdlib only.** Published to PyPI as `claude-chats-and-analytics-viewer`, v3.0.1. 35 commits, last updated 2026-05-02.

## Verdict — the quiet winner of the dormant set: already distributed, and nobody was told
**This is the only project in the entire portfolio that is genuinely published to a package registry with a zero-friction install.** Every other review here spends its length on the fact that a stranger cannot easily run the software. Here they can — `pip install` and it works, no dependencies to break.

**And it has never been announced.** The audience is exactly the audience that reads r/ClaudeAI, r/ClaudeCode and HN, and "how much am I actually spending on Claude Code, and where is it wasted?" is a question thousands of people currently answer by guessing.

## What to do — one day, then let it run
1. **Check the PyPI download stats first** (`pypistats recent claude-chats-and-analytics-viewer`). Free, instant, and it tells you whether anyone ever found it. Same discipline every council applied.
2. **Post it once, properly.** r/ClaudeAI + r/ClaudeCode + Show HN, with **one screenshot of the cost dashboard** — the screenshot is the product. Lead with the number: *"I analysed N sessions of my own Claude Code usage. Here's where the tokens actually go."* Data-first, tool-second — the same framing the RainRoute council prescribed, and it works for the same reason.
3. **Confirm the zero-dependency claim still holds** on current Python, and that recent Claude Code JSONL format changes haven't broken the parser. A tool that crashes on the first run of a launch post is worse than no launch.

**Do not** add a paid tier, a hosted version or a backend. Zero dependencies and local-only *are* the product; both die the moment there's a server.

## Pricing
Free, permanently. The return is **audience and credibility with exactly the developer segment that hires for AI-engineering work** — which the Dhruva review identifies as the real revenue path across the portfolio. Add GitHub Sponsors (10 minutes) and a "Work with me" line in the README.

## Kill criterion
None — a published, zero-maintenance package costs nothing to leave up. But **if one proper launch post produces under 100 new weekly downloads, don't invest further; leave it published and move on.**
