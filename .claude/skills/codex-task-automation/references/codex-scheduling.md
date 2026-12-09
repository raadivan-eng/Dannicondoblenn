---
checked_on: 2026-10-13
checked_against: Official OpenAI scheduled tasks and build skills documentation, desktop Codex surface
revision: 1
---

# Codex app scheduling

Sources: [scheduled tasks](https://learn.chatgpt.com/docs/automations?surface=app), [build skills](https://learn.chatgpt.com/docs/build-skills). Verify live docs and actual app controls before installation; labels and capabilities may differ by app version or workspace. This reference describes observed product behavior, not a private configuration API.

## Verified behavior

- Codex chats can create/update scheduled tasks; skills may also create/update them.
- Desktop project tasks run locally or in Git worktrees. Non-version-controlled projects run in their project directory. The computer and app need to remain available for local project tasks.
- Explicit `$skill-name` invocation is supported in scheduled prompts.
- Standalone tasks start a new chat each run; durable state therefore belongs in the canonical workspace.
- Custom schedules support RFC 5545 RRULEs. Do not assume Unix cron expressions are the native format.
- Scheduled tasks use runtime sandbox settings. Interactive approval or authentication must not be presumed available unattended.
- Skills/plugins can be used by scheduled tasks; confirm each needed operation is available in the target runtime.

## Install procedure

1. Discover exposed Codex task-management controls and their actual schemas. List existing schedules where supported. Match by stable app ID and client/task identity, not just a similar title.
2. Prepare a separate specification for each task: name, task ID, explicit skill prompt, project/cwd, local/worktree choice, recurrence in the supported schema, IANA timezone, model/effort if specified, output destination and initial status. Separate cadence fields from the execution prompt.
3. Validate cadence interpretation and show the next few intended run times in the client's timezone. Confirm handling of daylight saving, missed runs and overlap from supported behavior; unknown semantics require a stated policy, not a promise of catch-up execution.
4. After recorded real-data acceptance, create/update through the exposed supported control. Keep already-paused tasks paused unless authorized to resume. Do not change unrelated tasks.
5. Read back settings and capture actual app IDs. Inspect a supported test/first run and its outputs; record whether runtime execution is verified or still pending.

Do not assume a particular tool such as `automations.create` exists. Tools for ChatGPT Space, Sites, Notion agents or OS cron are different schedulers. Never fall back to those, edit undocumented app files/databases, or invent TOML fields.

If supported programmatic controls are absent, save exact specifications and provide concise instructions for creating them in the app's current scheduling view. Use `ready-to-install` only after tests pass and real-data acceptance is recorded; otherwise preserve `draft`, `blocked` or `awaiting-acceptance`. Explain that these are plans and no live schedule was created. After the user installs accepted specifications, verify app IDs/settings and execution through available evidence.

## Durable execution prompt template

```text
Use $<client-task-skill> for task <task-id>.
Canonical root: <absolute-root>. Contract: tasks/<task-id>/contract.json.
Perform only this task's accepted outcome using the maintained scripts/tools.
Check required inputs, source windows and checkpoints before processing.
Respect the contract's authority and budgets; do not generate replacement code.
If input is missing/stale, credentials fail, or schemas change, stop with a repair report.
Record results and failures in this task's state/logs; report evidence paths and next action.
```

Supply real values and validate skill discovery from the actual project. Never schedule a prompt that asks to interview the user, create skills or complete all sibling tasks. Each recurring task owns its result and schedule; internal helper steps are code.
