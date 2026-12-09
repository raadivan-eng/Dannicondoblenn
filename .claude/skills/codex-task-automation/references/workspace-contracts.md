# Workspace and contracts

## Canonical directory ontology

```text
<base>/codex/tasks/<client-macro-task>/
  brief.md                  discovered facts, assumptions and unresolved questions
  architecture.md           graph, wait test, contracts, ownership and operating instructions
  manifest.json             root, client, task registry, versions, acceptance, schedule IDs
  validation.md             tests, real-data evidence and user acceptance
  shared/
    schemas/                stable records, entity IDs and artifact envelopes
    scripts/                reusable deterministic code and provider adapters
  skills/<client-task>/     canonical SKILL.md, scripts, references and evals per task
  tasks/<task>/
    contract.json           task outcome and input/output/authority contract
    schedule.json           exact proposed or verified Codex app specification
    state/                  cursors, idempotency receipts and lock/checkpoint metadata
    logs/                   bounded run history and lessons
    outputs/                task-owned artifacts, partitioned by business date/run ID
  data/                     shared source snapshots only when needed
  tests/                    fixtures, contract tests and end-to-end checks
```

This is the document ontology: client → macro-task → tasks; task → inputs, outputs, skill, schedule and evidence; run → source window, artifact version, receipts and verdict. Define actual business entities, stable identifiers and relationships in `shared/schemas/`; folders alone do not define an ontology. Avoid adding graph databases without a demonstrated requirement.

Use one owner for each mutable artifact. Consumers read producer output rather than copying it into competing sources of truth. Use immutable run artifacts plus an atomically replaced readiness pointer; envelope fields include task ID, schema version, source window, run ID, completed timestamp and success status. Consumer freshness checks use the source window, not merely a recent file timestamp. Maintain locks for overlapping instances and shared mutations.

For Git worktrees, the canonical mutable root must survive outside disposable worktrees, or use local execution with appropriate locks. Verify the scheduled sandbox can access it; request narrowly required access through supported settings when necessary. Do not assume a worktree copies untracked files or shares checkpoints.

## Skill discovery

Author each task skill under `skills/<client-task>/`. Register it using supported skill discovery with a relative symlink from the selected project's `.agents/skills/<client-task>` and a matching `.claude/skills/<client-task>` link for graph-engineering lane parity. Confirm actual Codex app discovery, including worktree execution. If symlinks are unsupported, use a controlled installation copy with recorded source/version and an explicit sync check; never silently allow two editable copies. Resolve conflicts before overwriting an existing skill. Refresh discovery as required by the actual app.

The external links are discovery pointers, not additional data locations. Runtime paths resolve from configured canonical root, never by guessing the harness lane. Shared code imports must work from any scheduled working directory.

## Task contract

Fill every relevant field in each task's `contract.json`:

```json
{
  "task_id": "draft-followups",
  "result": "One reviewable draft per eligible lead, with verified source facts",
  "purpose": "Maintain follow-up consistency without manual inbox triage",
  "skill_name": "acme-draft-followups",
  "inputs": [{"producer": "import-leads", "schema": "lead-v1", "freshness": "same business date"}],
  "outputs": [{"schema": "followup-draft-v1", "owner": "draft-followups"}],
  "allowed_actions": ["read_leads", "create_drafts"],
  "forbidden_actions": ["send_email"],
  "adapter": "discovered connector or maintained API adapter",
  "command": "exact tested command or connector sequence",
  "acceptance": ["No duplicate drafts", "All amounts match source records"],
  "budgets": {"max_items": 20, "timeout_seconds": 120, "max_retries": 2},
  "idempotency": "account + lead ID + followup stage",
  "failure_policy": "Log failed IDs; do not checkpoint failed items",
  "schedule": {"timezone": "America/Bogota", "human": "Weekdays at 09:00"}
}
```

Values are examples, not universal limits. Choose and justify budgets from real volume and integration limits. Keep credentials in secure stores; configuration records references only.

## Manifest and acceptance

The initializer's draft manifest records `version`, `client`, `macro_task`, `root`, `status`, and `tasks`. Extend each task with skill location/version, contract path, dependency IDs, schedule specification path, actual schedule ID/status, tested runtime, validation evidence and acceptance. Validate unique task/skill/schedule mappings and an acyclic inter-task dependency graph unless a bounded feedback cycle is intentional and documented.

Acceptance records include who confirmed, timestamp, the user's confirmation, evidence paths and the exact task/skill/config versions accepted. A material change invalidates affected acceptance. Keep app-owned metadata in the app; the manifest records IDs and verified settings, never pretends to replace app storage.
