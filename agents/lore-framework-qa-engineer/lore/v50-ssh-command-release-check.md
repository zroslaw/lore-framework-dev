---
lore: 1
type: topic
summary: "v50 (SSH command) release check: the verdict, the gates that did not run, and the measured residual limits of SSH command handling."
parent: lore-context.md
---

# v50 (SSH command): verdict and residual limits

The release check of the v50 candidate passed (2027-01-01). The real-engine
lifecycle suite and TriLens did not run (not requested). macOS and Windows did
not run. The method is in
[how to run a release check](release-check-method.md).

## Residual limits, measured

- `workspace-pull` clone: the framework does not see a `core.sshCommand` from
  `includeIf "gitdir:..."` before the repo exists. It then sets plain `ssh`,
  and the clone fails where a plain `git clone` works. v49 has the same
  failure.
- Submodules get the command of the parent only when the framework adds its
  options (program `ssh`). With a wrapper in the local config of the parent,
  they do not get it. Plain git does the same.
- The unit tests do not cover `workspace-sync` fetch and push, or the
  workspace-root pull, through a wrapper. Both passed by hand.
- A host whose system git config sets `core.sshCommand` to a wrapper shows the
  v49 defect: preflight and `workspace-pull` fail where plain git works.
