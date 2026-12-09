---
name: codex-task-automation
description: Builds client automations for the Codex app through discovery, graph-engineered task skills, reusable scripts, real-data validation and separate schedules. Use when setting up programmed tasks, scheduled tasks or recurring client workflows in the Codex app. Not for executing an existing task skill or configuring OS cron, ChatGPT Space schedules or a generic agent platform.
---

# Codex Task Automation

Turn a client's recurring workflow into independently maintainable tasks. Each recurring responsibility has **one execution skill and one Codex scheduled task**. All responsibilities of a macro-task share one canonical `codex/tasks/<macro-task>/` folder. This setup skill is interactive; never schedule it as the execution skill.

Done means: discovery resolved, task contracts implemented, tests pass, real-data outputs accepted by the user, and every authorized schedule verified in the Codex app. Report intermediate states honestly: `draft`, `built`, `tested`, `awaiting-acceptance`, `ready-to-install`, `active`, `blocked`.

## Dependencies and resources

- Use **graph-engineering** in Skill + Loop modes for design, generated skills and the final audit. Resolve and read it by name from the environment's skills catalog; never hardcode its harness path. If absent, complete discovery and the portable brief, then report the missing dependency before claiming graph-engineered implementation.
- Use **openai-docs**, when available, for current Codex scheduling and discovery behavior. Otherwise verify official OpenAI documentation directly.
- Bundled helper requires Python 3.9 or newer, standard library only. Client scripts declare their own dependencies and reproduce their environment with a lockfile when packages are needed.
- Read [discovery](references/discovery.md) during intake.
- Read [workspace and contracts](references/workspace-contracts.md) before creating files or splitting tasks.
- Read [Codex scheduling](references/codex-scheduling.md) when checking capabilities and installing schedules. External-system references carry `checked_on`, `checked_against` and `revision`; verify live behavior before using them, updating the stamp and content together when changed.
- Execute [workspace initializer](scripts/init_workspace.py) to create the canonical folder without overwriting existing files.
- [Behavioral evals](evals/evals.json) define representative acceptance scenarios for this setup skill; use them when reviewing it.
- [Build validation](evals/build-validation.md) records checks actually run and remaining coverage limits.

## Workflow

### 1. Discover the result and the actual environment

Read applicable AGENTS.md and supplied client documents. Inventory answered facts before asking questions. Work through the discovery reference in small relevant batches; avoid dumping a questionnaire. Distinguish facts, assumptions and unresolved decisions. Ask all questions needed for the specific workflow, including domain-specific rules the checklist does not cover.

Start with Result → Purpose → Plan: the measurable result, why it matters, then actions. Request a representative real example and what the client considers correct. Record answers and unresolved items in `brief.md` once the root is known. Do not ask about a real client when the request is only to create this setup skill.

Identify the client account, operating system, Codex project, actual tools, unattended permissions, Python/runtime, writable storage, machine availability and schedule controls. Discovery in this chat does not prove tools work in a scheduled run. No invented MCP methods, credentials or scheduling endpoints. Keep independent preparation moving while missing critical answers remain pending.

### 2. Split recurring responsibilities with graph-engineering

Read graph-engineering's Skill and Loop references and apply its core method. Define done, list input/output contracts, draw the graph, run the wait test and apply the four-condition test to each recurring task. Store the graph and decisions in `architecture.md`.

Apply SOLID pragmatically:

- **SRP:** split by independently owned business outcome, cadence, side effects, acceptance rule or reason to change. A parser or formatter is usually a script, not another scheduled task. Do not split an atomic business transaction across schedules.
- **Open/closed:** configure client filters and thresholds instead of copying the engine.
- **Substitution:** adapters preserve the input/output contract and failure semantics.
- **Interface segregation:** each task consumes only the fields and tool operations it needs.
- **Dependency inversion:** business rules depend on stable records and adapter contracts, not provider UI details.

Create one uniquely named skill and one schedule specification per recurring task; share libraries and data contracts across tasks. Reuse an existing matching skill or schedule instead of duplicating it. One-time setup, migrations and utility functions get no schedule.

Independent tasks may run concurrently only when they do not conflict. Dependent tasks require a readiness/freshness check on versioned producer artifacts; a later start time alone does not guarantee dependency completion. On missing or stale input, defer with a bounded retry or report blocked; do not publish a partial result as complete.

### 3. Establish one canonical macro-task root

Use an existing client-approved base when supplied. Otherwise propose `<client-system>/codex/tasks/<macro-task>/`; without a system use the device's resolved Downloads folder plus `codex/tasks/<client>-<macro-task>/`. Do not hardcode this repository, a username, or a cross-platform Downloads path. Namespace clients so equally named workflows cannot share state accidentally.

Run from this skill's base directory, replacing values with safely quoted arguments:

```bash
python3 scripts/init_workspace.py --base /absolute/client-system --name client-sales --task import-leads --task draft-followups --task weekly-report
```

The helper creates folders and a draft manifest, not working client skills or schedules. Complete the manifest and contracts using the workspace reference. Keep docs, scripts, skill sources, tests, data, logs, state and schedule specifications under this root. Only discovery links, app-owned schedule metadata and secure credential stores live elsewhere. Never relocate existing user files without a demonstrated need and authorization.

### 4. Implement reusable execution skills and code

Use graph-engineering to author each skill with its task contract and at least three meaningful evals before implementation. Keep the setup interview and graph generation out of execution skills.

Prefer deterministic scripts for fetching through supported APIs, parsing, filtering, calculation, deduplication, formatting, file handling, checkpoints and validation. Prefer existing connectors/plugins/MCPs for authenticated service access. A Python process cannot automatically inherit a connector's credentials or call harness-only tools: choose a real API adapter with secure auth, or let Codex call the connector and pass structured records to the script. Programmatic tool orchestration is usable only when the scheduled runtime exposes it.

Reserve model work for judgment, extraction from ambiguous text and synthesis. Use bounded queries, pagination, incremental cursors and compact structured results. Avoid computer use, screenshots and browser clicking; when no supported programmatic route exists, explain the missing capability and propose an API/export adapter rather than silently adopting computer use.

Every execution skill must:

- Resolve its canonical root from explicit task configuration; read only its contract, relevant lessons and bounded recent state.
- Execute maintained scripts or named, discovered tools. Never generate fresh automation code during routine runs. Missing code/auth/schema changes produce a repair report, not a spontaneous rewrite.
- Validate inputs; check producer readiness; enforce item/time/API-call budgets; lock owned state; handle empty input as a successful no-op.
- Separate planning/validation from external writes; support dry-run where meaningful; preserve explicit authority for sending, publishing, deleting or updating records.
- Use stable idempotency keys, atomic checkpoint/output writes and bounded retries. Reconcile ambiguous external writes before retrying. Mark failures and do not advance checkpoints past failed items.
- Verify actual destinations and record a compact per-task run log, evidence paths, errors and next action. Never put secrets in prompts, manifests or logs.

Bundle reusable adapter/CLI code and tests. Document command, input/output schema, exit codes, timeout, dependencies and dry-run behavior. Share code through stable interfaces; each skill remains responsible for its own outcome.

### 5. Test, then validate against real data

Run graph-engineering's skill linter and lane parity checks on generated skills. Run meaningful script tests for normal/empty input, malformed records, pagination, duplicate reruns, stale upstream data, partial failures, auth expiry and overlapping runs where applicable. Add a small end-to-end fixture that checks the business result, not just file presence.

Execute each actual schedule prompt manually in the target project/runtime. Use a fresh evaluation session where authorized and available; record which models and tools were actually tested. Do not claim a synthetic fixture proves a real integration works.

Run an authorized representative real-data sample through every task and through cross-task dependencies, initially read-only/dry-run/draft. Compare outputs to source records and agreed acceptance criteria. Record sample scope, source IDs, timestamps, result paths and defects in `validation.md`, minimizing unnecessary sensitive copies. Include duplicate replay and a second representative run to prove repeatability. If proving delivery requires a real write, use a specifically authorized test destination.

Show concrete outputs and request user acceptance. The user must confirm the tested behavior is correct before unattended activation. Iterate on specific feedback, retest impacted tasks and dependencies, and show corrected evidence. Cap each repair cycle at three attempts or stop on unchanged feedback; record unresolved defects and keep activation pending, then continue when new input arrives. Silence, a passing test suite or an earlier request to automate is not acceptance of the outputs.

### 6. Final graph audit and install the Codex schedules

Run **graph-engineering again** on the completed files, dependencies, scripts and schedule plans. Verify SRP, evaluators, runtime compatibility, failure propagation, durable memory, budgets, lane parity and all outstanding defects. Record findings in `architecture.md` and `validation.md`.

Only after tests pass and explicit real-data acceptance is recorded, install/enable one Codex scheduled task per recurring execution skill using the scheduling reference. Preserve existing IDs and paused state unless resumption is authorized. Do not schedule this setup skill or create a catch-all macro-task schedule.

Read back each installed schedule, verify the prompt, skill, project, cadence/timezone and status, and record its real app ID in the manifest. Trigger a supported test run and inspect evidence where available. A create response alone does not prove execution success; distinguish `active, first run pending` from `active, verified run`.

When management controls are unavailable, leave exact specifications and explain that installation is pending. Mark them ready-to-install only after the testing and acceptance gates pass. Never claim schedules exist from local plan files alone. User-run setup through the app is a valid fallback; do not manipulate private app databases or install OS cron.

### 7. Handoff and maintenance

Report the root, each task → skill → schedule ID/status mapping, tested evidence, confirmed behavior and any remaining runtime limitation. Give precise instructions to pause/resume schedules, inspect logs, repair failed inputs and update a task without affecting siblings. Monitor initial outputs; changed business rules, destinations, schemas or material side effects return through relevant tests and user acceptance before activation of the changed behavior.
