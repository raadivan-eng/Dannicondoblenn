# Discovery

Ask only unresolved questions, in manageable batches. State reasonable defaults for reversible choices; obtain answers for decisions that change correctness, external effects or runtime viability. Track each item as answered, assumed, unresolved or not applicable. Do not treat this checklist as a substitute for domain discovery.

| Topic | Questions to resolve | Evidence to retain |
|---|---|---|
| Result and purpose | What outcome replaces today's work? Who benefits? What measurable criteria define success? | Result, purpose, acceptance rubric |
| Current process | Walk through a real example. What decisions, exceptions and manual fixes occur? What must stay human? | Current steps, representative input and expected output |
| Scope | Which clients/accounts, records, time windows, languages, exclusions and volumes? Backfill or new items only? | Source IDs, filters, boundaries |
| Rules | What calculations, ranking, formatting, tone, deduplication and business policies apply? Which fields are authoritative? | Domain rules with examples |
| Output | File, draft, email, Drive doc, Notion record or another destination? Who receives it? Required naming/schema? | Destination IDs, output contract |
| Authority | Read, create drafts, send, publish, update or delete? Which actions require review? May validation use a real test destination? | Explicit allowed actions and denied actions |
| Cadence | When does each responsibility run? IANA timezone? Weekends, holidays, cutoffs and daylight saving? Maximum tolerated lateness? | Per-task schedule and freshness limits |
| Dependencies | Which outputs feed other tasks? Can outputs be reused? What if a producer is late or fails? | Artifact schemas and readiness policy |
| Environment | Which OS, Codex app/project, runtime, dependencies, writable root and tools? Is the host/app available at run time? | Verified capabilities and unresolved gaps |
| Integrations | Which connected account is correct? Are plugin/MCP actions available unattended? API auth, rate limits, pagination, attachment/export limits? | Tool names, account IDs, secure auth references |
| Resilience | Empty input, duplicates, partial writes, expired auth, concurrent runs, retry limits? Where should failures appear? | Failure policies, budgets, notification destination |
| Storage | Existing client system or Downloads fallback? Retention, sensitive records, canonical entities and IDs? | Root, ontology, per-task ownership |
| Acceptance | Which real cases demonstrate correctness? Who confirms? How will they review outputs? | Real-data evidence and user confirmation |
| Maintenance | Who owns rules and credentials? How are tasks paused, repaired and decommissioned? | Owner and operating instructions |

Useful opening batch: “What result should happen automatically, what is one real example with a correct output, and which account or project should it use?” Follow with cadence/timezone and permitted actions once the workflow is clear.
