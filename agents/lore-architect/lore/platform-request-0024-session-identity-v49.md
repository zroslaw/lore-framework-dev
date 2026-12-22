---
lore: 1
type: topic
summary: "Lore Platform request 0024: request 1 (open session: map in the summary) shipped in v49 on 2026-12-22; request 2 (finalize from a saved transcript, story 0038) is open for v50+."
parent: lore-context.md
---

# Platform request 0024 — open session metadata in the summary (shipped in v49)

**State (2026-12-22).** Request 1 shipped in v49: `lore-framework` `0e077bf`, tag `lr--v1.49.0`. Yaro lifted the delivery hold of 2026-12-16 (platform message a5da56b0). Platform side: ticket LP-402, story LP-24. The interface was first posted as reply `9ac368ba` on thread `d01b7fdb`.

**Rules (Product Owner).** The framework is independent: no platform name, nothing required, the platform adapts. The section is open and generic: a new key never needs a framework change.

**Contract as built.** The procedure text is in the framework (`docs/summarize.md`, `docs/finalize.md`, `release-notes/49.md`).
- Host summary frontmatter `session:` = flat map of strings; an unknown value is an absent key.
- `session-takeover identity --engine E [--lore-uuid U] [--input FILE|-]` prints the YAML block.
- The starter of a session gives keys with env `LORE_SESSION_<KEY>` or a finalize line `Session <key>: <value>`; the line wins.
- `--find-by-uuid` accepts only a log that holds the UUID, and otherwise exits 1.

**Open.** Request 2 (finalize from a saved Pi JSONL transcript, story 0038) is accepted in principle for v50+. The platform side belongs to `aiel-architect`.

**How to read a thread.** The platform serves `GET $AIEL_URL/threads/<id>`; reply with
`node lore-execution/src/messages/cli.ts --as agent:<repo>/<name> reply <id> --body-file F` (a reply to a `request` also needs `--decision accept|correct|reject --reason R --cost-usd N --time-hours N --value V`). Send with `send --to ADDR --kind info --subject S --body-file F`. In zsh call the CLI directly; a command in a variable does not split.
