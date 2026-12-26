---
description: The Lore Framework team — lore-architect (lead, product manager and architect), lore-framework-engineer (code, unit tests, releases of the lr plugin), lore-framework-qa-engineer (behavior tests on each engine, release check), and the claude-expert, openai-expert, and cursor-expert advisers
version: "49"
repos:
  - git@github.com:zroslaw/lore-framework.git
---

# Lore Framework Agents

Agents that work on the lore-framework itself: the Lore Framework team. **lore-architect** leads it as product manager and architect; **lore-framework-engineer** builds and releases the `lr` plugin; **lore-framework-qa-engineer** proves it on each engine; **claude-expert**, **openai-expert**, and **cursor-expert** advise on their products.

This is a dedicated agent repo, separate from the framework plugin (`lore-framework/`). It exists so that framework design decisions, history, reasoning, and intermediate work accumulate as team-shared knowledge accessible to anyone contributing to the framework.

The intent is to extract this directory into its own GitHub repository — it lives here temporarily as a sibling-of-convenience while the eventual repo location is being set up.

## Why a Separate Repo

- Keeps the framework plugin (`lore-framework/`) slim and focused on what gets distributed via the Claude Code marketplace.
- Plugin-repo and agent-repo concerns are separate: `.claude-plugin/`, `skills/`, `docs/`, `migrations/` belong in the plugin; `lore-repo.md`, `agents/`, `sessions/`, `workdir/` belong in an agent repo.
- Contributors who want to converse with the framework's accumulated design knowledge clone this repo as a sibling in their domain and boot `lore-architect`.

See the lore-framework's README for the team-shared-knowledge framing that underlies all lore agents.

## Documentation

- `README.md` — external-reader entry point for this dev repo.
- `tests/README.md` — practical guide to running the test suites.
- `tests/testing-strategy.md` — overall testing strategy and release-gate policy.
- `tests/quality/strategy.md` — quality benchmark strategy.
- `tests/quality/reporting.md` — quality report field guide and metric glossary.
