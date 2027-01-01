---
lore: 1
type: topic
summary: "How remote git calls keep the user's SSH command: two homes of one rule, resolution order, open limits, backlog, v50 release record."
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

These are also in `release-notes/50.md` of `lore-framework`.

- A wrapper, a different client, or a `GIT_SSH` program gets no `BatchMode`
  or `ConnectTimeout`.
- Submodules get the parent's command only when the framework adds its options
  (an `ssh` program, or a command from the environment). A wrapper in the
  parent's local config does not reach them. Plain `git pull` is the same.
- Clone: a `core.sshCommand` from `includeIf "gitdir:..."` is not seen before
  the repo exists. `workspace-pull` uses plain `ssh`, and the clone can fail
  (v49 too).
- The upstream version check of `/lr:check` (`plugin_scan`) calls
  `network_env()` with no repo, so it reads the current directory.

## Backlog

`lore-architect` keeps the backlog. Items from this work: the `includeIf`
clone case; the `plugin_scan` call with no repo; and no unit tests for the
`workspace-sync` fetch and push, or for the `workspace-pull` phase 0 pull,
through a wrapper.

## Release state

The rule is released in v50 (2027-01-01): `lore-framework` `main` and tag
`lr--v1.50.0` at `e58b10f`; `lore-framework-dev` `main` after the version
stamp at `317a41e`. The release check passed on `63ca5f9` (Linux), and the
code review passed. Did not run: the lifecycle suite, TriLens, the quality
benchmark, macOS, Windows, and bash 3.2. The release did not include a plugin
install or update.

A v49 framework cannot pull its own release where the remote needs
`core.sshCommand`. Plain `git pull --ff-only` works there.

Tests of this rule read git config: see
[unit tests and git config](git-config-test-isolation.md).
