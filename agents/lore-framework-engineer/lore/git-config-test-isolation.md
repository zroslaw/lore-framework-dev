---
lore: 1
type: topic
summary: "Unit tests that depend on git config must isolate it; give a probe alias its own name."
parent: lore-context.md
---

# Unit tests and git config

- A unit test that depends on git config must set `GIT_CONFIG_NOSYSTEM=1` and
  its own `GIT_CONFIG_GLOBAL`. If not, the config of the machine changes the
  results.
- A git alias cannot override a built-in command. Give a probe alias its own
  name.

Related: [the SSH command rule](remote-git-ssh-command.md),
[tests independent of date and platform](date-and-platform-independent-tests.md).
