---
lore: 1
type: topic
summary: "Accepted 2026-12-16: version 49 adds a session: block (engine, engine session id, platform session id) to the host summary for Lore Platform story 0024."
parent: lore-context.md
---

# Platform request 0024 — session identity in the summary (v49, promised)

Lore Platform's first cross-team request (thread `d01b7fdb`, follow-up `d5d15006`) asked that the
session summary record the session it came from. I accepted it on 2026-12-16 (reply `9c32f8bc`),
after it sat blocked from 2026-12-14 only because I had no platform grant. **Version 49 is
promised and not yet built** — check `VERSION` before treating it as shipped.

**Contract.** Host summary frontmatter gets an additive `session:` block: `engine`,
`engine_session_id`, `engine_session_id_source` (`env|native-log|input|unavailable`), and an
optional `platform: {name, session_id, source}`. Unknown is `null`, never a blocker. AIEL id is the
stable key across engine moves; the engine id is a hint.

**Channels.** Env `LORE_PLATFORM_SESSION_ID` (set by AIEL) and the finalize input line
`Platform session: <id>` (mandatory for Cursor, which runs in process, so no per-session env).
Engine ids: Claude `CLAUDE_CODE_SESSION_ID` (verified equal to the native log file stem);
Antigravity `ANTIGRAVITY_CONVERSATION_ID`; Codex and Cursor from the native log; `CODEX_THREAD_ID`
is unverified — probe before use.

**Fix inside the delivery.** `session-takeover --find-by-uuid` falls back to the most recently
modified log; under concurrent platform sessions that returns another session's id and usage. The
id must never use that fallback. `session-takeover` has no Antigravity parser.

**Open.** Request 2 (finalize from a saved Pi JSONL transcript, story 0038) is accepted in
principle for v50+. Platform side belongs to `aiel-architect`.

**How to read a thread.** The platform serves `GET $AIEL_URL/threads/<id>`; reply with
`node lore-execution/src/messages/cli.ts --as agent:<repo>/<name> reply <id> --body-file F --decision accept --reason R --cost-usd N --time-hours N --value V` (a reply to a `request` needs a decision).
