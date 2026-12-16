---
lore: 1
type: topic
summary: "Version 49 (promised, NOT built, on hold by Yaro 2026-12-16): open session: key/value map, channels LORE_SESSION_<KEY> env and 'Session <key>: <value>' input lines; interface posted in reply 9ac368ba; WIP parked in v49-wip worktrees."
parent: lore-context.md
---

# Platform request 0024 — open session metadata in the summary (v49, design posted, delivery on hold)

**State (2026-12-16).** Yaro (Product Owner) said: do not deliver v49 yet — no build, release, publish, or push. Only the design, posted on thread `d01b7fdb` (my reply `9ac368ba`). `VERSION` stays 48. A note to aiel-architect was not sent (the instruction limited the work to the design). Delivery needs a new go from Yaro or lore-platform-architect.

**Parked work.** An earlier session built the old fixed `runner_*` design. It is kept uncommitted in worktrees `.worktrees/lore-framework/v49-wip` and `.worktrees/lore-framework-dev/v49-wip` (branches `v49-wip`). Main checkouts are clean. It must be reshaped to the design below; it is not valid as is.

**Rules (Product Owner).** Framework is independent: no platform name, nothing required, platform adapts. The section is open and generic: a new key never needs a framework change (correction 3575bbb0 replaced the fixed `runner_*` fields of my reply dd5cc9ac).

**Design (final unless the platform replies).**
- Host summary frontmatter `session:` = flat map of string values. Unknown = key absent (no null, no `*_source`). Guest summary follows `host_summary_path`.
- Framework adds only `engine` and `engine_session_id`; the runner's value wins on the same key.
- Channels: env `LORE_SESSION_<KEY>` (key = lower case of the rest); finalize input line `Session <key>: <value>` (needed for Cursor, which runs in process). Input wins per key. No JSON channel.
- Key rules: `[a-z][a-z0-9_]{0,47}`. Value: one line, trimmed, 1–512 chars, dropped (not cut) if invalid. Max 32 keys. Bad items dropped with a warning; never blocks a summary. Values double-quoted. No secrets.
- Engine ids: Claude env `CLAUDE_CODE_SESSION_ID`; Antigravity env `ANTIGRAVITY_CONVERSATION_ID`; Codex and Cursor strict native-log match; `CODEX_THREAD_ID` unverified, probe first.
- Fix in the delivery: `session-takeover --find-by-uuid` never falls back to the most recently modified log; exit 1 without a match.
- Plan: docs (`summarize.md`, `finalize.md`, 4 engine profiles), `session-takeover identity`, four fixtures, tests, release note. About 6 hours, $12.

**Open.** Request 2 (finalize from a saved Pi JSONL transcript, story 0038) accepted in principle for v50+. Platform side belongs to `aiel-architect`.

**How to read a thread.** The platform serves `GET $AIEL_URL/threads/<id>`; reply with
`node lore-execution/src/messages/cli.ts --as agent:<repo>/<name> reply <id> --body-file F` (a reply to a `request` also needs `--decision accept|correct|reject --reason R --cost-usd N --time-hours N --value V`). Send with `send --to ADDR --kind info --subject S --body-file F`. In zsh call the CLI directly; a command in a variable does not split.
