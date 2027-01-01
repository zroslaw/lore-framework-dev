---
lore: 1
type: topic
summary: "Keep tests independent of date and platform: never-due schedules, launchd plist only on darwin, how to simulate darwin on Linux, v50 suite baseline."
parent: lore-context.md
---

# Tests independent of date and platform

Three `test_lrb` tests failed on an untouched `main` on Linux on 2027-01-01.
The defects were in the tests, not in the product code, and v50 has the fix.

- For "never due", do not use a real date. `NEVER_SCHEDULE` was
  `0 0 1 1 *`, so the being's own task was due on 1 January. It is now
  `0 0 31 2 *` (31 February matches no date).
- `lrb` writes a launchd plist only on darwin. An install test must assert
  each platform, not expect the plist everywhere.
- To simulate darwin on Linux, import the standard library modules (for
  example `urllib.request`) before you set `sys.platform`. If not, the import
  fails on `_scproxy`.

## Baseline

The suite on the v50 release tree (Linux): 710 tests, 56 skipped, no failure.
A failure on Linux is thus not a known baseline failure. Compare with `main`
before you blame a change for it. The suite did not run on macOS for v50.

Related: [unit tests and git config](git-config-test-isolation.md).
