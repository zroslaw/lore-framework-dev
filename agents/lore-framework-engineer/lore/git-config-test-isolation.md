---
lore: 1
type: topic
summary: "Unit tests that depend on git config must isolate it; probe alias naming; test_lrb baseline failures of 2027-01-01."
parent: lore-context.md
---

# Unit tests and git config

- A unit test that depends on git config must set `GIT_CONFIG_NOSYSTEM=1` and
  its own `GIT_CONFIG_GLOBAL`. If not, the config of the machine changes the
  results.
- A git alias cannot override a built-in command. Give a probe alias its own
  name.

## Baseline on 2027-01-01

3 tests in `test_lrb` (Keeper install and one-shot tests) failed on the
untouched `main` on a Linux machine. Compare with `main` before you blame a
change for these failures.

Related: [the SSH command rule](remote-git-ssh-command.md).
