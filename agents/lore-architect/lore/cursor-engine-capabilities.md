---
lore: 1
type: area
summary: "Hub for Cursor-specific plugin install/refresh, invocation, subagent, usage, boot-cost, and engine-detection operational facts."
parent: lore-context.md
---

# Cursor Engine Capabilities

Cursor is a shipped Tier-1 engine path for Lore Framework with a deliberately conservative profile.
This topic is the durable entry point for Cursor-specific operational assumptions; keep the detailed
validation and probe notes in the linked topics below.

## Operational shape

- **Plugin loading** — the **marketplace install is the primary path** since the 2026-08-25
  `INSTALL-CURSOR.md` rewrite: `cursor-agent plugin marketplace add <git-url>`, then enable once per
  *account* (the enable step is interactive and there is no CLI install — see
  [cursor-plugin-install-is-account-side.md](cursor-plugin-install-is-account-side.md)).
  `--plugin-dir /absolute/path/to/lore-framework` is demoted to **framework development**.
  Post-clone helper: `scripts/install-cursor-plugin` (v25). A workspace can skip the per-person
  install entirely with committed `.cursor/settings.json` (v43,
  [project-scope-plugin-config-feature.md](project-scope-plugin-config-feature.md)) — its load
  surface is established from Cursor's shipped code, not an end-to-end run.
- **Local-plugins symlink is probably dead (read the docs, not run).** Per Cursor's docs
  (`cursor-expert`, 2026-10-14), a symlink in `~/.cursor/plugins/local` loads only when its target
  is *inside* that folder. `install-cursor-plugin --symlink` and the harness prep step point
  `~/.cursor/plugins/local/lore-framework` at a checkout *outside* it, so the profile's unverified
  "D2 probe" surface likely fails. Probe it before relying on it or editing the profile row.
- **CLI name** — Cursor's docs now call the CLI **`agent`**; `docs/engines/cursor.md` and this lore
  say `cursor-agent`. Not a break: on 2026.10.01 both `~/.local/bin/agent` and
  `~/.local/bin/cursor-agent` are symlinks to one binary (ran `ls -la`, 2026-10-14). Rename at the
  next profile edit.
- **This Mac, 2026-12-22 (observed)** — `cursor-agent` and `agent` point to
  `~/.grok/bin/agent-host` (`grok 2.0.25`), so the CLI-name note above is old for this machine. This
  CLI loads `lr` from the Claude plugin cache (`~/.claude/plugins/cache/lore-framework/lr/<v>`), not
  from `~/.cursor`. The desktop app has its own cache in `~/.cursor/plugins/cache`, which only its
  UI updates (it stayed at v48 after the v49 release; `workstation-keeper` was asked). Session logs:
  [engine-session-log-formats.md](engine-session-log-formats.md).
- **Plugin refresh** — `scripts/cursor-refresh-plugin` (git pull + VERSION diff + fresh-session
  reminder), then new `cursor-agent --plugin-dir` session; no hot-reload.
- **Mid-session fallback** — when plugin skills are unavailable, file-driven execution via
  `.cursor-skills/lr-*/SKILL.md`; canonical contract in `docs/engines/cursor.md`. Empirically
  validated 2026-07-10 (`cursor-mid-session-fallback-validated.md`).
- **Invocation surface** — skill wrappers under `.cursor-skills/lr-<skill>/` → `/lr-<skill>`;
  per-agent shortcuts `/lr-<agent>-agent` under `.cursor/skills/` after registration.
- **Subagent model** — Cursor has native subagents (shipped in **2.4**, 2026-01-22 — editor, CLI and
  Cloud Agents — dispatched via a `Task` tool; async subagents and the nesting rule followed in 2.5).
  **`Task` accepts free-text briefs** (`prompt` + `subagent_type`; validated 2026-07-28 —
  `cursor-task-free-text-brief-validated.md`). **Merge** and **`/lr:trilens-loop`** run through
  parallel `Task` fan-out (one write-capable `Task` per active agent for merge;
  `cursor-merge-via-task.md`). Recall / lore-search, consult, attach version-reconcile, and conflict
  resolution remain **serial host-side** until separately upgraded. If `Task` is missing on an old CLI
  build, stop and report — do not silently host-side merge. **Docs snapshot 2026-10-12**
  (cursor.com/docs/subagents; read, not run; local cursor-agent 2026.10.01): resume by agent ID with
  full context; a subagent returns only a final result, and the docs describe no inter-subagent
  messaging; nesting is one extra level; definitions are read from `.cursor/agents/`,
  `.claude/agents/` and `.codex/agents/`; subagents are available in the CLI. Cross-engine
  comparison: [claude-subagent-capabilities.md](claude-subagent-capabilities.md). See
  `subagent-as-optimization-vs-subagent-as-semantics.md`, `docs-engines-convention.md` § v30 profile
  corrections, `merge-in-booted-subagents.md`.
- **Memory file** — `AGENTS.md`.
- **Missing skills entirely** — `docs/fix-cursor-session-without-plugin.md`, routed from `/lr:check` (the v25 `doctor-` doc it replaced went with `/lr:doctor` in v45).
- **Three-manifest discipline** — `.cursor-plugin/plugin.json` bumped with Claude manifests;
  check #19 enforces; hygiene only — not a verified Cursor cache lever.
- **Usage auto-retrieval** — plan quota scriptable via undocumented `usage-summary` API
  (`sub::jwt` cookie); session context % via CLI statusline only (interactive, not headless `-p`);
  IDE context ring is manual. See `cursor-usage-auto-retrieval.md`; draft probe in
  `workdir/cursor-cli-usage/`.
- **Boot context cost** — version-match boot ≈ **~20K tokens** (~8–9% of 256K); measure with
  `scripts/token-count` (`o200k_base`). See `cursor-boot-context-cost-measurement.md`.
- **Detection blind spot (IDE chat)** — native Cursor IDE agent chat (extension-host) has no
  `cursor-agent` in ancestry and a workspace `<framework-root>` misses `~/.cursor/` containment, so
  `detect_engine` returns `confidence: "assumed"` → Claude profile. Bare `Cursor` / Helper are
  deliberately non-signals (protects Claude-in-Cursor-terminal). Remedy today: `--engine cursor`.
  Open fix options as backlog B8. See `cursor-ide-engine-detection-blind-spot.md`.

## Why this hub exists

Cursor-specific facts were previously split across probe notes, port validation, and dual-tree docs.
This hub is the starting map for install, refresh, fallback, invocation, and constraints.

**Cursor product facts** (features, surfaces, plans, CLI changes) belong to **`cursor-expert`** in
this repo — consult it. This hub keeps only the facts that bind how Lore executes on Cursor. An
expert's finding arrives graded *read the docs*; run a probe before it changes a profile.

## See Also

- `v25-cursor-ops-parity-design.md`
- `cursor-mid-session-fallback-validated.md`
- `cursor-port-validated-end-to-end.md`
- `cursor-cli-and-harness-operational-notes.md`
- `cursor-dual-skill-tree-one-repo.md`
- `cursor-plugin-distribution-update-model.md` — install/update/auto-refresh model
- [cursor-plugin-install-is-account-side.md](cursor-plugin-install-is-account-side.md) — no CLI
  install; the `.cloud-plugin-manifest.json` trap; CLI-vs-UI marketplace naming
- [project-scope-plugin-config-feature.md](project-scope-plugin-config-feature.md) — committed
  `.cursor/settings.json` as the zero-install path for a cloned workspace
- `engine-marketplace-readiness.md` — marketplace submission + manifest visibility
- `docs-engines-convention.md`
- `multi-engine-portability-direction.md`
- `engine-session-log-formats.md`
- `subagent-as-optimization-vs-subagent-as-semantics.md` — optimization vs semantics classification
- `cursor-task-free-text-brief-validated.md` — free-text `Task` brief shape confirmed
- `cursor-merge-via-task.md`
- [cursor-framework-polish-orchestration.md](cursor-framework-polish-orchestration.md) — Composer 2.5
  Task fan-out for post-review implementation polish — merge upgraded from serial host-side to `Task`
- `merge-in-booted-subagents.md` — engine-neutral merge execution model
- `trilens-loop-feature.md` — semantics-class procedure; also uses `Task` on Cursor
- `feedback-composer-25-subagent-reviews.md` — composer-2.5 as a reviewer tier
- `cursor-boot-context-cost-measurement.md` — ~20K version-match boot on 256K Cursor window
- `cursor-ide-engine-detection-blind-spot.md` — IDE chat assumes Claude; `--engine cursor` remedy
- `engine-profile-must-be-observed-not-believed.md` — why detection is scripted, not believed
