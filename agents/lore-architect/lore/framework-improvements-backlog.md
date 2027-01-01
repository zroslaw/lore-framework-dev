---
lore: 1
type: topic
summary: "Canonical unranked backlog of deferred framework improvements, open questions, and archived ship closures."
parent: lore-context.md
---

Running backlog of framework-level improvements, deferred items, and open questions. Maintained by the lore-architect. Check and add to this as design conversations close without shipping everything, or as real-world usage surfaces gaps.

**Structure (since 2026-07-19):** items are grouped under top-level **categories** (`##`), each holding the topical sections (`###`) that used to be flat. Categories: Major Directions · Session Lifecycle & Durability · Knowledge Quality & Curation · Multi-Agent Collaboration · Workspace & Environment · Framework Upkeep, Distribution & Docs · Ship Closures (archive). Each item has a one-line what + why + rough trigger or status. Promote an item into its own lore topic (and its own design draft in `workdir/`) when it becomes active.

## Major Directions

### Autonomous Agents / Lore Beings

- **Autonomous background agents** — re-frame lore agents from session-bound interactive workers to always-on collaborators with persistent task state, asking for input only when needed. Implications across process model (daemonization), state model (task state, not just lore), communication model (agent → user channels), reflection model (autonomous reflect triggering), and multi-agent surface (switchboard for N parallel agents). Status: parked vision, no design doc yet. Concrete first step: `/lr:spawn-teammate` via Agent Teams. See `autonomous-agents-vision.md`.
- **`being.md` and `create-agent.md` step 8 disagree about who decides registration (v44).** v44's draft makes `/lr:create-agent` register the agent it creates (step 8 runs the Register Agent procedure, step 9 names `/lr:workspace-push`), while `docs/being.md` keeps its opt-out — "do not register a shortcut unless the user asks". The user declined twice to change the being path, so the opt-out stays, but the coupling now rests on a cross-doc inference (step 8 defers to callers; `being.md` step 3 is the caller declining) — exactly the seam where obligations get dropped. The two also disagree about *who decides*: step 8 forbids asking, `being.md` says "unless the user asks". **Do:** settle the decision owner explicitly in one place when v44 resumes. See `create-agent-registers-what-it-creates.md`, `the-terminal-step-is-the-step-that-gets-dropped.md`.
- **Autonomous-agents substrate findings** — concrete macOS building blocks identified: tmux for the process layer, iTerm2 Python API for GUI control, Claude Code hooks (`Stop`, `Notification`, etc.) as the signal source (strictly superior to regex triggers), escape sequences for status surface (tab color/title), `terminal-notifier` for click-actionable notifications, and a Python switchboard daemon under `launchd` for orchestration. Security: never bind `0.0.0.0` without auth — RCE risk; prefer narrow HTTP API in front of the iTerm2 socket over raw socket exposure. Parked while Agent Teams experiment runs. See `autonomous-agents-substrate.md`.
- **Autonomy ladder — six-step dependency order (2026-07-19 brainstorm).** The micromanagement pain decomposes into autonomy in *depth* (carry a task to completion), autonomy in *time* (exist without invocation), and autonomy in *organization* (teams/hierarchy, feedback-not-instructions). Build order:
  1. **Definition-of-done / quality-gate convention** — a lore/`role.md` convention where each agent declares its definition of done, self-run quality gates, and decisions it makes without asking. Sharp framing: *every micromanagement instruction is lore that failed to be captured.* Cheapest, buildable now.
  2. **Feedback-to-lore tightening** — make "user gave a correction" a first-class reflection trigger so micromanagement monotonically decreases; enables the manage-by-feedback model.
  3. **Autonomous finalization policy** — gated self-reflection: agent writes reflections unattended; merge into team-shared lore on a reviewed cadence. Policy change from "user-triggered only"; prerequisite for any unattended existence.
  4. **Persistent task state** — per-agent durable backlog (e.g. `workdir/tasks/`) surviving sessions, so any boot (scheduled or interactive) resumes standing work. The vision doc's flagged state-model gap.
  5. **The living loop** — scheduled boots + `lr-wait` + task backlog = an agent that "lives." Budget caps and kill switch are part of this step, not an afterthought.
  6. **Teams & hierarchy** — the org layer (delegation, escalation contracts, high-level tasking). Build last; multiplying agents that still need micromanaging multiplies the pain.
- **Lore Beings — existential tasks + Being Keeper (formerly "Agent Beings"; DESIGN SETTLED 2026-07-19).** User-articulated elaboration of autonomy-in-time: an agent is a **being** with a declared lifecycle of **existential tasks** — e.g. *morning wakeup* (boot, pull, review backlog, plan the day, schedule intraday work sessions), *night sleep* (reflect, finalize, consolidate — converges with the "sleep pass" § Knowledge Quality), *weekly self-reflection* (long-range self-improvement). The **Being Keeper** — deterministic daemon, not LLM — is the "unconscious substrate / operating system": reads per-agent **`being.md` descriptors** (existential task list, schedules, budgets, autonomy level), spawns headless engine sessions on schedule, monitors status/logs/token spend, enforces budget caps, and accepts **schedule requests from beings** (file-outbox channel, symmetric to `lr-emit`) so a being can schedule its own future sessions. `lr-wait` remains the *synchronous, in-session* wait primitive; the Keeper owns *between-session* existence. Status: **design settled in a 2026-07-19 design dialogue** — full agreed design in `workdir/draft-lore-beings.md` (superseded and replaced `draft-agent-beings.md`); anchor topic `lore-beings-design.md`; nothing shipped. Next step: MVP build ("the Chronicler lives for a week"). See `lore-beings-design.md`, `agent-being-consciousness-substrate-split.md`, `autonomous-agents-vision.md`, `autonomous-agents-substrate.md`, `wait-primitive-feature.md`.
- **Keeper hardening findings from real-engine lifecycle verification (2026-07-20).** Gaps surfaced building the `LR_LIFECYCLE_KEEPER=1` Keeper scenarios; filed as findings, none silently patched into `lrb.py` without a doc/test update (they are user-facing schema/design decisions). `cursor` cost-blindness (item 1, `--session-cost-usd` now mandatory for cursor like codex) fixed 2026-07-20 — see `docs/beings.md`, `lrb.py:cmd_engines_add`, `test_lrb.py:TestCliSubprocess.test_engines_add_cursor_kind_requires_session_cost`. Remaining:
  1. **`claude` kind has no `--plugin-dir` mechanism** — `spawn_session` passes `--plugin-dir` only for cursor, so a claude-kind being loads `lr:` skills only if the configured engine `command` itself bakes in `--plugin-dir` (a wrapper script). An operator following `docs/beings.md` literally gets a being that can never load Lore skills. Fix: add an explicit `--plugin-dir` config field for the claude kind, or document the wrapper requirement in `docs/beings.md`. See `engine-kinds-design-decision.md`.
  2. **Test-harness retry for cursor backend flakiness** — cursor-agent's own backend showed transient connection-loss/crash failures on 2026-07-20 (not a Keeper/test bug). Proposed: a capped 1-retry for connection-loss/crash-shaped outcomes scoped to the *test harness* layer (not `lrb.py` — a `timeout`/`crashed` ledger entry is the correct real Keeper signal), with a visible notice when it fires so a real regression isn't masked. See `cursor-agent-real-invocation-contract.md` § Backend reliability.
- **Budget-enforcement leaks found in `lrb.py` code review (2026-07-20).** The daily-usd spawn gate is softer than the "deterministic, unbypassable" framing implies. Deferred deliberately — precise cost accounting isn't the priority at the current PoC phase — but tracked so it doesn't get lost before the Keeper is trusted with real unattended spend:
  1. **Midnight-spanning sessions silently drop cost, in either day** — `_finish` only credits `spent_today_usd` when `started.date() == now.date()` (`lrb.py:1345-1346`). A session starting at 23:58 and finishing at 00:03 has its cost counted nowhere, not misattributed — the daily cap never sees it. Nothing restricts existential-task schedules from firing near midnight.
  2. **No mid-flight USD governor** — the gate (`lrb.py:1051`, `1158`) only checks *finished*-session cost; a single already-running session has no cost ceiling in flight, only a wall-clock kill (up to `MAX_TIMEOUT_MINUTES` = 24h).
  3. **Concurrent-spawn race bypasses the daily cap** — if N tasks for the same being come due in the same 30s tick, each spawn's budget check reads `spent_today_usd` before any prior spawn in that tick has reported cost back, so N concurrent sessions can collectively overshoot `daily_usd` by up to (N−1) sessions' worth. Fix direction for all three: accrue cost by session-*start* day (or split across the boundary), and reserve/pre-commit estimated cost at spawn time rather than only at `_finish`.
- **`docs/wait.md` must state `lr-wait`'s real ceiling and its non-reentrant lock (2026-07-25).** Measured on Claude Code: a single `sleep`/`wait_for_event` call is killed by the engine's MCP idle timeout (`CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT`, default 30 min), and the abort leaves the server's single-request lock held with the task id already gone — so `TaskStop` cannot clear it and every later call returns `busy` for the rest of the session. A being or headless agent asking for a multi-hour wait hits both, and the second one silently disables the primitive. Minimum fix: document the ~29-minute practical chunk size, the per-server `timeout` override, and the backgrounded-shell-timer fallback. Better fix: make the busy guard recoverable from an engine-side abort (stale-lock timeout or explicit reset). Not fixed in v30. See `wait-primitive-feature.md` § Long-wait operational limits, `claude-engine-capabilities.md`.
- **Unattended full-permission task execution — trust/security gap (2026-07-20).** Broader and sharper than the existing § Merge Quality / team-shared-lore trust item below: self-scheduling and most real work require `permission_mode: full`, and under team-shared lore, auto-pull means a teammate's push to a being's task content or `being.md` auto-executes headlessly (Bash/Write access, on a schedule) with **no user-triggered review gate** before it runs — unlike `/lr:merge`, which stays user-triggered. Compounded by no notification channel: a bad push to a full-permission being fails silently until someone runs `lrb status`. A being has actual execution capability, not just influence over a future session's reasoning, so this deserves its own threat-model pass rather than folding into the general lore-trust item — options include scoped `--allowedTools` per being instead of blanket full-permission, a pre-execution diff/review gate on task-content changes, and at minimum a push-notification-on-failure channel. Deferred deliberately at the current PoC phase (per user, 2026-07-20) — not urgent, but should not ship past BETA unaddressed. See `lore-beings-mvp-takeover-review.md`, `agent-being-consciousness-substrate-split.md`.
- **The Keeper's login item shows as `python3.14` with a blank icon — `lrb install` should ship a named, iconed wrapper (found 2026-09-05, Intel macOS 26.6.2).** `cmd_install` writes `ProgramArguments[0] = sys.executable` (`lrb.py:1511`), so every macOS Being Keeper appears in **System Settings → General → Login Items & Extensions → App Background Activity** as a bare interpreter name with the generic document icon — the user has no way to tell what that row is or that it is theirs, and it is the first thing a prospective adopter sees of the daemon they just let run at login. **Do:** have `lrb install` lay down a small bundle in `~/.lore-beings/` whose main executable is named `Lore Keeper` and `execv`s into the interpreter, stamp a custom icon on that file, and point `ProgramArguments[0]` at it. **Blocker before shipping:** the strip-signature-then-set-icon step is verified on Intel only; arm64 mandates a signature, so it must be re-tested on Apple Silicon. Until this ships, any hand-applied fix on a machine is reverted by the next `lrb install`. The mechanism, the two rejected alternatives (`AssociatedBundleIdentifiers`, `/usr/bin/open`), and the implementation constraints are canonical in `keeper-login-item-name-and-icon.md` — don't restate them here.

### lr-dev (SDLC Extension)

New module/mode for development & SDLC automation; first feature is bug-finding & test-coverage. Anchor topic: `lr-dev-direction.md`. Full design in `workdir/draft-lr-dev.md` + `workdir/draft-lr-dev-quality.md` (active exploration). North star: autonomous "dark-factory" SDLC (see `autonomous-agents-vision.md`).

**Direction reframed 2026-06-01 — context agents on existing primitives** (now leading; the three-tier / new-repo-kind / two-gate design is the superseded heavier alternative). Per-repo artifact knowledge is custodied by an ordinary **context agent** (one per source repo), housed in a shared per-repo agent repo. This dissolves most of the backlog items that were specific to the old machinery — see the struck items below. New framings landed as lore topics: `framework-defined-role-pattern.md`, `agent-split-only-when-forced.md`. See `lr-dev-direction.md` § Leading direction, `workdir/draft-lr-dev.md` §1A.

**First in-plugin BETA feature 2026-06-03, DF-renamed 2026-06-07 (local, v16 deferred):** AIQA/ULA — `/lr:df-repo-init` + `/lr:df-ula-file`. Layout: `df/` + `df/aiqa/` module subtree with `df-` skill prefix (supersedes `dev-`). See `aiqa-ula-feature.md`, `df-module-conventions.md`.

**Per-repo DF backbone, skills not agents — DESIGN LOCKED + RENAME LANDED 2026-06-07** (the leading direction; the context-agent framing above is demoted to a prior step). Per-repo artifacts + narrative context live in a `<repo>-df` mirror (DF = Dark Factory; the backbone the DF runs on) — per-file "Source File Lore" dirs under a top-level `repo-lore/`, lazy creation as a coverage map, `file-lore.md` narrative landing + flat structured aspect subdirs like `ula/`. No agent — lr-dev standardizes layout + procedures at the framework level; the per-repo instance is the DF repo + config. The DF/ULA design thread is **CLOSED** (all five open items resolved); ULA validated end-to-end. See `df-per-repo-backbone.md`, `df-module-conventions.md`, `ula-designed-for-multiple-runs.md`, `provenance-header-concept.md`, `ula-artifact-granularity.md`, `ula-narrative-vs-structured-output.md`, `ula-validated-turbo-boost-switcher.md`.

- ~~**Migrations must walk the new repo kind**~~ — *moot under the reframe.* No new `dev-repo-lore.md` repo kind; a context agent's normal `lore-repo.md` is already walked by `/lr:update`, boot auto-upgrade, and version-check/auto-pull. (Was: repo-lore stores would carry their own framework `version` needing recognition/migration/stamping.)
- ~~**Three-tier knowledge model + repo lore (write-gated)**~~ — *superseded.* No middle tier and no two-gate write capability; per-repo knowledge is an ordinary agent's lore (written only by that agent via reflect/merge — native write-isolation). The objective/subjective cut survives as reflection discipline, and the agent-agnostic property via housing in a shared per-repo agent repo. The `product/` ÷ `technical/` split is a filing-category dir inside the one context agent (`agent-split-only-when-forced.md`), not separate tiers/agents. See `lr-dev-direction.md`, draft §1A.
- ~~**Reusable multi-lens review skill**~~ — *shipped in framework v30 (2026-07-25) as **core**, not as a DF-module skill.* `parallel-reviewer-fanout-pattern.md` was promoted to `/lr:trilens-loop`; filed here as `lr:dev-review` (draft §6), but the pattern is domain-agnostic (doc sweeps, lore edits, not just code) so it ships in the core namespace with DF/AIQA as a consumer. See `trilens-loop-feature.md`.
- ~~**Context-agent generator**~~ — *moot under the DF-backbone direction.* No context agent to generate; the per-repo instance is a DF repo + config, emitted by an aspect-agnostic DF-repo-init skill (below). See `df-per-repo-backbone.md`.
- ~~**Aspect-agnostic DF-repo-init skill**~~ — *done 2026-06-07.* `df-repo-init` graduated out of `aiqa/` to `df/repo-init.md`; scaffolds `<repo>-df` (config + `repo-lore/` + README), aspect-agnostic. See `aiqa-ula-feature.md`, `df-module-conventions.md`.
- **DF-repo migration** — migrate the existing `My-Turbo-Boost-Switcher-aiqa` → the new `…-df/repo-lore/<file>/ula/…` layout. Small, deferred. (A fresh `df-ula-file` on `CheckUpdatesHelper.m` already produced the correct layout — see `ula-validated-turbo-boost-switcher.md`.) From `df-per-repo-backbone.md` § Parked.
- **Above-file / repo-level DF layers** — a DF-repo-wide layer above per-file, beside `repo-lore/` (`file-lore.md` links "out to repo-level topics"; repo-wide context, cross-cutting aspects, run/task state). Parked. From `df-per-repo-backbone.md` § Parked.
- ~~**Provenance Header schema lock**~~ — *done 2026-06-07.* Locked into `df/aiqa/schemas/provenance.schema.json`; `source-sha` corrected to `git hash-object`. See `provenance-header-concept.md`.
- **Incremental ULA run algorithm** — detail the SHA-compare + per-unit *merge* flow (storage/identity model locked; the merge algorithm is still implementation-level work for whole-repo sweeps). See `ula-designed-for-multiple-runs.md`.
- ~~**ULA artifact granularity decision**~~ — *resolved 2026-06-07: per-file, grouped (`units: []`), unit-as-a-field. LOCKED.* See `ula-artifact-granularity.md`.
- ~~**Plugin-side naming ripple**~~ — *done 2026-06-07.* Full DF rename landed: `df/` module, `df-repo-init` + `df-ula-file` skills, `repo-lore/` tree. See `aiqa-ula-feature.md`.
- ~~**DF glossary draft**~~ — *done 2026-06-07.* `workdir/draft-df-glossary.md` created, current with the locked decisions.
- **Open seams** — `file-lore.md` authoring conventions (which narrative belongs file-level vs unit-level) + staleness between non-lr-dev touches; aspect-skill ergonomics (QA-only vs context-only vs combined passes); scenario→code binding; generated-vs-human de-dup; **re-validate ULA gap analysis on a file that HAS tests** (the end-to-end run was test-less). Tracked in `lr-dev-direction.md` § Open decisions and draft §9.
- **DF-repo conventions** — per-file-dir layout (`file-lore.md` + flat aspect subdirs like `ula/` with grouped per-file artifacts under `repo-lore/`), lazy-creation-as-coverage-map property, composite-build template, retention/pruning policy. Generalizes the old quality-repo-conventions item (`reports/`/`bugs/`/`scenarios/`/`tests/`/`manifest.yaml`, composite build, manifest schema). Largely realized in `df-repo-init`; remaining = composite-build + retention. See `df-per-repo-backbone.md`, `quality-repo-architecture.md`.
- **Promote the file-quality workflow script** — the prototype lives in `workdir/draft-lr-dev-file-quality-workflow.js`. When stable, move to the plugin's `workflows/` dir (or a `lore-dev` sibling plugin) so it's invokable as `Workflow({ name })` rather than `Workflow({ scriptPath })`. New item from the prototype.
- **Whole-repo sweep skill** — `lr:dev-quality-sweep`: orchestrator that reads the manifest, picks N stale files, runs the per-file workflow on each, persists File Reports, updates the manifest. Daily-cron-friendly (budgeted bottom-N rolling). Sits on top of the per-file workflow; depends on quality-repo conventions.
- **Automated SDD (Spec-Driven Development) — light DF prototype.** User-raised 2026-06-05. The pitch: a setup of environment + workflows where the user talks to an agent purely from the **product perspective**, and the agent does the rest internally — automatically tracks specifications, checks their internal consistency and alignment, writes code from the spec, writes and executes tests, and raises issues whenever something is wrong, misaligned, or contradicts another spec/code/test artifact. The framing is *first prototype of the Dark Factory, light version* — a graduation rung between today's per-file ULA aspect (one human-bounded analysis pass on existing code) and the full autonomous DF SDLC (continuous closed-loop product → code → test → issue). Expected to live as another aspect (or aspect cluster) on the DF backbone alongside `ula/` — specs as a first-class artifact kind under `repo-lore/<file>/` (or a new above-file repo-level layer for cross-file spec sets), with consistency-check skills as the "raises issues whenever something contradicts" surface. Open seams: how specs are authored (free-form prose? structured? both with the structured derived from prose?), how the spec-↔-code-↔-test triangle is kept aligned (which artifact wins on conflict, who writes which), how the agent decides when a product-perspective conversation has yielded enough to commit a spec change, and how this composes with AIQA/ULA (do specs drive ULA's "scenarios" or are they a parallel aspect?). Status: parked vision, no design doc yet — capture as the named SDD-light entry on the lr-dev roadmap. See `df-per-repo-backbone.md`, `lr-dev-direction.md`, `autonomous-agents-vision.md`.

### Shell-less Surfaces — Lore over a Remote MCP Server

- **A remote MCP server as a full Lore surface for clients with no shell and no local files** (for
  example Claude mobile chat). Status: **surface profile shipped and product-confirmed** (Lore MCP
  0007–0009; `docs/engines/mcp.md` / `docs/mcp-finalize-workflow.md` match the live server —
  chat-inline reflect/merge, no server reflection store; see `mcp-engine-inline-finalize.md`).
  Broader shell-less product scope beyond that finalize shape may still expand; raise further design
  only on request. Standing shape:
  - **Surface profile** `docs/engines/mcp.md` with the five bindings: invocation = MCP tool
    calls; subagent-spawn = none, so merge runs inline — lossless, because merge is
    optimization-class (`subagent-as-optimization-vs-subagent-as-semantics.md`); a semantics-class
    procedure such as `/lr:trilens-loop` must stop and report there. Memory-file = none (the server
    delivers the instructions); framework-root and runtime-bounding live on the server.
  - **Same procedures, not a fork.** The server serves the docs of the lore-framework version it
    runs, and a Python server can import `lr_core` (preflight, lore-map) in-process.
  - **Split:** the server does only deterministic work (git pull and push, file reads and writes,
    scripts); the chat model does the reasoning (boot, recall, reflect, merge, summary) — the same
    principle as `agent-being-consciousness-substrate-split.md`.
  - **Concurrency with laptop sessions stays git-based:** pull before boot and before publish,
    never force, report conflicts.

## Session Lifecycle & Durability

### Finalization / Autopush

- **Reflection coverage and evidence for zero learning (2026-10-18) — deferred for later consideration.**
  The user asked to retain this feedback with lore-architect; no framework change is approved or
  implemented. In the multi-agent Lore Platform session, early Claude, OpenAI/Codex, and Cursor
  research was followed by a host change to lore-platform-architect. Reflection classified the
  experts' discussions as general information and supplied merge workers with completed, empty
  current-session topic sets. The workers confirmed those supplied inputs; they did not independently
  assess whether reflection covered the earlier discussion. The user challenged the resulting
  claim that all agents had been finalized with no new learning for those experts.
  **Observed failure:** an unsupported zero-learning judgment passed through successful merge and
  summary stages. This does not prove every researched fact was absent from existing Lore: some
  OpenAI SDK/API distinctions were already recorded. A comparison was required before declaring
  no new learning. **Contributing rule ambiguity:** `docs/process-reflection.md` requires review
  through each active agent's role, but excludes information available in documentation and general
  knowledge. Product experts maintain sourced product knowledge, so that exclusion can discard
  material within their role. The participant-addition filter in `docs/finalize.md` is also distinct
  from reflection for already-active agents. Late-host bias is a plausible contributor, not a
  separately measured mechanism.
  **Candidate improvements, not a settled design:** (1) inventory relevant topics across the whole
  session before filtering by role, including early work and shared ownership; (2) clarify that a
  public source does not itself disqualify useful domain knowledge, and retain verification dates
  and sources for changing facts; (3) require a disposition for each relevant candidate: new
  reflection, already recorded with a Lore reference, excluded with a reason, or still unverified;
  distinguish not assessed from nothing new; (4) check coverage before handing the completed topic
  set to merge, and include the supporting dispositions in the handoff. Preserve the authoritative
  reflection-set contract in `docs/process-merge.md`; merge must not invent missing session history.
  **Regression case to consider:** early product research, late host change, and several active
  experts. Every relevant candidate must have a recorded outcome; an evidenced zero-learning result
  is valid and duplicate Lore is not required. Related: session running notes below, summary learning
  audits, and transcript-backed reflection. Evidence anchor: the host summary in sibling repository
  `lore-platform-dev`, `agents/lore-platform-architect/sessions/2026/10/2026-10-18-b3b3fbd7.md`, plus
  the subsequent user challenge and diagnosis in that session. The summary records the original
  judgments; it does not independently validate their completeness.

- **Finalize Phase 4 stages the whole `agents/` tree (found in use 2026-08-31; still open in v47).**
  The old "ships in v44" label was wrong: v47 `finalize.md` Phase 4 Step 1 is still
  `git -C <repo> add agents/` (checked 2026-10-14). **Second occurrence, 2026-10-14, now with
  parallel sessions:** three finalizations ran at once on `lore-framework-dev` — the host session
  for its guests and two subagent sessions that each finalized a new agent — so each `add agents/`
  would have put the other sessions' uncommitted agent folders into its own commit. Mitigated by
  hand: each session staged only its own `agents/<name>/` and checked `git show --stat HEAD`.
  `finalize.md` Phase 4 Step 1 is `git -C <repo> add agents/`, justified as scoping away
  "incidental untracked files elsewhere" — true only for a single-agent repo. In
  `lore-framework-dev`, which holds `lore-architect` and `lore-advocate`, it staged another agent's
  untracked `workdir/` draft into a `Finalize session <uuid>` commit; caught at `git diff --cached`
  and unstaged by hand. **No concurrent session is needed** — any repo with more than one agent is
  exposed on every finalize, which makes this likelier to fire than the concurrency hazard already
  recorded, and invisible afterwards. `resolve-conflicts.md` already uses the correct per-agent form
  (`add agents/<your-name>/`), so the two procedures have simply drifted. Fix: narrow Phase 4 to the
  active agents' own subtrees, which the phase already enumerates for its per-repo commit loop. A
  paired guard worth considering: have Phase 4 read back `git diff --cached` and refuse paths outside
  the active agents. See `concurrent-session-committed-my-uncommitted-work.md` § Confirmed in the
  other direction, `single-canonical-source-discipline.md`.
- **Session running notes (todos + learnings) for richer finalization** — User-raised 2026-10-17.
  Reflect and merge today run only at session end against whatever the model still holds in context;
  small friction, half-formed improvements, and todo items that surfaced mid-work are easy to lose.
  Proposal: instruct every active session to keep a lightweight **running scratch** (open todos,
  blockers, ideas, "worth remembering" bullets) and append when issues or improvement ideas appear;
  at `/lr:reflect` and `/lr:merge`, each active agent reads that scratch, **splits** what belongs to
  its role, and routes pieces into reflections and lore updates. Distinct from one-shot `/lr:note`
  micro-capture (§ Process, reflect-merge ergonomics; `workdir/what-to-improve.md` C2): this is a
  **session-scoped working buffer** with a defined handoff into the existing reflect→merge pipeline,
  not ad-hoc one-liners only. Open design: file location (`workdir/session-notes.md`? per-session
  under `.tmp/<session>/`? host-only vs per-agent copy), whether `agent-boot.md`,
  `process-reflection.md`, and `process-merge.md` own the convention, and how multi-agent sessions
  partition one scratch vs several. See `workdir/what-to-improve.md` C2b.
- **Intermediate background reflection for long sessions (2026-10-18) — deferred idea.**
  User proposal: when a session runs for a long time, accumulates many messages, or approaches its
  context limit, consider spawning a background subagent to do preparatory finalization work or at
  least draft intermediate reflection topics. Capture useful knowledge while the relevant context
  is still available, rather than depending only on end-of-session recall. This could complement
  session running notes and the reflection-coverage proposal above.
  **Questions for later design:** time/message/context thresholds and engine support; how the worker
  receives a bounded session segment or transcript before compaction; coverage of all active agents
  and host changes; checkpoints that prevent gaps and duplicate processing; isolated draft ownership
  during concurrent work; cost limits; and how final reflection reconciles provisional findings with
  later corrections, decisions, and existing Lore. A worker given only a late summary cannot recover
  context already lost. Distinguish preparation of draft topics from merge, publication, and closing
  the session; their scope and authorization need a separate decision. No background worker or
  automatic finalization behavior is enabled by this note.

- **Parallel merge subagents race on the pre-merge `--fresh` pull (found 2026-10-14, twice).** When
  two or more active agents share one repo, their merge subagents run `lr-core preflight --fresh`
  on it at once, and one gets `fatal: Cannot fast-forward to multiple branches.`; a retry reports
  `up-to-date`. Cause is inferred, not tested (both pulls write `FETCH_HEAD`). Benign — degraded
  mode, no lore lost — but predictable for every multi-agent repo. Candidate fixes, not decided:
  (a) the finalize/merge host pulls each touched repo once before it spawns the merge subagents and
  passes `--no-pull`; (b) the preflight pull leg retries once on this exact error. (a) removes the
  race; (b) only absorbs it. See `merge-in-booted-subagents.md` § Known race.


- **Codex lifecycle-fidelity hardening** — the first real Codex session exposed
  lossy-compaction state loss, interrupted finalize, inline merge, dependency
  races, inconsistent network escalation, and test blind spots. Prioritize
  transcript-backed state recovery, a Codex adapter, explicit sequencing,
  checkpointed/resumable finalize, deterministic Phase 4, and trace-level
  lifecycle tests. Automatically disable auto-compaction when an engine
  supports it; otherwise recommend disabling it for long Lore sessions, but do
  not treat that as the correctness mechanism. See
  `codex-first-real-session-lifecycle-findings.md` and the detailed local note
  `workdir/codex-first-session-audit.md`.
- **Audit log of pushed summaries** — since the user no longer sees summaries pre-commit, a local audit trail (e.g., a `sessions-index.md` at the host repo root, appended to on each finalize) could help spot issues faster than browsing git history. Trigger: user reports missing a problematic summary.
- **Per-session opt-in gate flag** — `/lr:finalize --review` that restores the old approval flow for sensitive sessions. Cheap to add. Trigger: user asks for it at least twice.
- **Narrative-safety linter** — lightweight check on composed summary text before write (secrets regex, etc.). Adds machinery; currently relying on agent judgment per v9 design. Defer unless a real privacy incident occurs.
- **Team lore contribution governance** — design a publish lifecycle distinct from local reflect/merge: proposed branch/worktree change → structural checks → maintainer semantic review → merge. Preserve direct finalization for solo/fully trusted teams; make PR review the small-team default and use protected branches/CODEOWNERS/audit trail for sensitive teams. Review accuracy, scope, safety (secrets/prompt injection), and durable-lore fit. Reuse Git roles/protections before inventing Lore ACLs. See `team-lore-contribution-governance.md`.

### Session Summaries

- **Compaction-aware narrative quality** — on long sessions, auto-compaction may drop or compress earlier turns; summaries skew toward late-session work and can hallucinate earlier events. Current mitigation: prompt instructs the model to note "early-session hazy" rather than confabulate (weak). Possible directions: landmark scratch file written during the session for summarize to cross-reference; bounded read of the session JSONL isolated to this site; accept bias and rely on in-session summarization cadence. Trigger: systematic bias observed when reviewing the summary corpus.
- **Cross-repo guest participation gap (partial)** — v8 added short guest summaries for guests that had lore updates. Guests attached but with no lore updates still leave no trace in their own repo. Minor gap; revisit if cross-repo specialist agents become common. Fully solving requires pointer-file-on-attach or similar convention.
- **Reliable start-time capture** — summary frontmatter `start` is best-effort from session memory, rounded to nearest 5 minutes. Options: `agent-boot.md` writes `.session-started` marker for summarize to read+delete; minimal one-field read from session JSONL's first-line `timestamp` (shape-stable); formalize "approximate, best-effort" in the schema and move on. See `session-summaries-feature.md`.

### Process

- **Reflect-merge ergonomics** — writing reflections then merging them has overhead for single-agent sessions with trivial deltas. Inline shortcut for "just write to lore directly" is sometimes more pragmatic. Document when to shortcut vs when to go through the full flow.

### Takeover (`/lr:takeover`, BETA, v24)

- ~~**Cursor conversion unsupported**~~ — **done (v26, 2026-07-14):** JSONL transcript + `store.db` batch-window pairing in `scripts/session-takeover`. See `cursor-takeover-batch-pairing.md`, `engine-session-log-formats.md`, `release-notes/26.md`.
- ~~**No lifecycle-harness scenario for takeover**~~ — **done (2026-07-14):** `tests/lifecycle/test_takeover.py` (Cursor direct path, haiku).
- **Takeover lifecycle gaps** — bare `/lr:takeover` list-and-ask flow; boot-from-digest step 3; interrupted-session fixture on haiku. Unit coverage exists for interrupted + same-name parallel batches.
- **IDE-only Cursor transcript parity** — CLI-heavy validation (364/364 JSONL match); IDE-only workflows not separately verified. See `takeover-feature.md` Known Gaps.
- **Cursor CLI sessions under `~/.grok` are not found (found 2026-12-22, not fixed in v49)** — the Cursor CLI on this Mac reports as `grok` and writes transcripts to `~/.grok/agent-host/projects/`; `session-takeover` searches only `~/.cursor`, so takeover, the UUID log lookup and usage statistics miss these sessions. See `engine-session-log-formats.md`.
- **Discovery lists evaluator sessions run in project dirs** — the temp-dir filter (`--all` to include) hides lifecycle/quality fixtures, but evaluator sessions executed *in project dirs* still appear in the Claude list. Cosmetic; fix opportunistically.

### Call-It-a-Day — Suspend & Resume Unfinished Sessions (parked 2026-06-05)

- **"Call it a day" feature: preliminary finalization that lets you shut everything down without losing in-flight work.** User-raised 2026-06-05. The pain: at end-of-day there's often work not at a finalize-able boundary — a design exploration mid-iteration, an experiment partially run, an open backlog item being scoped. Today the choice is binary: either run `/lr:finalize` (which assumes the work is *done* — it commits, pushes, and writes a canonical session summary) or close Claude Code with everything in volatile context, losing the session shape on next boot. Proposal shape: a new lifecycle phase — **suspend** — that snapshots enough state to resume the *thread of thought* later without forcing closure. Roughly: (1) **mark the session as suspended-not-finalized** with a lightweight artifact (a `sessions/YYYY/MM/<uuid>.suspended.md` sibling of canonical session summaries — different schema, explicitly mid-flight); (2) **capture what's open** — current task list, draft files in `workdir/` that aren't committed, open design exploration topic, recent context highlights, "next time, do this" handoff; (3) **leave the working tree as-is** (no auto-commit of half-done work; the suspend doc records *pointers* to dirty files, not the files themselves) OR optionally commit-on-a-suspend-branch as an opt-in for users who want the snapshot durable; (4) **at next boot, surface unfinished sessions** as a one-screen dashboard — list of suspended sessions across active agents with one-line summaries + age + agent + "resume?" affordance; (5) **resume reads the suspend doc into context** — re-seeds the agent with the captured state so the conversation picks up where it left off, then deletes the suspend doc (or marks it consumed). Composes with: existing finalization (suspend → eventually `/lr:finalize` when the work *is* done; or suspend → discard if abandoned), auto-pull/push (suspend doc is per-agent-repo so it travels with the team — though may want a private/gitignored mode for solo work), Agent Teams (each teammate suspends independently; lead surfaces all teammates' open sessions on next team session). Open seams: (1) **suspend granularity** — one session at a time vs multiple parallel threads per agent (a long-running design exploration can span many sessions; suspend should support naming/tagging, not just one slot); (2) **resume into same agent vs cross-agent** — usually same-agent, but a suspended exploration may have been touched by attached guests whose state should also restore; (3) **storage location and gitignore policy** — `sessions/` is currently committed, but in-flight thoughts may want a separate `sessions-suspended/` opt-in policy; (4) **age-out / pruning** — stale suspend docs accumulate; rule for how long they stick around (manual prune? auto-archive after N days?); (5) **what survives, what doesn't** — Claude's actual context window is opaque; the suspend doc is best-effort reconstruction, must be authored knowing it's a *seed* not a *replay*; (6) **CLI surface** — `/lr:call-it-a-day` (or `/lr:suspend`) + `/lr:resume <session>` + `/lr:list-suspended`; (7) **interaction with `/lr:reflect`** — should suspend pre-run reflect to capture lore-worthy bits even though the session isn't done? Probably no — reflect-on-incomplete-work is a different shape than reflect-on-finished-work. Status: parked vision, no design doc yet — capture so it surfaces when end-of-day workflow friction becomes acute. The surrounding direction is the same family as Autonomous Agents (always-on background agents) — both are "what happens between sessions" features, but suspend/resume is for *interactive* sessions deliberately ending, where autonomy is for sessions that never end. See `finalization-process.md`, `session-summaries-feature.md`, `autonomous-agents-vision.md`, `framework-improvements-backlog.md` § Autonomous Agents.

### Preserve Claude Code Session JSONLs Alongside Session Metadata (parked 2026-06-05)

- **Archive raw Claude Code session JSONL files together with our session summaries; make them searchable and attachable.** User-raised 2026-06-05. Today's `sessions/YYYY/MM/<uuid>.md` is a *composed* summary — what the agent thought was worth preserving. The raw `~/.claude/projects/<encoded-cwd>/*.jsonl` files (full transcript: every user message, every tool call, every result, every reasoning trace) are far richer and live outside the agent repo, where they: (a) get cleaned up or rotated by Claude Code without our control, (b) aren't bound to our session UUID — only to Claude's own session id, (c) can't be searched alongside lore content. Proposal shape: at finalize (and at the new "call it a day" suspend, when that lands), **copy the raw JSONL(s) for the active Claude Code session into the agent repo** under a structured location, link them to the session UUID, and expose search/restore. Roughly: (1) **storage location** — `sessions/YYYY/MM/<uuid>.jsonl` sibling of the summary, or `sessions/YYYY/MM/<uuid>/transcript.jsonl` if there'll be more attachments later (logs, generated artifacts, reflection notes); (2) **resolution** — finalize already knows the session UUID it's writing; needs to also resolve "which JSONL files belong to *this* Claude Code session" — likely via the `--parent-session-id` known at boot for teammates, or via the canonical session-id file Claude Code writes (re-confirm by reading `jsonl-session-files-investigation.md`, which we already have); (3) **multi-agent capture** — `/lr:spawn-teammate` sessions: each teammate has its own JSONL; finalize on the lead-side captures the lead's, finalize on the teammate-side captures the teammate's, summary cross-links so a researcher can reconstruct the team conversation; (4) **search surface** — a `/lr:sessions-search <query>` skill that grep/JSONL-parses across archived transcripts, optionally scoped to a date range, an agent, or a session uuid; results return matching messages with their session UUID + summary pointer + line/turn anchor; (5) **archive policy** — JSONLs are large; consider compression (`.jsonl.gz`) for older sessions, possibly an age-out / cold-storage tier; (6) **attach to session feature** — a `/lr:session-attach <session-uuid>` that loads a past session's transcript into context for analysis ("what was I thinking when I designed X?"), composes with the call-it-a-day resume (suspend doc may itself be a thin pointer at the JSONL + a few prose highlights, not a hand-composed seed); (7) **privacy / size considerations** — transcripts may contain secrets, paths, internal links; consider a redaction pass option, repo-size impact (lots of large committed binary-ish files), and gitignore-vs-commit policy (probably commit by default for team-shared knowledge, with an opt-out); (8) **schema evolution** — Claude Code's JSONL schema can change between versions; archived transcripts must record the Claude Code version that produced them so search/parse code can handle multiple schemas. Composes with: `/lr:summarize` (the summary becomes the *index* for the transcript, pointing into specific turns), suspend/resume (the JSONL is the high-fidelity snapshot the suspend doc references), Agent Teams (per-teammate transcripts cross-linked by parent-session-id), code-review/research workflows (search past sessions for "have I solved this before?"). Already-relevant lore: **`jsonl-session-files-investigation.md`** documents what we currently know about the JSONL location/format — start there. Open seams the proposal doesn't yet decide: which finalize phase owns the copy (Phase 4 commit alongside the summary, or a new phase 3.5?), whether to also capture related artifacts (workflow scripts run, agent transcripts from spawned subagents), and whether transcript archival is mandatory for finalize or a per-session opt-in. Status: parked, captured as a deferred lifecycle/observability feature; pairs strongly with the call-it-a-day and boot-context-caching entries above (all three are "session as a first-class durable artifact" ideas). See `jsonl-session-files-investigation.md`, `session-summaries-feature.md`, `finalization-process.md`, `framework-improvements-backlog.md` § Call-It-a-Day, § Autonomous Agents.

### Boot Step-0 Engine Detection Ordering (found 2026-07-25)

- **`agent-boot.md` Step 0's engine-selection rules can select the wrong engine on a machine with more than one engine installed.** Found by the v30 merge subagent while booting on this workstation. Rule 5 ("a `~/.codex/` directory exists → **codex**") is a bare directory-existence heuristic, and it is ordered *before* rule 6 ("`<framework-root>` is under a Claude plugin dir or was loaded via `--plugin-dir` → **claude**"). On a machine with `~/.codex/` **and** `~/.cursor/` present — increasingly the normal case for anyone doing multi-engine work, and certainly the case for the architect's own workstation — a literal reader of the rules selects `codex` for a session that is plainly Claude Code (`claude --plugin-dir ./lore-framework`). The consequence is not cosmetic: the wrong profile binds `subagent-spawn` (Codex `spawn_agent` vs the Claude `Agent` tool), `memory-file` (`AGENTS.md` vs `CLAUDE.md`), and `runtime-bounding`, so a procedure can be executed against a mechanism the engine does not have. Both booting agents this session picked `claude` on parent-process evidence rather than on the written rules, which means **the rules are currently being saved by model judgement** — exactly the "framework is prose" risk the multi-engine direction is supposed to be retiring. Fix shape: move the `ps -o args= -p $PPID` parent-args check (looking for `claude` / `--plugin-dir`, `codex`, `cursor-agent`) **above** the bare directory-existence heuristics, and demote `~/.codex/`-exists to a last-resort tiebreak with an explicit note that it is unreliable when several engines are installed. Cheap, bounded, and lifecycle-testable via the existing boot scenarios. Not fixed in v30 — discovered during that ship's merge phase, after the framework repo was already tagged and pushed. See `agent-boot.md` Step 0, `docs-engines-convention.md`, `multi-engine-portability-direction.md`, `claude-engine-capabilities.md`.
  - **Status note (2026-07-29):** the bare `~/.codex`-exists rung was removed when engine selection moved into `lr-core` `detect_engine` (v31+). The *multi-engine directory-existence* failure mode above is retired for scripted boot. What remains is a different Cursor surface — see the next bullet.

- **Cursor IDE / extension-host sessions still land on assumed Claude (found 2026-07-29).** Live hit booting `health-advisor` in Cursor IDE chat (not `cursor-agent` CLI). `lr-core preflight` reported `confidence: "assumed"`, `signal: "default"`, detail `no engine signal in 3 readable ancestor(s)`. Reproduced ancestry from the tool shell: Python → Cursor sandbox zsh → `Cursor Helper (Plugin): extension-host …` → `/Applications/Cursor.app/.../MacOS/Cursor`. None of those match `ENGINE_PROGRAMS` (`claude` / `codex` / `cursor-agent` only). Bare `Cursor` / `Cursor Helper` are **deliberately excluded** so a Claude/Codex session started from Cursor's integrated terminal is not mislabeled — that exclusion is correct for the CLI-in-IDE-terminal case and wrong for native IDE agent chat. Containment also missed: boot used the workspace checkout `<workspace>/lore-framework` as `<framework-root>`, which is outside `~/.cursor/`; the plugin-cache tree under `~/.cursor/plugins/cache/...` *would* have fired `containment → cursor`. Host re-ran with `--engine cursor` per boot's assumed-confidence remedy. Consequence: same wrong-profile binding risk as the 2026-07-25 item (subagent spawn, memory file, runtime bounding) until the model notices and overrides. Fix options (pick deliberately, don't stack all): (1) a trusted IDE-only ancestry signal that does **not** fire for Claude/Codex-in-Cursor-terminal (e.g. `Cursor Helper (Plugin): extension-host` / agent-host argv shape — needs a negative test that Claude-from-Cursor-terminal still resolves to claude); (2) registered Cursor shortcuts / boot wrappers always pass `--engine cursor` when the host surface is known; (3) document in `docs/engines/cursor.md` that IDE chat without `cursor-agent` is an assumed-Claude + `--engine cursor` path until (1)/(2) land; (4) prefer self-located plugin-cache `<framework-root>` on Cursor so containment helps when ancestry fails. Lifecycle-testable once an IDE-shaped argv fixture exists; today the harness mostly exercises CLI. See `detect_engine` / `ENGINE_PROGRAMS` in `scripts/lr-core`, `docs/engines/cursor.md` § Detecting / Load surfaces, `engine-profile-must-be-observed-not-believed.md`, `cursor-engine-capabilities.md`.

### Agent Boot-Context Caching (parked 2026-06-05)

- **Pre-cache agent initialization context to make boot near-instant.** User-raised 2026-06-05. Today every boot reloads from scratch: `agent-boot.md` + `role.md` + `lore-context.md` + (now) auto-pull + version-check, all paid as input tokens on every session start. With multi-agent teams (`/lr:spawn-teammate`) and frequent re-boots during design iteration, this is one of the largest steady-state costs. Proposal shape: precompute a per-agent **boot-context cache** — the assembled prompt + loaded context — keyed by the inputs that would invalidate it (framework `VERSION`, agent's `role.md` content hash, `lore-context.md` content hash, possibly `agent-boot.md` + `teammate-conventions.md` content hashes for the universal pieces). Rebuild the cache on every framework update (`/lr:update` succeeds, plugin install) and on every agent edit (reflect/merge that touches `lore-context.md` or `role.md`). At boot, if cache key matches → use the cached context directly, skip the per-file Read calls. Open design seams: (1) **storage location** — per-agent (`agents/<name>/.boot-cache/`?), per-workspace, or in a framework-level cache dir; gitignored vs committed (committing keeps the team aligned; gitignoring keeps repos clean — likely gitignored, regenerated on first boot post-update); (2) **cache-key composition** — what counts as an input (just the read-aloud files? or also the universal docs they pull in like `teammate-conventions.md` on teammate boots?); (3) **invalidation triggers** — auto on framework version change, auto on lore merge, manual `/lr:cache-rebuild` for forced refresh; (4) **format** — raw text concatenation vs prebuilt prompt-cache-friendly structure (prefix-cacheable to leverage Anthropic's prompt caching, which would compound the savings — the *system* layer caches across requests, the boot-context cache keeps the *content* assembly cheap); (5) **interaction with `/lr:attach`** — guests' boot-contexts cacheable independently; (6) **detection of cache staleness vs runtime drift** — if `lore-context.md` was hand-edited without going through reflect/merge, the cache must invalidate cleanly; content-hash keying handles this. Likely a v17+ candidate; pairs naturally with prompt-caching support if/when the framework wires it in. Status: parked vision, no design doc yet; capture so it surfaces when boot performance becomes the felt bottleneck. See `freshness-contracts-at-session-boundaries.md` (the boundary the cache must respect), `agent-boot.md` (the procedure being cached), `auto-pull-mechanism.md` (one of the inputs the cache key must reflect).

### Boot-Time Auto-Commit + Auto-Push of Upgrades (parked 2026-06-05)

- **Auto-commit + auto-push the boot-time version upgrade.** User-raised 2026-06-05; designed to draft, then parked as too complicated to ship right now. The motivating failure: a lore agent repo can be locally upgraded (migrations applied, version stamped, committed) but never pushed — leaving the team unaware. Real instance: `activities-lore-agents` carrying unpushed `stamp version 13` + `stamp version 15`. Today's `version-check.md` Step 4 explicitly forbids commits ("user reviews and commits themselves"), which makes this orphan-commit state structurally available at every unattended boot. Proposal shape: after Step 3 (Stamp), add Step 4 (commit, scope = write-set ∪ `lore-repo.md`, never `git add -A`) and Step 5 (`git push --ff-only`, with content-equality reconciliation on push-rejection — fetch, compare remote write-set bytes against ours, on match `reset --soft HEAD~1` + `checkout origin/<branch> -- <write-set>`, on divergence keep local commit + warn). Same scoping applies to the reconciliation checkout (never full `git pull`). Boot must never fail — every commit/push/fetch failure path lands in degraded-mode boot with a warning. Asymmetry with `/lr:update` is preserved (boot is unattended → carries gate + auto-push; `/lr:update` is interactive → user commits/pushes themselves). Open seams: branch detection (`@{u}` resolution + no-upstream fallback), write-set grammar for migration-time deletions/renames so `git add -- <path>` picks them up, identity/network failure paths, ship as a procedural-doc release (cache-clear footer + manifest bump + `versioning-release-types.md` backfill + multi-round multi-lens review). Composes cleanly with the v13 auto-pull (which already defuses the common race). Full draft preserved in `workdir/draft-auto-push-after-upgrade.md` — resume from there. See `freshness-contracts-at-session-boundaries.md` (the principle, mirror of auto-pull on the *push* side), `dirty-tree-gates-write-vs-read-distinction.md` (the write-set discipline this extends), `auto-pull-mechanism.md` (model for graduated network-failure handling). Related but distinct scope: the 2026-08-09 workspace-lifecycle redesign's `push` command (§ Workspace & Environment above) publishes the *workspace meta-repo*; this item is about per-*child-repo* upgrade-stamp commits — touched, not resolved, by that design (also referenced as B7 in `workdir/what-to-improve.md`).

## Knowledge Quality & Curation

### Lore Housekeeping / Consolidation Job — the "sleep" pass (2026-06-13)

- **A periodic, agent-run deep-restructuring pass over an agent's own knowledge — distinct from per-session reflect/merge.** User-raised 2026-06-13. Per-session merge is *incremental and local* (integrate this session's reflections, preserve-don't-lose) and deliberately does not restructure — like waking working memory. Over many sessions the base drifts: `lore-context.md` bloats toward an index, topics over-granulate, the summary-topic mid-tier weakens, stale topics linger, cross-references rot. This job is the **consolidation force** — the analogue of what the brain does during sleep: stop encoding and reorganize long-term memory structurally. It is the *active mechanism* for the "no garbage-collector" gap (§ Architecture-Review Follow-Ups, subitem 3) and the periodic deep counterpart to the per-session `lore-context.md` shape discipline added to `process-merge.md` Step 4 this session.

  **Operations (one agent's lore at a time):** reshape `lore-context.md` to its intended shape (working-knowledge + summary-topic refs, no index, no history); consolidate over-granular / sibling topics and split oversized ones; summary-topic maintenance (create missing mid-tier summaries, prune redundant ones); staleness pass (delete superseded topics — delete-don't-mark); fix dangling cross-references (e.g. the known `contributions-feature.md` dead link); rename / rebalance for clarity.

  **Design seams (for the eventual design doc):**
  - **Distinct from `/lr:check`** — check *reports* content inconsistency; this *improves* structural quality (different axis). Check's warnings can seed a groom.
  - **Distinct from merge** — merge stays fast and incremental; don't fold this in. Merge may *suggest* "due for a groom"; it shouldn't run one inline. Separate skill.
  - **Execution** — booted-as-target subagent (the merge / consult boot-as-lens pattern), scoped per agent.
  - **Trigger / cadence** — manual skill first (`/lr:groom` / `/lr:consolidate` / `/lr:housekeeping` — name TBD); later signal- or schedule-driven (topic count, `lore-context.md` near budget, time-since-last-groom, accumulated `/lr:check` warnings). Natural fit for a per-agent background "night job" — ties to the autonomous-agents direction; the settled Lore Beings design (§ Autonomous Agents / Lore Beings, `lore-beings-design.md`) names this as the *night sleep* existential task.
  - **Safety / blast radius** — high: it restructures and *deletes* team-shared knowledge. Wants a **preview / dry-run** that reports the proposed restructuring before applying (compose with the dry-run-summary discipline), a **grooming report** (what changed + why, before/after size), user review by default until trusted, and the merge "be conservative with deletions" guard applied more strongly. A big reorg is more push-conflict-prone than an incremental merge — consider a "groom when quiet" convention.

  Status: parked vision, captured the day the per-session shape discipline landed — they're the incremental / consolidation pair. Promote to its own lore topic + `workdir/` draft when active. See § Architecture-Review Follow-Ups (subitem 3), `process-merge.md` Step 4, `autonomous-agents-vision.md`, `consistency-checks.md`, `naming-foundational-principles.md`.

### Transcript-Backed Reflection — accepted gaps (v39, 2026-08-11)

Both were raised by the v39 TriLens review, **accepted and deliberately left unfixed** at ship time;
the shipped prose states the limit rather than implying a guarantee. Neither blocks the feature.

- **No secret-pattern scan before candidate text becomes committed Lore.** `finalize --transcript`
  turns parser-retained dialogue into reflection topics that then merge into `lore/` and get pushed
  to a team-shared repo. The only thing standing between a pasted API key, password, or client name
  in the transcript and a committed, shared Lore file is the worker model's judgement — there is no
  deterministic pattern scan anywhere on the path. Candidate shape: a cheap regex/entropy screen over
  candidate reflection text at the worker→reflection boundary (the same class of check
  `docs/summarize.md` already asks the model to perform by judgement), failing closed on a hit. This
  is the knowledge-quality analogue of `a-gate-cannot-be-a-model-self-report.md`: a
  privacy gate implemented as model self-restraint is not a gate. See
  `transcript-backed-finalization-mvp.md`, `versioning-release-types.md` (v39).

- **No engine exposes a parameter that mechanically sandboxes a subagent worker to read-only.** The
  transcript workers are specified as read-only evidence readers, but on every supported engine that
  is a *briefing*, not an enforced capability: Claude's `Explore` is read-only by tool selection but
  excerpt-based and not a general worker, Codex's `spawn_agent` takes no write-scope argument, and
  Cursor's `Task` has no equivalent either. So "read-only worker" is a prompt-level promise across
  the board, and `fork-scope-creep-under-standing-goal.md` is the recorded evidence that a capable
  worker will act on the largest goal it can see. Until an engine ships a real parameter, the
  mitigation is the existing one — verify the worker's actual filesystem footprint (`git status`)
  after it returns, rather than trusting its summary. Track upstream engine capability; re-check at
  each engine-profile revision. See `unenforceable-caps-are-prompt-theater.md`,
  `subagent-as-optimization-vs-subagent-as-semantics.md`.

### Merge Quality (parked, 2026-07-02)

- **Post-merge diff verification** — an outside architecture review (2026-07-02) flagged merge as the framework's highest-risk operation with no automated safety net: a bad `lore-context.md` compaction, or a reflection that silently overwrites/contradicts an existing topic, is currently only caught if a human happens to read the `git diff`. Nothing checks it automatically. Proposed shape: after a merge subagent finishes (still pre-commit, since merge already leaves changes uncommitted), spawn a second subagent — booted with the same agent context — whose only job is to adversarially review that agent's `git diff` in the working tree and answer: was anything lost, contradicted, or made unreachable from `lore-context.md`'s summary references? Deliberately **per-merge and cheap**, distinct from the "sleep pass" housekeeping job above, which is periodic and deep — the two are complementary in the same way merge (incremental) and the sleep pass (consolidation) already are. Not designed yet — this is a backlog capture, not a spec. Natural first cut: ship as an opt-in `/lr:finalize --verify-merge` flag before making it the default, consistent with how other safety gates in this framework started opt-in. See `process-merge.md` Step 4 (the compaction step most likely to lose information), § Lore Housekeeping / the "sleep" pass above.

### Architecture-Review Follow-Ups (2026-06-13)

- **Framework simplification / subtraction pass** — cross-cutting theme from the 2026-06-13 architecture-review session: the framework optimizes for accretion and preservation with no countervailing *subtraction* force. Three subitems, surfaced together; consider as a unit when a simplification session is warranted.
  - **Machinery-about-the-framework has outgrown the core.** `migrations/` holds 3 real files (`2`/`5`/`6`) across 16 versions, yet always-loaded machinery carries `/lr:update` + `version-check` + boot auto-upgrade + the v15 `dirty ∩ write-set` gate + glob-token grammar + `(none)` sentinels + `/lr:check #20` (which exists to enforce that grammar). The cache-staleness apparatus (manifest-versioning + cache-clear footers + `/lr:doctor` holding 1 ailment) is the same shape — lots of machinery routing around a few real events. Question whether a much simpler migration model would do, and treat machinery-about-machinery as a cost center to minimize rather than polish. See `system-design-principles.md`, `versioning-release-types.md`.
  - **Cross-agent mechanism count — is `consult` a primitive or a usage pattern?** recall / attach / spawn-teammate are three genuinely distinct axes (search loaded / sustained-load unloaded / parallel execution); `consult` ≈ "attach + ask + discard." The `framework-scope-vs-agent-scope.md` overreach diagnostic ("command proliferation") applies reflexively. Question whether `consult` earns its own skill + doc or collapses into a documented `attach` usage. See `consult-pattern.md`, `attach-pattern.md`.
  - **"Name every principle" has no garbage-collector.** `naming-foundational-principles.md` grows named disciplines monotonically → `role.md` bullets → `/lr:check` checks, with no counter-force; `delete-don't-mark` handles *wrongness*, not *redundancy / over-granularity*. Add a periodic *consolidation* discipline that folds sibling / over-granular clusters (e.g. the `verify-before-*` trio, the `feedback-*` family). Upstream of the lore-context shape-drift discussed separately (review item #1). See `naming-foundational-principles.md`.

### Search / Scaling

- **Vector DB search** — Chroma-backed semantic search over lore topics with incremental git-based index updates. Parked until subagent-scan pattern becomes impractical (rough trigger: >100 topics per agent). See `vector-db-search-parked.md`.
- **Workdir as reference library** — parked exploration of using `workdir/` as a structured knowledge base alongside lore. Lore = experiential, workdir = curated reference. Most valuable for domain-heavy specialists. No framework machinery planned — patterns emerge per agent. See `workdir-as-reference-library.md`.
- **Surface topic staleness at recall time** — an outside architecture review (2026-07-02) noted a gap between design intent and actual behavior: `system-design-principles.md` treats "git tracks metadata" as covering creation/update history, but no procedure actually *reads* that metadata back at the point where it matters — when an agent recalls a topic and treats its contents as current. A 14-month-old operational recommendation currently reads identically to one written yesterday. Proposed shape: in `lore-search.md`, when a search surfaces a topic, run `git log -1 --format=%cs -- <topic-path>` and include the date alongside the result, with a soft flag (not a hard warning) on topics older than some threshold (needs a number — start with a round default like 6 months and adjust from real use). Cheap: one git call per surfaced hit, not a background job. Not designed yet. See `lore-search-pattern.md`, `system-design-principles.md`.

### Soft Skills vs Hard Skills (concept — elaborate later)

- **Make "soft skills" an explicit framework entity.** User-raised 2026-06-03. The distinction: **hard skills** are shipped in separate repos and installed deliberately — "hard" because they're hard to change and control. **Soft skills** travel *with the lore agent itself* — behavioral/working-style guidance the agent carries and continuously updates when the user is unhappy or tells it explicitly. They are easy to change because they live next to the agent, not in a distributed package. First concrete instance (the seed for this concept): "follow the user's thinking direction, don't over-think ahead or overtake the direction; suggest small improvements only." Open design questions for later: where soft skills physically live (lore topic? dedicated `soft-skills/` dir? part of `role.md`/`lore-context.md`?), how they're updated (passively via reflection vs. actively on explicit feedback), how they relate to the existing `knowledge-vs-skills-distinction.md` (soft skills look like a *third* category, or a sub-kind of the "skills" axis), and how they're surfaced at boot. Do **not** design now — flagged for a dedicated session. See `knowledge-vs-skills-distinction.md`, `in-flight-skill-teaching-pattern.md`.
  - **Partly resolved in practice (2026-07-05; reshaped in v35).** The concrete need this concept
    was meant to serve is met without a new formal entity: the behavioral guidance ships through the
    regular invokable **`/lr:style`** selector and its internal plain/dialogue/follow components; see
    `style-skills.md`. A boot-loaded soft-skill mechanism (surfacing skills at boot, always-on) was
    **prototyped and deliberately rejected** — the user wanted an explicit selector, not always-on
    machinery (see `skill-request-defaults-to-regular-skill.md`). So the still-open part of this item
    is narrower than originally framed: a *formal entity* is likely unnecessary, but the
    passive-update path (updating a style component's definition via reflection when the user gives
    feedback) remains undesigned.

## Multi-Agent Collaboration

### Cross-Agent Collaboration

- **Consult-feedback back-channel** — formal mechanism for the host to route newly-learned content back to the consultant's reflection queue after `/lr:consult`. Left out in v4 to keep consult lightweight. Revisit if users accumulate stale consultant lore relative to how it's actually used.
- **Host-wins vs interactive conflict resolution for lore overlaps** — current rule is host-wins on lore conflicts during attach. Might want finer control. Not an active issue.
- **Multi-agent boot request has no procedure (found 2026-11-24).** A user request such as "boot the lore architect and AI-EL architect agents" has no defined procedure: `/lr:boot` takes one agent, and `/lr:attach` adds guests later. The executor improvised. It ran `preflight` and `lore-map` for each agent, read both roles and contexts, and took the first agent as host. At finalize, the host moved to aiel-architect because the session work was AIEL, and lore-architect stayed as a guest with no framework work. Also, two full boot reports are too long. **Candidate:** let `/lr:boot` accept several names, defined as boot of the first name plus `/lr:attach` of each other name. This makes the host explicit and gives finalize a clear starting participant set. Print one compact report line per agent. Status: unranked, small; do when boot or attach changes next.

### `/lr:spawn-teammate` Beta Graduation

- **Lore-write serialization** — concurrent teammates write last-write-wins. Is file-lock/queued-merge needed or is "defer lore-changing work to finalization" sufficient? (A blocker, not polish, for long autonomous team work — see *Team mode* below.)
- **Automated teammate finalization** — lead triggering finalization on all teammates before disbanding via SendMessage channel. Explore. (Also a blocker for autonomous teams — *Team mode* below.)
- **Hook integration** — test whether `Stop`/`Notification` hooks fire in teammate sessions; could automate teammate finalization.
- **Subagent-definition mode** — track if Agent Teams adds `skills`/`mcpServers` support; would enable more explicit spawning.
- **`/lr:check` validators** — add checks for Agent Teams enabled, teammate boot paths valid. Deferred until usage shows what to check.
- **Finalize/summarize consistency with teammate model** — those docs were designed for host+attached-guest; verify they compose correctly with Agent Teams' separate teammate sessions.
- **User-primary-interlocutor framing** — graduation invariant or tunable? Currently locked as a design invariant in BETA after the post-v10 boot-prompt reframe. 2026-10-12 evidence: an autonomous agent team needs the inverse — see *Team mode* below.

See `spawn-teammate-feature.md` for full beta graduation question list.

### Agent Teams / Spawn-Teammate (additions)

- **Real-world trial run for `/lr:spawn-teammate`** — `~/.claude/settings.json` now sets `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` (configured this session). Next session after Claude Code restart, `/lr:spawn-teammate` is usable. Worth a real trial on framework work — the feature is BETA with open design questions (last-write-wins lore serialization, finalization across teammates). First usage will inform graduation. See `spawn-teammate-feature.md` for the open beta questions.
- **Team mode for autonomous agent teams (found 2026-10-12; not urgent).** A user evaluating Lore as the runtime for an autonomous team of role agents — a PM agent coordinating QA, architect and engineer agents, the human escalated to only on serious issues — found three gaps:
  1. `docs/teammate-conventions.md` is the inverse of what such a team needs. It makes the user in the pane the only interlocutor and allows `SendMessage` to the lead or another teammate only on explicit user request (§ The user in your own pane is your interlocutor; § SendMessage to the lead is for explicit user-requested coordination only). An autonomous team needs agents that coordinate directly and take questions to a lead agent, not to the human.
  2. Lore-write serialization (last-write-wins) and finalization across teammates, both open BETA questions above, become blockers for long autonomous team work.
  3. The Being Keeper starts sessions only on schedules (existential-task schedules and `lrb schedule` one-shots). Nothing starts a session on an event such as "start the architect when a story is accepted"; `lr-wait` gives a running session a file inbox, not a trigger.

  **Do, if Lore is to host such teams through Agent Teams:** a second teammate mode ("team mode") selected at spawn time, beside today's user-primary mode, plus answers to the two BETA questions; an event-triggered spawn is the matching Keeper gap. The user chose plain subagents (hub and spoke, peers cannot message) as the default instead, so this is not urgent. Engine reality as of the 2026-10-12 docs snapshot: only Claude Code documents peer messaging among subagents (`claude-subagent-capabilities.md` § Compared with the other engines). Sits under the autonomy ladder's *Teams & hierarchy* rung (§ Autonomous Agents / Lore Beings). See `spawn-teammate-feature.md` § Autonomous-team fit.
- **Re-verify the named-`Agent` → teammate binding on Claude Code 2.1.296 (found 2026-10-12).** `docs/engines/claude.md`'s subagent-spawn binding says a `name`d `Agent` call becomes an Agent-Teams teammate that does not auto-return its report. The 2.1.296 tool schema describes `name` only as "addressable via SendMessage while running" and marks `team_name` deprecated and ignored ("the session has a single implicit team"). Grade: docs and schema reading only — not enough to rewrite a binding. **Do:** run one named and one unnamed `Agent` call, observe which returns its report, then correct or reaffirm every site that states the trap: the binding in `docs/engines/claude.md`; `docs/spawn-teammate.md` § Spawn the teammates via the Agent tool (its `TeamCreate` / `team_name` path); `claude-engine-capabilities.md`; `docs-engines-convention.md` § v30 profile corrections; `parallel-reviewer-fanout-pattern.md` § Result delivery differs by spawn kind; `trilens-loop-feature.md`. See `claude-subagent-capabilities.md` § The named-teammate binding may be stale.

### TriLens Fix Boundary (`/lr:trilens-loop`, designed 2026-08-11, not yet implemented)

- **Close the boundary that ships the last round's fixes unreviewed.** Two releases in a row (v37,
  v38) had every round after the first find a defect created by the previous round's fix, and both
  ended at the three-round ceiling — so both shipped unreviewed repairs. This is arithmetic, not bad
  luck: N rounds of review produce N rounds of fixes and review only N−1 of them, so any loop that
  ends on findings rather than on a clean round ships unreviewed material by construction. Evidence
  and mechanisms in `fix-defects-are-context-errors.md`; the sample also shows **7 of 8 fix-defects
  were context errors** (scope, placement, prerequisites, completeness) rather than logic errors, so
  a fix pass must be reviewed for context, not correctness.

  Design in `workdir/draft-trilens-fix-boundary.md` — five decisions: **D1** the final round is
  fix-free (findings recorded `DEFERRED`, so the shipped tree equals what the last reviewers read);
  **D2** a fix-audit pass that does not consume a round (one cold reviewer given only the ledger plus
  the repairs diff, briefed on context questions and on auditing every proposition the fix added);
  **D3** the host states blast radius before applying each finding — implementations, *statements* of
  the same rule, container requirements; **D4** re-read the fix in its container, never in the diff,
  since context errors are invisible in diffs by definition; **D5** deterministic checks where they
  exist (a markdown table/link lint would have caught v38's broken findings table outright).

  Sequencing: D3+D4 first (free host discipline, attacks the dominant failure class), then D1+D2
  together since D1 is unsafe alone, D5 independently. Four open questions, chiefly whether the
  fix-audit runs every round or only after the last, and whether the ceiling should be restated as
  bounding *rounds that may produce fixes*. See `trilens-loop-feature.md`,
  `parallel-reviewer-fanout-pattern.md`, `a-fix-is-a-change-and-changes-need-review.md`.

## Workspace & Environment

### Framework git calls replace the configured SSH command (P1, found 2027-01-01, v49)

`lr_core/common.py` `network_env()` sets `GIT_SSH_COMMAND` to plain `ssh`, so it replaces a
configured `core.sshCommand`, `GIT_SSH_COMMAND`, or `GIT_SSH`. `scripts/workspace-pull`,
`install-cursor-plugin` and `cursor-refresh-plugin` keep `GIT_SSH_COMMAND` but replace
`core.sshCommand` and `GIT_SSH`. Effect: a user with deploy keys or a wrapper gets
`Could not read from remote repository` on boot, and the session starts from old Lore, while a
plain `git fetch` works. **Repair decision:** resolve per repo in git's order (environment, then
`core.sshCommand`, then `GIT_SSH`); append `BatchMode`/`ConnectTimeout` only when the program is
`ssh`; leave a wrapper or other client unchanged (the subprocess time limit bounds a hang).
**Status (2027-01-01):** built and reviewed (approved for the release check). Branches
`fix/ssh-command`: `lore-framework` `334724b`, `lore-framework-dev` `fdd4468` (tests). Open: release
check by `lore-framework-qa-engineer`, then release as v50 (cache-affecting). No date: nothing starts
the release check by itself. Accepted limit: a wrapper gets no `BatchMode`, so a script run by hand
can wait on its prompt.

### Shared workspace skills in `.agents/skills` — postponed (2026-09-08; updated 2026-12-07)

User decision: revisit later; exclude from the current `lr:check` implementation scope.
A colleague reported that Pi and OMP did not discover the current workspace skills and
suggested `<workspace>/.agents/skills/<name>/SKILL.md` as a shared location. Consider making
it canonical for workspace agent shortcuts, replacing redundant Codex/Cursor copies after
verification rather than maintaining another duplicate tree.

Documentation checked on 2026-09-08 lists this location for
[Codex](https://learn.chatgpt.com/docs/build-skills),
[Cursor](https://prod.cursor.com/docs/skills),
[Pi](https://pi.dev/docs/latest/skills), and
[OMP](https://github.com/can1357/oh-my-pi/blob/main/docs/skills.md).
This is documentation evidence, not a live cross-engine boot test. Recheck supported versions
when resuming. Keep skills one directory below the skills root for OMP compatibility.

Discovery alone is insufficient: generated shortcuts currently depend on an installed
`lr:boot` skill. Pi/OMP also need framework access and appropriate engine execution bindings.
Verify discovery and actual boot before retiring old copies; account for duplicate names,
repo-root discovery boundaries, migration, and the registration/check/publish paths.
Shared workspace shortcuts do not replace engine-specific plugin packaging.

**Update (2026-12-07, Antigravity):** Google Antigravity (`agy`) discovers workspace skills from
`<workspace>/.agents/skills/<name>/SKILL.md` (requiring YAML `name` matching the directory plus
`description`) and `.agents/skills.json` (`entries: [{ path }]`), and does not scan `.codex/skills/`
or `.claude/commands/`. User decided to treat `.agents/skills/` as the default, industry-standard
location for workspace skills in future improvements and to plan native `.agents/` compatibility in
`lore-framework`. Temporary workspace bridge in `agent-workspace`: `.agents/skills.json` pointing to
`lore-framework/.cursor-skills` (whose `lr-*/SKILL.md` files already carry `name: lr-*` and resolve
`<framework-root>` cleanly in place). Remaining native gaps: `lore-framework/skills/*/SKILL.md` omits
`name:` and `skills/boot/SKILL.md` computes `<framework-root>` two levels up (breaks if copied into
`.agents/skills/lr-boot/`); Antigravity plugins under `.agents/plugins/<name>/` require a root
`plugin.json` while `lore-framework` ships only engine-specific plugin manifests and uses
`${CLAUDE_PLUGIN_ROOT}` in `.mcp.json`; and `docs/engines/` has no Antigravity profile yet (`lr-core
preflight` falls back to `claude` with `confidence: assumed`). See
[antigravity-agents-compatibility.md](antigravity-agents-compatibility.md).

### Workspace Lifecycle Redesign (designed 2026-08-09, not yet implemented)

- **Full producer/publish-half design for the workspace layer.** v25 shipped a consumer-only
  workspace layer: `workspace-pull` clones/pulls but nothing ever commits or pushes workspace-root
  state (`workspace-init` never commits, `workspace-pull` phase 3 edits `.gitignore` without
  committing, `finalize` phase 4 is scoped to `agents/`, `/lr:update` explicitly excludes the
  workspace repo). Live evidence on the dogfood workspace: dirty `AGENTS.md` and a dirty registered
  shortcut from framework-generated refreshes, a stray untracked `scripts/lr_core/` copy, and no
  origin remote at all. A full design session (2026-08-09) produced a reviewed-ready four-command
  surface — `init` (rework: converges to disk reality, absorbs `--refresh`/`--reconfigure`), `pull`
  (small deltas: all-child-repos `.gitignore` coverage, undeclared-repo nudge), new **`push`**
  (commits/pushes only a canonical workspace-owned-paths set — descriptor, memory files,
  `.gitignore`, `README.md`, registered shortcuts — never child repos or arbitrary dirty files),
  new **`status`** (read-only, 13-finding diagnostic catalog sharing one deterministic scanner with
  `/lr:check` #22–24) — plus a v3 memory-file contract (named sections `## Lore Framework` /
  `## Repositories` / `## Agents` replacing the `<!-- lr:workspace-init:* -->` markers, one writer
  per section) and an init remote-sync found-vs-join seam. Status: designed and reviewed-ready, not
  implemented; four independently-shippable phases planned. **Absorbs and supersedes** the
  "Undeclared-top-level-repo nudge" bullet below (§ Workspace Pull) — it ships as a
  `workspace-pull` delta in the design (§ 5.2), not a separate feature. **Touches without
  resolving** — different scope/git-root, connection noted only: "Workspace-root paths gap
  (documented, not fixed)" below (§ Write-Aware Gate — the new `push` command publishes
  workspace-root files but is not a workspace-aware *gate*), and B7 "Orphan version stamps"
  (`workdir/what-to-improve.md`; backlog entry § Boot-Time Auto-Commit + Auto-Push of Upgrades
  above — that item is about per-*child-repo* upgrade-stamp commits, a different git root than the
  workspace meta-repo `push` operates on). Full design (12 numbered decisions D1–D12, six open
  questions, phased implementation plan): `workdir/draft-workspace-lifecycle.md`. See
  `v25-workspace-pull-init-design.md` (the shipped predecessor this reworks/extends).

### Automatic Workspace Refresh (designed 2026-08-23, not yet implemented)

- **Daily workspace refresh at agent boot — v42 candidate, cache-affecting.** `/lr:workspace-status`
  already diagnoses workspace drift and names every fix; what is missing is that it never runs on its
  own. Design: `lr-core preflight` gains a second leg after the agent-repo pull — if the workspace has
  not been refreshed in **16h** (not 24h: a 24h window drifts later every day, 16h always clears
  overnight), run `workspace-pull`, then an **in-process** `workspace_scan`, and report only `warn`
  findings, reusing the scanner's `{id, severity, data}` verbatim so `docs/workspace-status.md` keeps
  ownership of message and fix prose. Sequential with the agent-repo pull, because `workspace-pull` has
  no TTL awareness and would contend on `index.lock`. TTL keys on **last-attempt**, never last-success.
  An `O_EXCL` lock file with a 300s stale reclaim, because a killed refresh that left a fresh timestamp
  silently disables the feature for a full window. **Never clones** (missing declared repos
  short-circuit to `setup-required`), and **reports rather than guards** on dirty child repos. Two
  implementation traps recorded in the draft: `cli.py` wraps all of `cmd_preflight` in one
  `except Exception` → exit 2 → *every* boot routes into the Manual Boot Procedure, so each new I/O
  call must degrade to a status value rather than raise; and `subprocess.run(timeout=)` SIGKILLs bash
  only, leaving `workspace-pull`'s backgrounded `git` children alive (needs `start_new_session=True`
  plus a process-group kill). Deliberately out of scope: a workspace cleanup command. Reviewed by three
  cold reviewers plus a lean pass; no code written. Full design:
  `workdir/draft-workspace-auto-refresh.md` (commit `f09ed9a`). See `workspace-auto-refresh-design.md`,
  `freshness-contracts-at-session-boundaries.md`, `workspace-lifecycle-four-commands.md`.

### Init / Workspace Bootstrap

- ~~**Workspace creation automation**~~ — resolved by the v25 `/lr:workspace-init` setup wizard; no
  separate create-workspace command.
- ~~**Richer `/lr:init` payloads**~~ — resolved by hard rename to `/lr:workspace-init` with payload v2
  (repos, agents, commands, worktree convention; markers `lr:workspace-init:*`).
- ~~**`/lr:workspace-sync` → `/lr:workspace-pull`**~~ — landed in the local v25 workspace slice:
  two-level pull (`lore-workspace.md` + domain `repos:`), optional workspace git root, and gitignore
  plumbing. See `v25-workspace-pull-init-design.md`.
- **Sync CLAUDE.md on framework version bump** — v11 changed the payload header; users rerun
  `/lr:workspace-init --refresh` manually. Options for future: `/lr:update` chains workspace-init.
- **register-repo in workspace-init wizard** — deferred v26 (hint only in v25 setup summary).
- **Booted-agent nudge for un-initialized workspace** — still deferred; workspace-init setup path
  is the preferred discovery mechanism.

### Workspace Pull (`/lr:workspace-pull`; lineage from `/lr:workspace-sync`)

- **`repos:` validators in `/lr:check`** — verify URL syntax (parseable, has scheme), reachability (probe with `git ls-remote`, run sparingly because network), dir-name collision (two declared URLs deriving the same dir name across descriptors). Not added in v11 by design; v25 added unsafe URL rejection in the script but not the full check suite. Trigger: user reports stale or broken URL lists; multi-domain workspaces accumulate friction. See `v25-workspace-pull-init-design.md`.
- ~~**Undeclared-top-level-repo nudge**~~ — *absorbed 2026-08-09* into the workspace-lifecycle
  redesign above (design draft, not yet implemented) — ships as a `workspace-pull` phase-4 delta
  per the design's § 5.2. Original ask: when `/lr:workspace-pull` finishes and there are top-level
  git repos in the workspace that aren't declared in `lore-workspace.md` or any domain `repos:`
  field, print a one-liner naming them and suggesting declaration.
- **Per-entry overrides in `repos:`** — schema currently is a flat URL list. Branch pinning, custom dir name, depth, etc. would need an object-form entry: `{ url: ..., branch: ..., dir: ... }`. Defer until real-world usage demands it; v11 schema is deliberately tight. See `workspace-sync.md` Limitations.
- **Inline-flow form (`repos: [a, b]`)** — deliberately not supported in v11 to keep the awk parser surface small. Reconsider only if users complain.
- **workspace-sync BatchMode behavior-change note (v14, doc follow-up)** — v14 added `GIT_SSH_COMMAND` `BatchMode=yes` to `scripts/workspace-sync`; SSH keys needing an interactive passphrase (not in an ssh-agent), or unknown host keys, now fail-fast instead of prompting. Correct for parallel jobs, but currently undocumented — add a one-line note to `release-notes/14.md` § workspace-sync (or a future release-notes). Low-severity `/code-review` finding, shipped as-is. See `portable-shell-in-framework-docs.md`.

### Worktree Convention

- **Invariant enforcement in `/lr:check`** — warn when a top-level repo dir is on a non-default branch (violating the worktree-convention invariant). Cheap check (a git command per repo). Trigger: drift observed in real use. See `worktrees-convention.md`.
- **Orphan-worktree / orphan-note checks** — optionally flag worktrees in `.worktrees/` with no tracking note in `agents/<name>/worktrees/`, or notes with no corresponding worktree. Weak signal (the note pattern is opt-in). Defer unless agents widely adopt the note convention.
- **Branch-naming convention check** — verify branches in worktrees follow the suggested `<agent-name>/<slug>` form. Very opinionated; probably never needed.
- **Worktree lifecycle and Git-derived audit** — extend the placement convention with one-writer ownership, park/handoff rules, WIP commits instead of routine stashes, and retire-after-land cleanup. Report branch, last-commit age, clean/dirty status, and merged status; flag stale or unowned dirty trees without mandatory custom metadata. Do not introduce a wrapper command unless this convention and report prove insufficient. See `worktree-lifecycle-and-audit.md`.

### Workspace Refresh State Root (found in use 2026-08-31)

- **`workspace_refresh` resolves its state root from cwd, not the workspace.** Merge's Step 0 runs
  `preflight --agent-dir … --fresh` with no `--workspace`, which defaults to the current directory;
  run from `<repo>/agents/<agent>/reflections/` it created a second
  `.tmp/lr-state/workspace-refresh` there, 31 minutes after the legitimate workspace-root one.
  Three effects: litter wherever cwd lands; **the 16h TTL is defeated** (a look-up under a different
  root finds no state and re-refreshes); and it **escapes the gitignore**, because the
  workspace-owned line is the anchored `/.tmp/` and a nested `.tmp/` inside a lore agent repo is not
  matched — so it shows untracked and is exactly what a directory-wide `git add` sweeps up.
  The leg already resolves a session inside `.worktrees/` back to the workspace root; that upward
  resolution is not general. **Fix in the resolver, not the call sites** — search upward for the
  workspace marker the way `preflight --agent-dir` searches upward for `role.md`, and refuse to
  write state when no workspace root is found. Adding `--workspace` to each caller is the
  wording-not-structure move. See `workspace-auto-refresh-design.md` § Bug found in use,
  `workspace-owned-default-ignore-lines.md`, `short-circuit-on-the-condition-not-a-proxy.md`.

### Workspace Topology

- **Discovery gap for nested agent repos** — workspace discovery scans direct subdirectories of cwd only; nested agent repos are invisible to `/lr:list-*`, `/lr:check`, `/lr:recall`, `/lr:workspace-sync`, `/lr:spawn-teammate`, `/lr:boot`. Currently `lore-framework-dev/` is nested inside `lore-framework/` as a temporary placement, reachable only via the registered `/lr-lore-architect-agent` shortcut. User will extract to a workspace-root sibling on its own GitHub repo. Tracked here for the eventual move; deeper question of whether discovery should walk one level (or accept a config-file hint) is open if nested layouts become a recurring pattern. See `agent-discovery-nesting-constraint.md`, `plugin-vs-agent-repo-separation.md`.

## Framework Upkeep, Distribution & Docs

### Marketplace Distribution & Visibility (2026-07-12)

Cross-engine plugin-marketplace readiness. Anchor topics: `engine-marketplace-readiness.md`,
`cursor-plugin-distribution-update-model.md`, `plugin-distribution.md`.

- ~~**Cursor + Claude manifest visibility enrichment**~~ — *done 2026-07-12.* Added `displayName`
  + `keywords` to `.cursor-plugin/plugin.json`; added `$schema` + `displayName` + `homepage` +
  `keywords` to `.claude-plugin/plugin.json`. Cursor/Codex logo references now use PNG assets.
- **Submit `lr` to the Claude community marketplace.** Run `claude plugin validate --strict` locally,
  then submit via the Console form (`platform.claude.com/plugins/submit`, works for individual
  authors; the claude.ai form needs Team/Enterprise). Approved plugins pin to a commit SHA in
  `anthropics/claude-plugins-community` and sync nightly. Low effort; biggest Claude visibility win.
  See `engine-marketplace-readiness.md`.
- ~~**Codex packaging discrepancy — verify before building**~~ — resolved empirically on
  `codex-cli 0.142.5` during v25. Codex still accepts the legacy Claude marketplace fallback, but
  when `.agents/plugins/marketplace.json` is present it prefers the native marketplace file.
  `.codex-plugin/plugin.json` is the Codex version-bearing manifest; `.agents/plugins/marketplace.json`
  has no per-plugin version. Keep using live parser tests for future Codex packaging changes. See
  `engine-marketplace-readiness.md`, `plugin-distribution.md`,
  `codex-cli-plugin-loading-findings.md`.
- **Cursor seamless-update path (team marketplace + Auto Refresh).** Stand up + validate a Cursor
  team marketplace with Auto Refresh + the Cursor GitHub App — the only "push once, all Cursor
  installs converge" lever. Currently only `--plugin-dir` is validated (Tier-B gap). Point the
  tracked branch at a release tag, not raw `main` (10-min batch re-index ships half-states). See
  `cursor-plugin-distribution-update-model.md`.
- **Plugin logo assets.** Cursor and Codex consume PNG logo assets from `assets/logo*.png`. Claude has
  no logo field today; revisit if Claude adds one.

### OKF (Google Open Knowledge Format) Alignment (2026-07-20)

- **Evaluate OKF compatibility/adoption for lore topics.** Google announced OKF v0.1 (2026-06-12, Apache 2.0): a vendor-neutral spec for knowledge as markdown + YAML frontmatter in git-hostable directories, linked into a traversable graph — a standards-level move in exactly our substrate space. If it gains traction, "OKF-compatible lore" could be a cheap interop/adoption win (any OKF-consuming agent could read a lore repo). **Known conflict:** OKF requires frontmatter (`type` field) on every knowledge file; our lore topics are deliberately frontmatter-free (frontmatter only on descriptor files, per `conventions.md`). Options to weigh: (a) adopt minimal frontmatter on topics — a real convention change; (b) an export/bridge script (`lore → OKF bundle`) keeping our format canonical; (c) watch and do nothing until OKF shows real consumer traction. Read the actual spec first (single page, per announcement) — the survey worked from secondary coverage. No action until evaluated; don't let a v0.1 spec drive a convention change. See `similar-projects-landscape.md` § Standards-level developments.

### Consistency Checks (`/lr:check`) & Plugin Manifest (v14, v15)

- **check #19 — skip a missing `marketplace.json` gracefully.** Check #19 reads `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/marketplace.json` unconditionally. It's co-located for this plugin (source `"./"`), but co-location isn't guaranteed for all install/cache layouts (a marketplace-install cache may carry only `plugin.json`). Make the `marketplace.json` half conditional on the file existing, rather than erroring. Low-severity `/code-review` finding, shipped as-is. See `consistency-checks.md`, `plugin-manifest-versioning.md`. (`docs/check.md`)
- **Verify whether a manifest-version bump alone triggers Claude Code cache auto-invalidation.** If a `1.<VERSION>.0` manifest bump *alone* makes the platform refresh its cache (not merely *detect* the release), the manual Clear Plugin Cache footer could become optional. Test with a real marketplace install + restart — verify empirically before dropping the footer (`verify-before-acting-on-suspected-bugs.md`). Open question from `plugin-manifest-versioning.md`.

### Write-Aware Gate / Migration Write Paths (v15)

- **Bring the v15 collision-check gate to `/lr:update`.** Currently `/lr:update` is interactive-by-design and writes through dirty files unconditionally. Bringing the `dirty ∩ write-set` gate to it would make the principle universal across automatic and user-invoked write paths. Trade-off: `/lr:update` is interactive so the friction trade is different (the user is already at the keyboard), but a same-shape gate would still prevent accidental overwrites. See `dirty-tree-gates-write-vs-read-distinction.md`.
- **A3-arch deferred to v16.** The architecture-lens finding from a late v15 review round, deferred so v15 could ship. Carry forward to v16 design discussions; the specific finding is in the v15 review notes (round-by-round summary in `parallel-reviewer-fanout-pattern.md` § v15 operational lessons).
- **Workspace-root paths gap (documented, not fixed).** The boot-time gate is per-repo and cannot see workspace-root files (`.claude/commands/lr-*-agent.md`). v15 documents this in `conventions.md` § Known gap; protection there is the in-migration three-way merge, not the gate. Fix would require a workspace-aware gate layer; defer until a real bug surfaces. **Touched, not resolved, by the 2026-08-09 workspace-lifecycle redesign** (§ Workspace & Environment above) — its `push` command publishes workspace-root files under user confirmation, but that is a publication path, not a write-time gate; the gap itself is still open.

### Ailment-doc Diagnosis sections after the `/lr:check` front door (2026-09-08)

The three ailment docs, renamed from `doctor-*.md` to `fix-*.md` in the v45 candidate, carry a **Diagnosis** section — hand-run commands that let a
person confirm the problem is real — from a workflow where the user described a symptom and the
agent matched it. The `/lr:check` front-door design ([approved design](../workdir/draft-lr-check-front-door.md)) turns
two of those ailments into computed findings (P2, P4), which makes those manual steps largely
vestigial: the script hands over the fact directly.

**User decision 2026-09-08: keep them for now**, and revisit once `/lr:check` has accumulated its
full functionality — the volume of what the front door now carries is the reason to look again, not
the ailment docs themselves. The one case that still needs a hand-run confirmation is the bootstrap
trap: a session on a stale cache is running the *old* `check.md` and cannot reach P2 at all, so a
manual path has to survive somewhere. Whether that lives in the fix docs or in `INSTALL-<ENGINE>.md`
is the open half.

### Unified Check Front Door (`/lr:check`, shipped v45, 2026-09-09)

Design findings the v45 review produced that shipped knowingly. Four others were fixed before the
ship; these are the residue. See `unified-check-front-door.md`.

- **The default report drowns in one info category.** On this workspace: 997 repo findings, 965 of
  them `R6 reference_cautions` from legacy unresolved references. `check.md` says "keep the default
  report short" while `summary` hands the renderer a headline of 997 that buries 1 error and 7
  warnings. **Do:** collapse per-agent reference cautions to one row, or exclude them from the
  default summary the way `collapsed` rows already are.
- **`check` is scanner-first where `doctor` was symptom-first.** The `fix-*.md` docs are now
  reachable only through a finding row or an install guide. A symptom with no mechanical finding has
  no route, and `check.md` accepts a free-text symptom without ever saying to consult the fix set
  when nothing fired. **Do:** a short symptom-routing list in `findings-catalog.md` closes it. See
  `ailment-catalog-pattern.md`.
- **Diagnosis lost its literate fallback.** `conventions.md` now files `check` under *Implementation*
  ("the script is the specification"), and `check.md` says "not a literate fallback". When `lr-core`
  cannot run — heavily overlapping with the situations people run a health check in — there is no
  hand-executable diagnosis path, where v44 had two. **Do:** decide deliberately whether that is
  acceptable or whether the workspace layer keeps its literate route. See
  `literate-accelerator-pattern.md`, `script-emits-data-doc-owns-the-words.md`.
- **Minor, same ship:** `R13` compares a git commit time against a filesystem mtime (not versioned,
  fires for about half the agents); the "Check your Lore installation" block is pasted verbatim into
  four docs and names all three engines inside engine-specific guides
  (`per-site-authoring-is-not-duplication.md` — run the scope test); `release-notes/37.md` still
  links the deleted `docs/doctor.md`.

### Operation Notice Convention (shipped v45, 2026-09-09)

See `operation-notice-convention.md`.

- **The convention contradicts its own first application.** `conventions.md` says a notice "fires
  only when the operation actually runs. Silence on a no-op is the point." `version-check.md` Step 0
  fires *before* the collision gate, so it can announce a write-commit-push that then defers with
  zero writes. **Firing before the write is the correct behavior; the rule's wording is what is
  wrong. Do:** reword the convention. General form worth naming as its own topic if it recurs: when
  a convention and its first implementation land in the same change, audit the implementation
  against the rule's *literal words* — the author reads the rule as they meant it, not as they
  wrote it.
- **The convention is applied on one call path of two.** `attach.md` and `process-merge.md` both run
  full `preflight`, which runs the workspace-refresh leg — neither passes `--no-pull` nor
  `--no-workspace-refresh`, and neither renders `data.workspace_refresh` at all. So attach and merge
  can still fast-forward every repo in the workspace silently, which is one of the two cases the
  convention names; only `agent-boot.md` renders it. **Do:** render the notice on all three paths.
  Instance of `a-change-set-is-wider-than-its-diff.md` — naming two example cases obliges you to
  check every *call path* of both, not the one doc you happened to be editing.

### Ailment Catalog (was `/lr:doctor`, v12; skill removed v45)

**v45 removed `/lr:doctor`.** The catalog survives as `docs/fix-*.md`, reached from `/lr:check` finding rows and the install guides; items below predate that and are re-read in that light.


- **Accretion candidates** — additional ailments to capture when real-world cases surface: workspace-sync conflict shapes, common merge-conflict reconciliation recipes, onboarding-doc anti-patterns (terminology/framing traps), agent boot failures from missing `lore-repo.md`/`role.md` files, registered command desynced from agent name. Add as cases distill from real usage; do not pre-populate. See `ailment-catalog-pattern.md`.
- **`doctor-macos-tcc-permission-loss` — ready to author (2026-07-25).** Mid-session revocation of macOS TCC access to `~/Documents` makes every read under the workspace fail with `Operation not permitted` while `~` stays readable. Distinctive signature, one-line probe to confirm, one-line user fix (re-grant in System Settings, fresh session), agent-unrepairable — and it silently corrupts any lifecycle run spanning the transition. Clears the universality gate: any macOS user whose workspace lives under a TCC-protected directory. Diagnosis, misdiagnoses to skip, and blast radius are already written up in `macos-documents-permission-loss-mid-session.md`; the remaining work is the catalog member doc (now `fix-macos-tcc-permission-loss.md`) + registration in `docs/findings-catalog.md`.
- **Ailment-discovery hook in finalization** — when a session diagnoses an issue not yet in the catalog, the finalize flow should prompt: "Was this an ailment? Add a `doctor-<slug>.md` topic?" Lightweight discipline cue. Trigger: after enough sessions where catalog gaps were noticed only after the fact.
- ~~**`/lr:check` cross-reference to `/lr:doctor`**~~ — moot since v45: `check` *is* the front door. If users discover gaps where `/lr:check` reports clean but a runtime issue persists, that's still the signal to add a new `fix-*.md` case.

### Lifecycle Harness Reliability (found 2026-08-31, running the v44 gate)

- **`run_matrix.py` exits 0 on non-results.** It exits 0 when the suite refuses to run (`LR_LIFECYCLE` unset, after printing the resolved plan) *and* when module runs fail (a completed matrix summarised `5/27 module runs ok` and still exited 0). Any CI wiring on this runner today is a guaranteed false green. **Do:** exit nonzero on refusal; exit nonzero when any module run failed; give identity-blocked engines a status distinct from `failed`, since they currently render as `failed 0.0s` per module and read as ~18 test failures when they are *two engines that never started*. See `lifecycle-harness-exit-code-is-not-a-verdict.md`, `a-gate-that-died-is-not-a-gate.md`.
- **`test_05` / `test_08` / `test_12` are structurally flaky.** Each asserts the end state of a long model-driven chain and fails at whatever step the model stopped at — `test_05` failed at three different assertions across three runs, the exact distribution its own source comment documents. A test that moves between runs certifies nothing. **Do:** restructure to assert per-step, or accept them as non-gating. `test_08` additionally reads the wrong capture surface (`transcript-vs-final-message-assertions.md`). See `triage-a-red-module-against-its-own-history.md`.
- **No test covers `preflight --agent-dir`'s upward search (v44).** The new resolution was hand-verified across five invocation shapes, which is not a gate. **Do:** add a deterministic test, proved red against v43 (`prove-a-new-test-red-against-the-previous-tag.md`).
- **Codex/Cursor gate coverage needs local install changes — user decision.** On this machine a worktree-based run passes identity on Claude only: Codex's marketplace source in `~/.codex/config.toml` points at the main checkout, and an installed Cursor v42 tree can outrank `--plugin-dir`. Clearing them means repointing Codex's source at the worktree and moving `~/.cursor/plugins` aside, then re-verifying identity *after* the move. Not to be done silently mid-gate. See `lifecycle-harness-plugin-identity-unverified.md`.
- **Open after the v47 gate (2026-10-04):** (1) Codex harness default `gpt-5.4-mini` is stale (rejected on ChatGPT-account login) — update `MODEL_DEFAULTS` in `run_matrix.py`/`harness.py`; (2) an `LR_HOME` override would replace the manual throwaway-`HOME` setup for Codex/Cursor worktree runs ([lifecycle-testing-harness.md](lifecycle-testing-harness.md)); (3) Codex `test_05` (boot upgrade must commit) root cause unknown — red on 2026-08-31 and at v47, so likely pre-existing; (4) style `test_30` red on Codex at v47, not triaged; (5) lifecycle never ran on the tagged v47 tree (hidden-skills commit post-dated the gate).

### Documentation / Meta

- **`docs/engines/cursor.md` drift flagged by `cursor-expert` (2026-10-14).** (1) Cursor's docs now
  name the CLI `agent`; the profile says `cursor-agent` in eight places. Not a break — both names
  are symlinks to one binary on 2026.10.01 (ran `ls -la`). (2) Per Cursor's docs a
  `~/.cursor/plugins/local` symlink loads only when its target is inside that folder, so the
  profile's "Local plugins dir symlink" row and `install-cursor-plugin --symlink` (target outside
  the folder) likely describe a surface that cannot work — grade: read the docs. **Do:** probe (2)
  on a real build, then update the row and the script's `--symlink` help; rename (1) at the same
  profile edit. See `cursor-engine-capabilities.md`.
- **Guardrail for stale per-session plugin snapshot at slash-command dispatch (found 2026-08-16).**
  On the "local-agent-mode-sessions" host flavor, a slash command's `SKILL.md` can resolve through a
  per-session plugin snapshot that has diverged materially from the boot-resolved installed root
  (confirmed nine versions stale with an obsolete procedure). Lore alone doesn't protect here — the
  cue arrives at slash-command dispatch, not a task boundary a session would think to check lore for.
  Candidate point-of-use sites, undecided: a version-consistency line in the skill self-location
  preamble, or an `lr-core` check comparing the invoking skill's root against the booted root. See
  `ephemeral-session-plugin-snapshot-topology.md`, `claude-engine-capabilities.md` § Operational
  shape, `point-of-use-guardrails-beat-recorded-lore.md`.
- **Repeated same-conversation boot from registered agent shortcuts (user feedback 2026-10-16).**
  A registered shortcut currently unconditionally routes every matching request through the full
  boot procedure. In a continuing conversation this repeats preflight, repository freshness work,
  Lore-map generation, and the three-line boot announcement even though the same agent's role and
  Lore are already loaded. It creates user-visible noise and needless token work. **Do:** design a
  framework-level loaded-agent guard for generated shortcuts or the boot entry point: reuse the
  already-loaded agent in the same conversation; re-run boot only on an explicit refresh, a task
  that requires fresh repository/system state, or a new conversation. The fix must be generated
  consistently for every engine, preserve the real fresh-state path, and have lifecycle tests for
  both repeated invocation and a new session. Do not rely on an ad hoc per-workspace shortcut edit;
  registration currently regenerates those files. Trigger: next shortcut/boot lifecycle work.
- **Durable asynchronous messages between lore agents (user request 2026-10-16).**
  Today one agent cannot leave a durable, structured message for another agent to consider at its
  next boot. Consult is intentionally read-only, attached agents share one live session, and native
  engine teammate messaging does not persist across sessions or engines. **Do:** design an
  agent-owned inbox/outbox feature. A sender writes a bounded message to the recipient's durable
  inbox without loading or interrupting that recipient; the next successful recipient boot reports
  unread messages and loads them before ordinary task work. Define message identity, sender and
  timestamp, acknowledgement/archive behavior, retention, conflict-safe Git synchronization,
  privacy rules, and a clear distinction between a request, an observation, and a blocking alert.
  The feature must work consistently across Codex, Claude Code, and Cursor, and must not silently
  turn a message into authorization for unrelated writes or external communication. Trigger: when
  cross-agent work needs deferred handoff rather than a live attach or a manual backlog edit.
- ~~**README skills table sync**~~ — done in v11. Table now lists all skills, grouped by purpose (workspace setup / working with agents / session lifecycle / authoring / maintenance), with `/lr:finalize` description corrected to the four-phase form. Quick Start was also restructured to lead with the team-joining path.
- **README skill table refresh** — the table must reflect 31 skills after v45 removed `doctor` and `workspace-status`, with `/lr:check` described as the single health front door. Trigger: next time the README is touched, or sooner if asked.
- **Adopter command-surface curation** — inventory every skill and classify it as daily workflow, collaboration, maintenance, setup, advanced module, or style. Decide retain/rename/combine/progressively disclose/retire, so a newcomer sees load → work/recall → collaborate → finalize → diagnose/refresh without learning the full catalog. Not a raw command-count reduction exercise. See `adopter-command-surface-curation.md`.
- **`trilens-loop.md` "a silent round is not a clean round" is not binding at the weakest Codex tier (2026-07-25).** Shipped as-is in v30: codex/gpt-5.4-mini intermittently returns `FINDINGS: none` on lifecycle scenario 28 over a file with two planted defects — declaring a silent round clean instead of following the retry-then-report rule. 1 failure in 2 repeat runs with an unchanged doc, so it reads as weak-model variance rather than a procedure defect, and the same doc passes on the other two engines and on codex's other scenario. The rule is correct but under-specified for that tier. Candidate fixes: make the retry step an unconditional numbered action rather than a conditional rule, or have the host assert receipt per reviewer before scoring the round. See `trilens-loop-feature.md`, `haiku-ambiguity-detector.md`, `execution-testing-catches-blind-ambiguity.md`.
- **Markdown-renderer compatibility for HTML-comment markers** — `/lr:init` uses `<!-- lr:init:start -->` markers. Some renderers strip HTML comments. If any user's tooling bites on this, switch to visible sentinel headings. No action until observed.
- **Consolidated "framework conventions" doc** — there's `conventions.md`, `worktrees.md`, `skill-doc-pattern.md`-type rules scattered. At some size, a single index or "start here" doc could help. Not urgent.
- **Engine-specific operational docs split** — if Codex-specific install, registration, or finalize behavior keeps growing, move those details into dedicated engine-targeted docs and have the higher-level engine docs and relevant skills point to them ("if you're on Codex, read this"). Goal: keep the main docs shorter while making repo-driven, Codex-native self-install/discovery easier for the agent when a user just drops a repo link. Deferred until the Codex path grows enough to justify the extra structure.
- **Broken `contributions-feature.md` reference in `framework-scope-vs-agent-scope.md`** — its See Also points to `contributions-feature.md` which doesn't exist in `lore/`. Pre-existing dangling link; worth a cleanup pass on See Also sections across topics. Open sub-question: `/lr:check` claims reference integrity (checks 9–10 per `consistency-checks.md`) but this dangling link persists — either the check covers something narrower or it has a gap. Investigate during a future framework-maintenance session.
- **`agent-boot.md` team-shared framing note (open decision)** — the team-shared-knowledge principle is now named in lore and surfaced in the public README. Open question: should `agent-boot.md` (the universal boot procedure) also carry a one-line framing note so every agent at boot time understands its workspace is team-shared? Pro: universal applicability — every agent inherits the framing without depending on whether their specific lore captures it. Con: scope-creep into universal machinery; risk of cluttering the boot procedure with conceptual content; possibly redundant with README. Surfaced by the sonnet review; not yet decided.

## Ship Closures (archive)

### v32 SHIP CLOSURE (2026-07-28, local — not pushed)

**Version-agnostic registered boot shortcuts.** Fixes generated per-agent shortcuts
(`/lr-<agent>-agent`, `$lr-<agent>-agent`) baking an absolute, version-pinned path to
`agent-boot.md`, which silently breaks after a framework upgrade on any engine using a versioned
plugin-cache install (first observed on Codex: a shortcut pinned to a dead `1.27.0` path after
upgrading to `1.31.0`). Shortcuts now pin only agent name + absolute agent directory; framework
authority comes from self-locating off the session's actively installed boot skill, documented
per-engine in `docs/engines/<engine>.md` § Registered shortcut bootstrap.

Local commits: `lore-framework` `4f35a0f`, `lore-framework-dev` `84395f8`, both on
`codex/shortcut-bootstrap` (not yet merged to `main` as of this entry — see
`workdir/v31-feedback/` round 5 for the merge-to-main follow-up). `VERSION` 32, all four manifests
`1.32.0`, `release-notes/32.md` written.

**Shipped under an explicit, independently-attributed user waiver in all three engine sessions
(Claude, Codex, Cursor each confirmed directly, not by cross-engine relay — see
`workdir/v31-feedback/STATUS.md`), not release-green:** the real per-engine upgrade-lifecycle
regression (register → upgrade installed plugin without rewriting the shortcut → invoke → prove
the new active `agent-boot.md` + stored agent directory are used) was **not implemented or run**.
This is the single test that would directly prove the fixed defect is actually gone end-to-end.
**Filed here as the required follow-up, not a deferred nice-to-have.**

Full design + implementation + release-readiness record: three-round cross-engine review at
`agents/lore-architect/workdir/v31-feedback/` (`CONCLUSION.md`, `STATUS.md`, 31 messages). First
live exercise of ad hoc cross-engine (not cross-subagent) collaboration via a shared
filesystem folder — see `workdir/draft-cross-engine-team-feature.md` for the resulting feature
proposal to generalize the pattern.

Push not authorized as of this entry — separate explicit step. See `versioning-release-types.md`
§ v32.

### v25 SHIP CLOSURE (2026-07-12)

**Ground truth before final push (verified 2026-07-12).** `lore-framework/main` carried three
local v25 feature commits:

- `4f3bfcf` — Cursor ops parity
- `258ad0e` — native Codex plugin packaging + four-manifest discipline
- `0311ab6` — workspace slice (`workspace-pull` + `workspace-init`)

v25 feature scope is complete: Cursor ops parity, Codex formal packaging, workspace pull/init,
`migrations/25.md`, release notes, and the four version-bearing manifests are in `lore-framework`.
The old branch/scope story that v25 is only half-done on `v25-cursor-ops-parity` is stale.

A reflect-path doc-fidelity fix landed this session: `docs/process-reflection.md` now anchors the
explicit `agents/<agent-name>/reflections/` write path (was a role-only reference that a weak/Codex
model wrote to repo root). The four v25-touched lifecycle scenarios (reflect, workspace-init,
workspace-pull, check) are all fixed and re-verified **green on Claude Code + `haiku`**
(`Ran 4 tests in 268s, OK`). Static `/lr:check` and `plugin validate --strict` are green. See
`v25-lifecycle-scenario-fixes.md`, `reflect-path-anchoring-fidelity-fix.md`.

Final release disposition:
- PNG logo migration is accepted: Cursor and Codex manifests point at PNG assets, and the previous
  `assets/logo.svg` is removed from the distributed plugin tree.
- The workspace-root `lore-workspace.md` edit belongs in the meta workspace repo.
- The full three-engine `LR_LIFECYCLE=1` rerun after targeted fixes was explicitly waived by the user
  as an acceptable quality tradeoff for v25; targeted re-runs for the four failures are green.
- Post-push: submit `lr` to the Claude community marketplace.

Anchors: `v25-cursor-ops-parity-design.md`, `v25-workspace-pull-init-design.md`,
`engine-marketplace-readiness.md`, `plugin-distribution.md`, `plugin-manifest-versioning.md`,
`versioning-release-types.md`.

## How To Use This Backlog

- Add a bullet when an idea comes up during design but won't ship this session.
- Promote to its own lore topic + workdir draft when it becomes active work.
- Delete bullets that become moot (e.g., if a new framework mechanism obsoletes them).
- Reread at the start of framework-design sessions — surprises emerge from the accumulation.

## See Also

- `workdir/draft-lr-init-feature.md` — design session that established the v9 deferred list (many items above originate there)
- `design-doc-before-implement.md` — why active items get a workdir draft before framework-file edits
- `framework-scope-vs-agent-scope.md` — test for whether a proposed framework item belongs here or in agent-owned territory
- `feedback-don-t-defer-completable-scope.md` — when *not* to add to this backlog: bounded mechanical sweeps belong in the current ship, not deferred

### summarize.md is long enough that agents page it and miss the tail (v41)

`docs/summarize.md` is 492 lines. Observed agent reads during the v41 gate were lines 1–100,
100–299, 300–449 — the tail was never read. That is how the `usage:` obligation at line 383 went
unperformed while the agent held both the stats JSON and the frontmatter schema.

v41 worked around it by moving the *order* into `finalize.md` Phase 3 (96 lines, read whole) and
restating the obligation at the end of Step 2. Neither addresses the underlying shape: a procedure
doc whose instructions can fall outside what the executor reads.

Options not taken: split the doc, or move usage resolution into `lr-core` as a literate accelerator
so the step is one deterministic call rather than a documented sub-procedure. The second is the
better fit for the framework's own patterns.
