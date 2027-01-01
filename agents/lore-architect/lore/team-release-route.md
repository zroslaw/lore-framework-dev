---
lore: 1
type: topic
summary: "Team release route: the engineer builds the full candidate on release branches, QA checks that exact tree, then only the release notes change before merge and tag."
parent: lore/gates-and-review-discipline.md
---

# Team Release Route

This route worked for v50 (2027-01-01), with about 25 minutes of team work.

1. `lore-framework-engineer` builds the **full** candidate on `release/v<N>` worktree branches:
   fix, `VERSION`, manifests, and release notes with the gate lines open. The engineer pushes only
   those branches.
2. `lore-framework-qa-engineer` does the release check on that exact tree.
3. The engineer changes only the release notes, merges to `main`, tags, and stamps the dev repo.

**Why:** a gate result belongs to one artifact state, so the checked tree must be the shipped tree
(`post-convergence-edits-need-their-own-gate.md`). A check of the fix branch alone does not cover
the version files.

- Start the engineer and QA as `general-purpose` subagents that boot themselves. Use `SendMessage`
  to resume the same engineer for the release step.
- Shared checkouts from which sessions load the framework stay on the old version. The install is
  a separate step, with its own security check.

A small defect before this route: verify the fact in the source, write a short design and a backlog
item, and let the engineer push only fix branches. Then review the diff, run the new tests, and do
one live check.
