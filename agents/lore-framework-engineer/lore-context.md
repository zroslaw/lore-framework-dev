---
lore: 1
type: context
summary: "Initial working knowledge and navigation for this agent."
---

# Lore Context

`role.md` is the authority for the role.

- Remote git calls must keep the user's SSH command. The rule has two homes
  that change together: [SSH command rule](lore/remote-git-ssh-command.md).
  The rule is released in v50; the topic has its open limits and backlog.
- Release steps that work: [release steps](lore/release-steps.md).
- Unit tests that read git config must isolate it:
  [unit tests and git config](lore/git-config-test-isolation.md).
- Tests must not depend on the date or the platform. The v50 suite passed on
  Linux with no failure:
  [date and platform](lore/date-and-platform-independent-tests.md).
