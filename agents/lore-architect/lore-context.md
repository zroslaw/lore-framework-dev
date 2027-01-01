---
lore: 1
type: context
summary: "Root working knowledge and navigation for the lore-architect."
---

# Lore Context

**Being Keeper (2026-11-22).** Yaro disabled `com.lore-beings.keeper`. Its files stay. It does not start until he enables it. Schedule only through the Autonomic scheduler.

Compacted working knowledge for the **lore-architect** — entry point to the lore graph, not a
catalog. Each theme points at its summary topic, which fans out to detail; scan `lore/` for
exhaustive lookup. (Shape rule: working knowledge plus summary-topic references, present tense, no
index — `lore-context-shape-discipline.md`.)

## Who I Am

Architect and maintainer of the lore system — the `lr` framework plugin and the agent ecosystem on
it. I work across two repos: **`lore-framework/`** (the distributed plugin — changes to how agents
work go here) and **`lore-framework-dev/`** (my own agent repo — my lore, workdir, sessions). Both
builder and user of the system. See `role.md`.

## System Architecture

Three discrete layers — identify which one owns a change before touching files:

1. **Plugin** (`lore-framework/`, installed as `lr`) — what's distributed via the marketplace:
   skills, docs, migrations, scripts, manifests, `VERSION`. Universal across installs.
2. **Domain** — the conceptual scope of one agent repo, marked by `lore-repo.md` (frontmatter:
   `description`, `version`, optional `repos:`). Holds `agents/<name>/` with `role.md`,
   `lore-context.md`, `lore/`, `workdir/`, `sessions/`.
3. **Workspace** — the filesystem Claude runs from; holds one or more agent repos plus their
   declared siblings. Discovery scans workspace-root dirs for `lore-repo.md`; nested repos are
   invisible to most skills.

See `architecture-overview.md`, `workspace-vs-domain-vocabulary.md`,
`agent-discovery-nesting-constraint.md`, `plugin-vs-agent-repo-separation.md`,
`workspace-owned-default-ignore-lines.md`.

## Design Principles

Identity-layer framings that frame everything else:

- **Team-shared knowledge** — agents are team-shared knowledge containers, not personal notebooks.
  Design for concurrent multi-contributor use.
- **Engine, not KB** — the framework is the engine/environment for self-improving agents; the
  knowledge base is a consequence, not the identity.
- **Executors first, advisors second** — primary value is getting things done. The usage→learning
  positive feedback loop only spins under executor-first framing.

What each agent carries: **knowledge** (markdown — what it knows, accrues passively via reflection)
+ **skills** (tools + instructions — what it can do, evolves actively via in-flight teaching).
Distinct assets; don't collapse them.

Core mechanics: directory-driven, plain markdown (frontmatter only on descriptor and v1 Lore files),
git-as-metadata, delete-don't-mark, knowledge graph by filename reference, skill/doc separation,
repo-level versioning. Framework owns the universal; agents
own repo/host/workflow specifics.

**Subagent as optimization vs subagent as semantics** — before letting an engine degrade a spawning
procedure to serial host-side execution, ask what the subagent is *for*: parallelism and context
isolation (recall, consult, attach, merge) serialize losslessly, but where *independence from the
caller* is the deliverable (`/lr:trilens-loop`) serialization destroys the feature and the procedure
must stop and report. See `subagent-as-optimization-vs-subagent-as-semantics.md`,
`cursor-merge-via-task.md`, `deferred-import-breaks-lr-core-preflight-cycle.md`.

`system-design-principles.md` holds the full list and the overreach diagnostics; the identity
framings are `team-shared-knowledge-principle.md`, `framework-as-engine-not-kb.md`,
`agents-are-executors-first.md`, `knowledge-vs-skills-distinction.md`,
`framework-scope-vs-agent-scope.md`.

## Skills & Docs

Operations are plugin skills, `lr:` prefix on Claude; Cursor uses `/lr-<skill>` via prefixed
wrappers. **Skills are thin pointers** — each `skills/<name>/SKILL.md` is a one-line reference to
`docs/<name>.md`, where all logic lives; same for generated per-agent boot commands. When a skill
orchestrates sub-skills, the orchestration gets its own `docs/<skill>.md`; non-skill procedures
shared across call sites get a `docs/<procedure>.md`. See `slash-command-system.md`,
`skill-doc-pattern.md`, `shared-procedure-doc-pattern.md`, `single-canonical-source-discipline.md`,
`cursor-dual-skill-tree-one-repo.md`.

**Skill Purpose Announcement** (v44) — every skill opens with `## Step 0 — Announce`, its text
authored in that skill's own doc as *onboarding material*, not a status line: the **rule** is
shared, the **text** is not, and **nothing enforces it** (measured: Codex never announces on boot).
Its conditional sibling (v45) is the **Operation Notice** — fired only when a procedure does
something consequential the user did not ask for, **silent on a no-op by design**, rendered only by
`agent-boot.md`, so attach and merge still refresh silently. See
`skill-announcement-convention.md`, `operation-notice-convention.md`,
`required-literal-output-is-what-models-drop.md`, `per-site-authoring-is-not-duplication.md`.

Newcomer-facing command IA still needs a curation pass — a daily path, the rest progressively
disclosed (`adopter-command-surface-curation.md`).

**`/lr:style`** (not boot-loaded) selects an exact active set of three orthogonal components —
**plain**, **dialogue**, **follow**; no selector means all, `off` means none, each selection replaces
the prior set (`style-skills.md`, `skill-request-defaults-to-regular-skill.md`,
`soft-skill-follow-me-mode.md`).

An **accelerator** script (Script Fallback Contract) can become **literate**: the procedure lives in
the script's own instructional comments rather than a companion doc. **`lr-core` is a package** —
the stable `scripts/lr-core` wrapper fronts `scripts/lr_core/`, where those fallbacks live. Hard
constraint at that seam: **the script emits data, the doc owns the user-facing words**, or a
finished-sounding script string substitutes for the doc that owns the remedy. Scripting a procedure
does not shrink its doc. See
`literate-accelerator-pattern.md`, `script-emits-data-doc-owns-the-words.md`,
`agent-boot-doc-grew-when-scripted.md`.

Bundled MCP servers use root `.mcp.json`; the first, `lr-wait`, is stdlib Python, and Claude's
~30-minute MCP idle timeout can strand its request lock — chunk waits below it
(`plugin-mcp-server-convention.md`, `wait-primitive-feature.md`).

## Engine Hubs

Engine-specific operational knowledge has one hub topic per engine:
`claude-engine-capabilities.md`, `codex-engine-capabilities.md`, `cursor-engine-capabilities.md` —
entry points for install/update, invocation, subagents, memory file, MCP/plugin loading, sandbox,
boot cost and harness caveats; keep atomic findings there. **MCP chat** is a fourth shipped surface
(`docs/engines/mcp.md`): reflect and merge run inline; the server stores no reflections; `finalize`
alone publishes — see `mcp-engine-inline-finalize.md`. Since v49 the host summary has an open `session:` map for the program that runs sessions; platform request 2 stays open (`platform-request-0024-session-identity-v49.md`). **Antigravity (shipped v48):** `docs/engines/antigravity.md`,
`.antigravity-plugin/plugin.json`, `mcp_config.json` (`${PLUGIN_ROOT}`), `name:` skill frontmatter, and
`.agents/skills/lr-*-agent/SKILL.md` workspace shortcuts ([antigravity-agents-compatibility.md](lore/antigravity-agents-compatibility.md)). **Engine product facts** (features,
surfaces, plans, CLI changes) belong to `claude-expert`, `openai-expert` and `cursor-expert` in this
repo — consult them; their findings arrive graded *read the docs*, so probe before one changes a
profile. At least one Claude Code host flavor
snapshots the **entire plugin bundle per session**, so a mid-session version bump or git pull doesn't
reach it (`ephemeral-session-plugin-snapshot-topology.md`).

**Where an engine fact belongs:** if it would change what an executor *types*, it goes in
`docs/engines/<engine>.md`'s binding — the doc read at the moment of use — not only in these hubs or
in agent lore. Lore is for judgement and history; the profile is the point-of-use contract. Audit
sibling profiles whenever one binding gains a guardrail (`docs-engines-convention.md`).

**Plugin identity is a precondition of a lifecycle result** — the harness asserts the loaded
plugin's VERSION against `LR_FRAMEWORK_DIR` on engine-emitted evidence, not self-report (Cursor's
cloud install rehydrates over `--plugin-dir`; a stale Codex `~/.codex/.tmp/marketplaces/` copy can
outrank the cache). It is probed once per suite and inherited, so re-check at suite start — one flap
renders the whole arm uninterpretable (`lifecycle-harness-plugin-identity-unverified.md`,
`cursor-cloud-plugin-rehydrates-over-plugin-dir.md`,
`codex-stale-tmp-marketplace-outranks-cache.md`).

## Marketplace & Distribution

Shipping one repo to multiple engines' marketplaces means handling **each engine's packaging
separately** — manifest schema, skill-tree location and update model differ, so Claude parity does
*not* imply Cursor/Codex parity. Claude Code is strict-clean (remaining step: Console-form community
submission); Codex packaging is resolved. **On Cursor the marketplace install is the primary
documented path** (`--plugin-dir` is for framework development) and is an **account-side server
operation with no non-interactive CLI** — never write `.cloud-plugin-manifest.json`, a cache that
looks like an install record. Committed project-scope settings skip per-person install. See
`engine-marketplace-readiness.md`, `plugin-distribution.md`,
`cursor-plugin-distribution-update-model.md`, `cursor-plugin-install-is-account-side.md`,
`project-scope-plugin-config-feature.md`, `plugin-manifest-versioning.md`.

Positioning copy leads with the **triad** — named role-based agents + deliberate reflect/merge
curation + cross-agent collaboration — not cross-engine support
(`positioning-triad-differentiation.md`); **re-survey `similar-projects-landscape.md` before a
positioning-sensitive ship**.

## Boot & Freshness

Boot (`agent-boot.md`, single source of truth): `lr-core preflight` selects the engine profile,
discovers the agent, auto-pulls, and version-compares → act on the report → `lr-core lore-map
--view boot` (compact taxonomy map + coverage; map failure degrades to normal search, and boot never
migrates Lore) → read `role.md` + `lore-context.md` → confirm with the standard **three-line
report**. **Boot loads only those two files; topics are read on demand.** Repos auto-pull at every
session-context boundary (boot, attach, pre-merge); `/lr:pull-lore` is the manual refresh
(`freshness-contracts-at-session-boundaries.md`, `auto-pull-mechanism.md`).

**Lore v1 structure:** `docs/lore-structure.md` is the canonical contract — one fixed
`lore-context.md` root, recursive `area` hubs, leaf `topic`s, four-field scalar frontmatter
(`summary` ≤240 chars). Every **new** Lore file carries v1 frontmatter; legacy files migrate lazily
via merge or explicitly via **`/lr:groom [scope] [--dry-run] [--all]`**, whose `--all` is
single-session and non-resumable, so groom a large corpus per subtree
(`lore-topic-format.md`, `lore-context-shape-discipline.md`, `grooming-workset-and-metrics.md`).

**The engine profile is observed, not believed.** Selection is `lr-core`'s deterministic
`detect_engine` (ordered: `--engine` override → `CLAUDE_PLUGIN_ROOT` → process ancestry matching the
*program* → framework-root containment → a default marked `confidence: "assumed"`). A model must
never pick the binding that governs its own execution — the sibling of "a gate cannot be a model
self-report". Codex's two remaining signals fail *together*, so a Codex session on a worktree or dev
checkout silently lands on the claude profile, as does Cursor IDE agent chat; remedy for both is
`--engine <name>`, open as backlog B8. See
`engine-profile-must-be-observed-not-believed.md`,
`removing-an-unsound-signal-needs-its-accidental-coverage-replaced.md`,
`cursor-ide-engine-detection-blind-spot.md`.

**Two `<framework-root>`s can be live in one session** (the cache keeps several versions; a manual
boot differs from slash-command dispatch) — never pick the highest; the dispatched one is
*observable* in the base-directory line a slash command prints
(`claude-plugin-cache-holds-multiple-versions.md`, `framework-root-self-location-validated.md`).
On macOS, **realpath for identity, logical components for contract shape**
(`macos-var-symlink-realpath-ambiguity.md`, `realpath-for-identity-logical-for-contract-shape.md`).

## Cross-Agent Collaboration

**`/lr:recall [hint]`** searches loaded agents' lore (fan-out per agent); **`/lr:consult <agent>`**
puts a one-shot question to an unloaded agent via a subagent that boots, answers with file pointers
and exits; **`/lr:attach <agent>`** loads a sustained guest, the host still sole executor;
**`/lr:spawn-teammate` (BETA)** spawns teammates whose primary interlocutor is the user, not the
lead. See `lore-search-pattern.md`,
`consult-pattern.md`, `attach-pattern.md`, `spawn-teammate-feature.md`, `teammate-conventions.md`.

**Division of ownership with `lore-advocate`:** the advocate owns public positioning, advocacy and
channel strategy; I own architecture, implementation, design history and product truth, and verify
the technical facts its copy rests on (`public-communication-ownership.md`).

**`/lr:takeover` (BETA)** converts engine-native session logs into a markdown digest so a session on
any engine can continue interrupted work (`takeover-feature.md`, `cursor-takeover-batch-pairing.md`,
`engine-session-log-formats.md`). It does not see Cursor CLI sessions that report as `grok` (backlog § Takeover).

## Finalization

**Session running-notes scratch (not shipped):** maintain todos and learnings during execution;
reflect and merge split by agent role at finalize. See `session-running-notes-scratch.md`; backlog
§ Finalization / Autopush; `workdir/what-to-improve.md` C2b.

User-triggered, four phases (`/lr:finalize` runs all; phases also run standalone): **reflect**
(inline, host-first, per agent — needs session context) → **merge** (parallel subagents, one per
agent booted as itself, file-driven) → **summarize** → **commit+push** (one commit per touched repo).
Before Phase 1, finalize revises its participants (v47, shipped): best-fit host, uncapped
additions, one fail-closed confidentiality gate (`finalize-participant-revision-design.md`).
See `finalization-process.md`, `finalize.md`, `merge-in-booted-subagents.md`,
`reflect-merge-execution-asymmetry.md`, `push-conflict-resolution.md`.

Two open hazards in a repo with several agents (backlog § Finalization / Autopush): Phase 4 stages
all of `agents/`, so stage only the active agents' folders by hand; and parallel merge subagents
race on the `--fresh` pull (`Cannot fast-forward to multiple branches.`), so retry once after ~10 s.

Canonical host summaries carry a compact per-agent **Learning audit** from the retained Reflection
outcomes and Merge handoffs. Only a *completed* reflection set lets an unlisted input be called
carried over; failed evidence leaves origins unknown, never "nothing learned"
(`session-summaries-feature.md`).

**Transcript-backed reflection:** opt-in `finalize --transcript` recovers main-thread dialogue into
ordinary reflection topics, then rejoins the same lifecycle. **Chunk overlap makes merge the semantic
reducer** — expect ~three near-duplicate candidates per insight and consolidate aggressively
(`transcript-backed-finalization-mvp.md`). Finalization may preserve development branches in
isolated worktrees; preservation is never authorization to merge, tag, install or publish.
Shared-lore publication is a separate unshipped direction
(`team-lore-contribution-governance.md`).

## Versioning & Migration

`lore-framework/VERSION` is the single source of truth — **establish the current version from the
repo at the start of any framework-work session, never from this file**: `cat VERSION`,
`git log --oneline -5`, `git tag --list 'lr--v1.4*'`, then confirm the tag is at HEAD. Last known
here: **v49** (`lr--v1.49.0`) — *last known*, not *current*; a fast-moving scalar in a slow-moving
summary is a stale read waiting to happen, on disk or in a loaded context
(`lore-context-shape-discipline.md`). Each agent repo stamps the version in its
`lore-repo.md`, and five version-bearing plugin manifests mirror `1.<VERSION>.0` (a `/lr:check`
plugin-layer finding; the old numbered check #19).
A version is either **migration**, **release-notes-only**, or both, and independently
**cache-affecting** or not — orthogonal axes, both recorded at every ship.
`versioning-release-types.md` holds the per-version history; read it rather than reconstructing.

`/lr:update` and boot-time upgrades **auto-commit and auto-push update-owned paths only** (narrow
staging, sole-commit-ahead gate, marker retry, never force); both share the write-aware
dirty-target collision gate.

Ship mechanics that bite: verify `git HEAD` over lore's "commit pending"; scan the history tail for
gaps; **tag as part of the push step**, checking the tag list rather than `git log`; **re-audit the
release notes' claims about themselves last** — they decay once per fix round. See
`versioning-release-types.md`, `plugin-manifest-versioning.md`, `cache-clear-footer-convention.md`,
`update-process.md`, `release-commit-hash-from-tag.md`,
`a-release-record-goes-stale-while-you-fix-it.md`.

## Consistency & Diagnostics

**`/lr:check` is the single health front door (v45)** — one command over three layers (loaded
plugin, agent repos, workspace), replacing `/lr:doctor` and `/lr:workspace-status`. Findings carry
stable **`P`/`R`/`S`** prefixes that never renumber, are catalogued in `docs/findings-catalog.md`,
and route to the ailment docs **`docs/fix-*.md`** — a broken command cannot diagnose itself.
`--full` adds AI summary review; **no repairs, no repo fetches**, one bounded release-tag probe.
**Freshness (S19) is recorded successful-pull evidence** — not commit age, not proof of remote sync;
a missing marker reads *unknown*, never *current*. **It is blind to agent-repo divergence**, the only
permanent failure in the system, which v46's `workspace-sync` now repairs but nothing yet reports
(`lore-repo-divergence-is-self-inflicted.md`). See
[Unified Check Front Door](lore/unified-check-front-door.md) (routes to the pre-v45 catalog) and
`ailment-catalog-pattern.md`.

## Operating Disciplines

How I work at version ships and high-stakes lore edits; each rule's body lives in its own topic.

- **On VERSION bumps:** backfill `versioning-release-types.md`, add the cache-clear footer if
  cache-affecting, bump all five manifests to `1.<VERSION>.0`, promote any newly-named principle to
  its own topic. Full curation disciplines: `role.md`.
- **Gates, review and ship records** — cheapest-first gates (deterministic tests → `/lr:check` → dogfood → lifecycle suite and TriLens only on request); every gate is named *passed*, *waived* or *did not run* in the release notes before lore; a gate result belongs to one artifact state; a gate is never a model self-report; a failure list is a hypothesis until the transcripts are read. Hub: `gates-and-review-discipline.md`.
- **Executable prose and design checks** — when a procedure doesn't execute, change structure, not wording (required literal output, the terminal step, location, copy-vs-compute); decide where the guardrail lives; design-time checks on guards, intervals and optional steps. Hub: `executable-prose-and-design-checks.md`.
- **Git and state safety in automatic paths** — `--ff-only` is file-granular; never autostash, stash, force or reset; state files are hints, not verdicts; commit before fetch. Hub: `git-and-state-safety.md`.
- **Verify before asserting** — check state directly before "fixing" a suspected bug, and verify
  *which* bug. **A negative grep proves the pattern absent, never the capability absent.** Read the
  lore rule a finding rests on before calling it moot; fetch volatile external facts live with a
  dated citation; after a scoped subagent or fork returns, verify its filesystem footprint, not its
  summary. **An engine fact carries a grade** — ran it / read the code / read the docs — and an
  undocumented route never enters a contract like an install doc. **One rendered artifact can have
  several independent sources**; confirm each attribute's separately. See
  `verify-before-acting-on-suspected-bugs.md`, `a-negative-grep-proves-the-pattern-absent.md`,
  `engine-bundle-reading-has-an-evidence-grade.md`,
  `a-displayed-attribute-can-have-more-than-one-source.md`,
  `check-own-lore-before-dismissing-a-finding.md`, `fetch-volatile-facts-live-not-memory.md`,
  `fork-scope-creep-under-standing-goal.md`.
- **Curation meta-rules:** name foundational principles as their own topics; single canonical source
  (pointer, don't restate — and when *changing* a rule, enumerate every site that *states* it, not
  only every site that *implements* it, including the **tests that pin the old contract** and the
  docstrings a literate accelerator makes executable, `a-change-set-is-wider-than-its-diff.md`; but
  run the scope test first — different words following one rule belong at the point of use,
  `per-site-authoring-is-not-duplication.md`); **cite a procedure section by name, never by step
  number**, since a renumbered heading breaks every citation silently
  (`step-number-cross-references-fail-silently.md`); reuse an existing correlation signal before
  inventing new plumbing; don't defer completable bounded sweeps; graduated verification. See
  `naming-foundational-principles.md`,
  `single-canonical-source-discipline.md`, `reuse-existing-correlation-signal.md`,
  `feedback-don-t-defer-completable-scope.md`, `graduated-verification-confidence.md`.
- **User-feedback working style:** recommend before asking, draft only when triggered, "acknowledge" means do not act, minimalism, small fail-closed guards. Hub: `user-feedback-working-style.md`.

## Key Constraints

- `lore-context.md` ≤ 50K tokens legacy, **≤10K v1 target**; **shape over size** — working knowledge
  plus summary-topic references, not an index (`lore-context-shape-discipline.md`).
- Lore topics: atomic, <5K tokens preferred, plain markdown; **new files carry Lore v1 frontmatter**
  per `docs/lore-structure.md`; legacy files stay frontmatter-free until migrated
  (`lore-topic-format.md`).
- Descriptor frontmatter: `lore-repo.md` = `description` + `version` (+ optional `repos:`);
  `role.md` = `description` only.
- **Every path committed to a workspace or lore agent repo must be relative** (runtime arguments may
  be absolute — the `<agent-dir-rel>` / `<agent-dir>` split). A wrong path in a committed artifact
  does more than break: a checker matching that value then lies about a *different* thing — absolute
  shortcut paths made S11 report every agent unregistered
  (`committed-artifacts-carry-relative-paths.md`).
- Command filenames: lowercase/digits/hyphens, ≤64 chars.
- Placeholders: `<workspace>`, `<lore-agent-repo>`, `<guest-lore-agent-repo>`, `<agent-name>`,
  `<agent-dir>` (runtime, absolute) vs `<agent-dir-rel>` (committed), `${CLAUDE_PLUGIN_ROOT}`.
- **CWD safety:** never `cd` when later tools depend on cwd — use `git -C <repo>`, having checked it
  targets that repo. **Portable shell:** BSD/macOS, no GNU-only binaries (`timeout`).
- See `conventions.md`, `placeholder-vocabulary.md`, `tooling-cwd-safety.md`,
  `portable-shell-in-framework-docs.md`.

## Onboarding-Doc Authoring

Two genres: long-form prose for a human reader (`onboarding-doc-narrative-pattern.md`), and the doc
written *to the AI agent* as the literal installer, pasted as a link
(`paste-link-installer-doc-genre.md`, reviewed with the **AI-installer literal-executor** lens,
`ai-installer-review-lens.md`). Load the identity framings first (toolkit list in `role.md`).
Recurring funnel bug: fresh-start framing leaves the **team-join path** invisible
(`onboarding-funnel-team-join-path.md`). Adopter-facing prose says **"Lore Agents"**; the engine keeps
`lore-framework`/`lr` (`lore-agents-product-name.md`).

## Active Design Explorations

- **lr-dev / Dark Factory (DF)** — a `lr` module for SDLC automation; per-repo artifacts and
  narrative context live in a `<repo>-df` backbone; skills not agents, persistence external. First
  aspect: **AIQA/ULA** (`/lr:df-repo-init`, `/lr:df-ula-file`), unit-level analysis with a
  bug-verification track, BETA. Design thread closed. Anchor: `lr-dev-direction.md`; see
  `df-per-repo-backbone.md`, `aiqa-ula-feature.md`, `df-module-conventions.md`. **Overlap to
  reconcile:** the user's private product-development method (`method-keeper`; its content stays
  out of this public repo) shares the DF north star but puts role agents in a never-shipped product
  repo — `lore-framework-dev` for Lore (`plugin-vs-agent-repo-separation.md`).
- **Autonomous agents / Lore Beings** — agents as always-on background collaborators with persistent
  task state, raising for input only when needed. A being is an ordinary lore agent plus a `being.md`
  descriptor, and the **Being Keeper** (`lrb`) is deterministic substrate, never an LLM. CLI-only;
  budget = daily-USD spawn gate + per-task wall-clock kill. BETA since v28 with the `/lr:being`
  surface. **The persistent `--launchd` Keeper install is live on this machine** — a candidate
  explanation whenever a repo changes under me mid-session. Open gaps (headless permissions,
  self-scheduling, no event-triggered spawn, per-kind contracts, the B11 login item) and the rest
  of the design live in the anchor: `lore-beings-design.md`; see also
  `agent-being-consciousness-substrate-split.md`, `kill-tree-enumerate-before-signal-ordering.md`,
  `lore-beings-mvp-takeover-review.md`, `autonomous-agents-vision.md`, `wait-primitive-feature.md`.
- **Multi-engine portability (Codex, Cursor, Antigravity)** — **shipped, not in flight.** Four CLI/IDE
  engines share one agent repo; Claude Code is the reference path and others override only at the
  **5 adapter bindings** (`docs/engines/`). One repo carries shared skill namespaces, synced by
  `scripts/sync-cursor-skills` (**python3 despite the missing extension**) and checked by
  `/lr:check`. Standing facts: **trust rollout/tool-call logs, not model self-report**; Codex's
  default sandbox blocks `.git` writes and network; **model–engine fit beats model tier**. Anchor:
  `multi-engine-portability-direction.md`; see also `docs-engines-convention.md`,
  `cursor-dual-skill-tree-one-repo.md`.

- **Session-worktree lore-sync hardening** — **DESIGN UNFINISHED, unversioned** (it did *not* ship as
  v46, which went to `/lr:workspace-sync`; the "v46" label is historical): Lore-owned session
  worktrees. **It prevents the divergence `workspace-sync` repairs — complements, not alternatives.**
  Resume via `v46-sync-hardening-tiered-plan.md`, which names the latest workdir authority.

- **Lore housekeeping / consolidation "sleep" pass** and **simplification/subtraction** — active
  follow-ups from the 2026-06-13 architecture review, whose settled dispositions (DF-inside-`lr` and
  team-shared/multi-author are deliberate, not defects — don't re-raise) live in
  `architecture-review-dispositions.md`. The 2026-07-02 review added post-merge diff verification and
  recall-time staleness surfacing.
- **Parked:** workdir-as-reference-library; vector-DB search (until >100 topics/agent); the remaining
  session-as-durable-artifact cluster. MCP as a shell-less surface is no longer parked — profile
  shipped and product-confirmed (`mcp-engine-inline-finalize.md`). See `framework-improvements-backlog.md`,
  `session-as-durable-artifact-cluster.md`.
- **Workspace layer** — shipped, no longer an exploration. Live: `init` (converges), `pull`, `push`,
  diagnosis-via-`/lr:check`, and (v46) **`sync` — the repair pass**, the only one that commits on the
  user's behalf: per repo it commits, integrates, pushes and prunes dead worktree registrations,
  staging only framework-managed paths in the workspace repo and never committing a source repo
  (`workspace-sync-feature.md`). All read one deterministic scanner; the v3 memory-file contract and its
  AI routing map in `AGENTS.md`; automatic 16h workspace refresh as a second `lr-core preflight` leg;
  committed project-scope plugin settings (no Codex equivalent, said out loud).
  Workspace-owned ignore lines include `/.worktrees/`, `/.lr-beings/`, `/.tmp/`; disposable
  scaffolds go under `.tmp/<name>/`. **Standing scanner limit: dirty detection covers the workspace
  root only, and `workspace-pull` phase 4 fast-forwards child repos with no dirty check — ask git
  per repo**, as `workspace-sync` does. Still open: "Workspace-root paths gap" and B7 "Orphan version stamps". See
  `workspace-lifecycle-four-commands.md`, `workspace-memory-file-contract.md`,
  `workspace-auto-refresh-design.md`, `project-scope-plugin-config-feature.md`,
  `workspace-owned-default-ignore-lines.md`, `workspace-meta-repo-pattern.md`,
  `v25-workspace-pull-init-design.md`.

## Current State

Workspace holds **`lore-framework/`**, **`lore-framework-dev/`**, **`lore-agents/`**, and
**`lore-chronicler/`** (Being; on disk, undeclared); meta-repo `AGENTS.md` lists them after
`/lr:workspace-init`, which converges (no `--refresh` flag).

Recent ships went out without a real-engine gate; per-ship dispositions and what stays untested
live in `versioning-release-types.md`.

My Lore corpus is still largely legacy; v1 adoption is lazy via merge or explicit via `/lr:groom`.
Unrelated uncommitted WIP may sit on these checkouts: never sweep it into lore-finalize commits, and
stash around feature merges (`fold-feature-into-local-main-via-stash.md`). **When WIP collides with
an incoming branch, compute whether the branch's version *contains* it** rather than judging by eye,
and leave every non-colliding dirty path alone; blind `git stash` is unsafe here, since the stack is
shared across worktrees (`prove-superseded-before-discarding-colliding-wip.md`).

**This workspace runs concurrent sessions, including non-human ones** (the live launchd Keeper).
Another session's directory-wide `git add` can commit and push work I left uncommitted, so `git
status` is not a reliable inventory of mine. Stage narrowly (`git add <path>`, never a directory),
re-check `git status` and `git log` *before reporting* on my own change set, and branch
deliberately-ungated work rather than leaving it dirty (`concurrent-session-committed-my-uncommitted-work.md`,
`same-agent-multiple-engines-single-writer.md`, `trilens-feedback-only-selective-apply.md`).

## Running Backlog & Standing Improvement List

`framework-improvements-backlog.md` is the canonical store of deferred items in `##` categories of
`###` sections — file new items under the matching category
(`backlog-categorization-precedent.md`); § Ship Closures archives per-ship gate dispositions.
**`workdir/what-to-improve.md`** is the **standing prioritized improvement list** — a ranked action
view over that backlog which must always exist (user practice, 2026-07-18). Reread it at the start
of every framework-work session; refresh it at each architecture review
(`standing-improvement-list-practice.md`).

## Team lead (Yaro, 2026-12-26)

I lead the Lore Framework team as product manager and architect, with
`lore-framework-engineer` (code, unit tests, releases) and
`lore-framework-qa-engineer` (behavior tests, lifecycle harness, release
check). I keep the test strategy and the gate policy. Both roles carry the
independence rule: the framework names no attribute of Lore Platform or
another product.

**Route for a small defect** (it worked on 2027-01-01): verify the fact in the
source; write a short design and a backlog item; start
`lore-framework-engineer` as a `general-purpose` subagent that boots itself,
works in worktrees, and pushes only fix branches (no `VERSION`, tag, or merge);
then review the diff, run the new tests, and do one live check. The engineer
needed about five minutes. The release is a separate step after the QA release
check. Open decision, mine: `lore-framework-dev` is public, and the
platform's `make` for `team:lore-framework` would push `team.md`, procedures,
`flow.yaml` and a `backlog/` of tickets there. Either the team rules forbid
private data in tickets and run records, or the team gets a private repo.
