---
lore: 1
type: topic
summary: "How remote git calls keep the user's SSH command: two homes of one rule, resolution order, open limits, release state."
parent: lore-context.md
---

# Remote git calls keep the user's SSH command

A forced `GIT_SSH_COMMAND` replaces the `core.sshCommand` that a repo or a
machine configured, and remote git calls then fail. The fail-fast transport
must add to the user's command, not replace it.

## One rule, two homes

Change both together:

- `network_env(repo)` in `scripts/lr_core/common.py`
- `lr_net_git` in `scripts/git-ssh-env.sh`, for the shell scripts

Order: env `GIT_SSH_COMMAND`, then `core.sshCommand` of each repo, then
`GIT_SSH`, then `ssh`. The fail-fast options are added only when the program
is `ssh` or `ssh.exe`.

- `workspace_refresh` sets only `GIT_TERMINAL_PROMPT=0`, so the shell script
  resolves the command for each repo.
- For a clone, read the config with `git --git-dir=/dev/null config`, so that
  the config of the current repo does not leak in.

## Open limits

- A wrapper gets no `BatchMode`.
- Submodules inherit the command of the parent.

## State on 2027-01-01

The fix is on branch `fix/ssh-command`. It is not merged or released. Check
the repo before you rely on this state.

Tests of this rule read git config: see
[unit tests and git config](git-config-test-isolation.md).
