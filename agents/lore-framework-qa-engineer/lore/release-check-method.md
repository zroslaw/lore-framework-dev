---
lore: 1
type: topic
summary: "How to run the release check of a candidate: suites, fail-first proof, live comparison, and fixtures for SSH remotes without network."
parent: lore-context.md
---

# How to run a release check of a candidate

This method passed its first use on the v50 candidate (2027-01-01). The gate
policy is in `tests/testing-strategy.md`.

## Suites

- Run the suite on the candidate worktree, with `LR_FRAMEWORK_DIR` set to the
  candidate plugin worktree.
- Run the base suite also, to separate the old failures from the new ones.
- An old failure can be a test defect:
  [date and platform dependent tests](date-and-platform-dependent-tests.md).

## Fail first

- Extract the base plugin with `git archive <base> | tar -x` into a new
  directory under `.tmp/`, and point `LR_FRAMEWORK_DIR` at it. The shared
  checkout does not change.
- Read why a new test fails on the base. A `TypeError` from a new function
  signature proves no behavior. Count the tests that fail on behavior.

## Live check

- Make a scratch workspace under `.tmp/` with a clone that is one commit
  behind. Run preflight and `workspace-pull` from the base and from the
  candidate, side by side.
- To test remote calls (also push) without network, use a local SSH stand-in
  script with `ssh://host/<absolute path>` URLs.
- Set `GIT_CONFIG_NOSYSTEM=1` and `GIT_CONFIG_GLOBAL`, so that the git config
  of the host has no effect.
- `workspace-sync` publishes only a repo that has `lore-repo.md`. It treats a
  fixture without this file as a source repo.
- Before you call a surprising result a defect, compare it with plain git in
  the same state.
