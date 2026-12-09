# Build validation

## Goal and graph

Create an interactive Codex app setup skill that produces separate, tested task skills and schedules sharing a durable macro-task ontology. This build creates the setup skill only; it does not configure a client.

```mermaid
flowchart TD
  D[Discover result and capabilities] --> G[Graph-engineering: split and contract]
  G --> W[Canonical workspace]
  W --> B[Build per-task skills and reusable code]
  B --> T[Tests and real-data samples]
  T --> U{User accepts concrete outputs?}
  U -->|Specific corrections, max 3 per cycle| B
  U -->|Yes| A[Final graph-engineering audit]
  A --> C{Codex controls available?}
  C -->|Yes| I[Install separate schedules and verify]
  C -->|No| P[Ready-to-install specs, installation pending]
```

Discovery → design, design → workspace, build → tests, tests → acceptance and acceptance → activation are real dependencies. Tasks inside the build may be independent, but only after their schemas and file ownership are defined. Schedule offsets are not readiness guarantees. The user evaluates business correctness; deterministic checks evaluate mechanics. Repair loops stop after three attempts or unchanged feedback, preserving unresolved defects.

## Evidence

- Eight behavioral scenarios were written before the skill: task separation, discovery, acceptance, connector/runtime availability, missing scheduler controls, worktree state, setup-only scope and client isolation.
- Initial pre-build lint reported the expected missing skill directory; post-build lint reports zero errors and zero warnings.
- Repository lane parity reports zero errors and zero warnings; canonical source is in `.agents/skills`, with a relative `.claude/skills` symlink.
- Skill-creator quick validation passed.
- The initializer was executed in a temporary directory. Checks passed for the three-task layout, paths containing spaces, reruns preserving edits, conflicting client/task rejection, invalid CLI names and symlink escape rejection. It creates no execution skills or live schedules.
- A fresh agent applied the skill to an Acme workflow with daily lead import, daily follow-up drafts and a weekly pipeline report, using worktrees and lacking scheduler controls. It selected three tasks, durable shared storage, pending acceptance and no fabricated schedules. It independently reran the initializer and lint successfully.
- The reviewer found ambiguity in the missing-controls fallback: a reference could imply ready-to-install before acceptance. Both entrypoint and reference now explicitly preserve draft/blocked/awaiting-acceptance until the testing and user acceptance gates pass.

## Coverage limits

This is a local skill build and isolated forward-test, not client deployment. No real client data, connected service writes or native scheduler installation were performed. The eight scenarios are reusable evaluation cases, not a claim that eight live integrations were executed. No empirical routing sweep, no-skill baseline or cross-model matrix was run. Those checks remain necessary where relevant when shipping generated client skills. The skill requires actual runtime and real-data validation before activating them.
