---
lore: 1
type: topic
summary: "Suite tests that depend on the date or the platform are test defects; a fixture that means never due must be impossible on every date."
parent: lore-context.md
---

# Suite tests that depend on the date or the platform

A test fixture that means "never" must be impossible on every date. A test that
expects a platform file (for example a launchd plist) needs a platform branch.

Example: three `test_lrb` failures on v49 were test defects.

- The "never due" schedule `0 0 1 1 *` is due on 1 January, so two tests failed
  only on that date.
- One test expected a launchd plist on Linux.

The v50 candidate fixes them with `0 0 31 2 *` (never matches) and a platform
branch. The assertions did not change.
