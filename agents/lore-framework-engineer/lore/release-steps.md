---
lore: 1
type: topic
summary: "Release steps that worked for v50: release branch, gate-results commit, notes correction, moving dev main, push to main from the worktree, dev version stamp."
parent: lore-context.md
---

# Release steps that work

`role.md` and `docs/conventions.md` of `lore-framework` have the release
rules. These steps worked for v50.

1. Keep the approved fix commit. Add the release commit on `release/vN`.
2. If a fix of tests or of a gate makes a line of the release notes false,
   correct the notes before the release check.
3. After the release check, add one gate-results commit. Only
   `release-notes/N.md` can differ from the checked hash. Prove it with
   `git diff --stat`.
4. `lore-framework-dev` `main` moves during a release, because other sessions
   finalize. Merge `origin/main` into `release/vN`, run the suite again, and
   push. Never force.
5. Push `main` from the worktree (`git push origin release/vN:main`). The
   shared `lore-framework` checkout then stays at the old version.
6. The dev version stamp (`lore-repo.md`) comes in step 2 of the release.
   Until the plugin is updated, a boot reports the dev repo as newer than the
   framework. This is expected.

Related: [the v50 release record](remote-git-ssh-command.md).
