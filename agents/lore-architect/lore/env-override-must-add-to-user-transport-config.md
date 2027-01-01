---
lore: 1
type: topic
summary: "A script that sets an env variable for git can hide the user's own transport config. Open when code overrides GIT_SSH_COMMAND or another git setting, or when boot pull fails but plain git fetch works."
parent: lore/git-and-state-safety.md
---

# An Environment Override Must Add to the User's Transport Config

**Rule:** add to the user's transport setting; do not replace it. Add options only to a program
whose options are known (`ssh`). Resolve the setting for each repo, in git's order.

**Why:** `GIT_SSH_COMMAND` has precedence over `core.sshCommand` and `GIT_SSH`. From v14 to v49 the
framework set it to plain `ssh` to make git non-interactive. This replaced deploy keys and wrappers:
the boot pull failed, a plain `git fetch` worked, and the session started from old Lore. Two
independent sessions found this on 2027-01-01.

**Design check for each environment override:**

- Which setting of higher or lower precedence does it hide?
- Which child scripts get this environment? `workspace_refresh` passed it into `workspace-pull`, so
  a repair of that script alone was not sufficient.

The repair status is in [the backlog](framework-improvements-backlog.md), § Workspace & Environment.
Related: [Auto-Pull Mechanism](auto-pull-mechanism.md).
