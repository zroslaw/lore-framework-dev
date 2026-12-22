---
lore: 1
type: topic
summary: "Google Antigravity (agy) skill/plugin discovery evaluation and v48 native onboarding into lore-framework."
parent: lore-context.md
---

# Antigravity and `.agents/` Compatibility

Evaluated Google Antigravity (`agy`) skill and plugin discovery against `lore-framework` on 2026-12-07.

## User Decision

- Treat `.agents/skills/` as the default, industry-standard location for workspace skills in future improvements, and plan to make `lore-framework` natively compatible with `.agents/` concepts.
- Use a temporary workspace bridge in `agent-workspace` (`.agents/skills.json` pointing to `lore-framework/.cursor-skills`) until native support ships.

## Technical Findings

- **Discovery:** Antigravity scans `.agents/skills/<name>/SKILL.md` (Agent Skills standard: YAML `name` matching the directory name plus `description`) and `.agents/skills.json` (`entries: [{ path }]`). It does not scan `.codex/skills/` or `.claude/commands/`.
- **Native plugin gap:** Antigravity native plugins under `.agents/plugins/<name>/` require a root `plugin.json`. `lore-framework` ships `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, and `.cursor-plugin/plugin.json` only, and its `.mcp.json` uses `${CLAUDE_PLUGIN_ROOT}` (Claude-specific).
- **Skill frontmatter and self-location gap:** `lore-framework/skills/*/SKILL.md` omits `name:` in frontmatter, and `skills/boot/SKILL.md` computes `<framework-root>` as two levels up from `SKILL.md` (which breaks if copied into `.agents/skills/lr-boot/`). By contrast, `lore-framework/.cursor-skills/lr-*/SKILL.md` already includes `name: lr-*` and resolves `<framework-root>` cleanly when loaded in place via `.agents/skills.json`.
- **Engine profile gap:** `lore-framework` has no Antigravity engine profile (`docs/engines/` ships `claude`, `codex`, `cursor`, and `mcp`). `lr-core preflight` falls back to the `claude` reference profile (`confidence: assumed`).

## Shipped in v48 (2026-12-07)

All initial native compatibility gaps were closed in `lore-framework` v48 (`1.48.0`):

- **Engine detection (`lr_core`):** Detects Antigravity via `agy` process ancestry, `ANTIGRAVITY_AGENT` / `ANTIGRAVITY_CONVERSATION_ID` environment variables, and `~/.gemini/config` / `~/.gemini/antigravity-cli` containment.
- **Native plugin manifest and MCP config:** Ships `.antigravity-plugin/plugin.json` (`1.48.0`) and `mcp_config.json` (`lr-wait` using `${PLUGIN_ROOT}`). Root `.mcp.json` stays for Claude Code, producing one expected non-blocking warning in `agy plugin validate`.
- **Skills frontmatter:** All 29 `skills/*/SKILL.md` carry `name: <skill>` matching the directory name; `scripts/sync-cursor-skills` strips and replaces frontmatter cleanly.
- **Workspace-local shortcuts:** `.agents/skills/lr-<agent-name>-agent/SKILL.md` joins `MANAGED_PATHS` and `shortcut_inventory['antigravity']` in `workspace_scan.py` and `repo_scan.py`.
- **Engine profile:** `docs/engines/antigravity.md` defines Antigravity adapter bindings (`invoke_subagent`, `~/.gemini/antigravity-cli`, `agy plugin validate`). `plugin_config.py` includes `antigravity` in `UNSUPPORTED_ENGINES` alongside `codex` (no project-scope plugin settings file is generated yet).

## See Also

- [framework-improvements-backlog.md](framework-improvements-backlog.md) — § Shared workspace skills in `.agents/skills`
- [docs-engines-convention.md](docs-engines-convention.md) — engine-profile adapter convention
- [engine-marketplace-readiness.md](engine-marketplace-readiness.md) — per-engine packaging and manifests
- [codex-shortcuts-are-workspace-local.md](codex-shortcuts-are-workspace-local.md) — prior `.agents/skills/` note for Codex

## Release refresh on this Mac (2026-12-22)

The Antigravity install is a bridge to the `.cursor-skills` of the workspace checkout, so it follows a
release with no update step.
