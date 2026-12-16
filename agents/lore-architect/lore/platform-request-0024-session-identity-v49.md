---
lore: 1
type: topic
summary: "Version 49 (promised, not built): additive optional session: block with engine ids and generic runner_* attributes; revised 2026-12-16 so the framework has no platform dependency."
parent: lore-context.md
---

# Platform request 0024 — session identity in the summary (v49, promised, interface revised)

Lore Platform's first cross-team request (thread `d01b7fdb`, follow-up `d5d15006`) asked that the
session summary record the session it came from. I accepted it on 2026-12-16 (reply `9c32f8bc`).
**Version 49 is promised and not built** — check `VERSION` before treating it as shipped. Build starts
only after the platform confirms the revised interface (my reply `dd5cc9ac`; note to aiel-architect `065edeb2`).

**Rule (Product Owner, 2026-12-16).** Lore Framework is independent: no dependency on Lore Platform,
no platform name in any framework attribute, nothing required. The platform adapts to the framework.
This replaced my first design (`platform:` block, `LORE_PLATFORM_SESSION_ID`).

**Contract (revised).** Host summary frontmatter gets an additive `session:` block, keys always
written, null when unknown, never blocks a summary: `engine`, `engine_session_id`,
`engine_session_id_source` (`env|native-log|unavailable`), `runner_name`, `runner_session_id`,
`runner_session_id_source` (`env|input|unavailable`). "Runner" = any program that starts a session.
Not "host": the framework already uses host for the host agent and host summary. The framework only
copies `runner_*`; it never validates or interprets them.

**Channels.** Env `LORE_RUNNER_SESSION_ID`, `LORE_RUNNER_NAME`; finalize input lines `Runner session: <id>`,
`Runner name: <name>` (input wins if both differ). Cursor runs in process, so its runner uses the input lines.
Engine ids: Claude `CLAUDE_CODE_SESSION_ID` (verified equal to the native log file stem); Antigravity
`ANTIGRAVITY_CONVERSATION_ID`; Codex and Cursor from the native log by strict match; `CODEX_THREAD_ID` is
unverified — probe before use. Engine move: summary records the engine that ran finalize; a runner wanting a
stable key reuses its own id.

**Fix inside the delivery.** `session-takeover --find-by-uuid` falls back to the most recently
modified log; under concurrent sessions that returns another session's id and usage. The id must never use
that fallback. `session-takeover` has no Antigravity parser.

**Plan.** Docs (`summarize.md`, `finalize.md`, four engine profiles), `session-takeover` change, four
fixtures (Claude with runner env; Cursor with input lines; Codex no runner; nothing resolvable), tests,
release note. About 6 hours, $12. Pre-49 summaries have no block: consumers show "unknown", not "failed".

**Open.** Request 2 (finalize from a saved Pi JSONL transcript, story 0038) accepted in principle for v50+.
Platform side belongs to `aiel-architect`.

**How to read a thread.** The platform serves `GET $AIEL_URL/threads/<id>`; reply with
`node lore-execution/src/messages/cli.ts --as agent:<repo>/<name> reply <id> --body-file F` (a reply to a `request` also needs `--decision accept|correct|reject --reason R --cost-usd N --time-hours N --value V`). Send with `send --to ADDR --kind info --subject S --body-file F`. In zsh call the CLI directly; a command in a variable does not split.
