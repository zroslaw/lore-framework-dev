---
lore: 1
type: context
summary: "Root working knowledge and navigation for the Lore Framework QA engineer: release check rules and topic links."
---

# Lore Context

`role.md` is the authority for this role. Yaro made the Lore Framework team an
engineer and a QA engineer on 2026-12-26; `lore-architect` leads.

## Release check

- Run the candidate suite and the base suite, and read why a new test fails on
  the base. Method: [how to run a release check](lore/release-check-method.md).
- Compare a surprising git result with plain git before you call it a defect.
- A red test can be a test defect that depends on the date or the platform:
  [date and platform dependent tests](lore/date-and-platform-dependent-tests.md).

## Versions

- The v50 (SSH command) candidate passed its release check, with residual
  limits: [v50 verdict and limits](lore/v50-ssh-command-release-check.md).
