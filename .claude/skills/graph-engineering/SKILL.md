---
name: graph-engineering
description: Designs and audits AI workflows as graphs of dependent, parallel, routed and repeating steps, and reviews Agent Skills against Anthropic's skill authoring best practices with a bundled linter. Use when writing, reviewing, improving, linting or "10x-ing" a skill or SKILL.md; when a workflow, automation or agent pipeline is slow, brittle or hand-fixed; when parallelizing steps or delegating to subagents; when designing orchestrators, multi-agent systems, verification loops, or scheduled/recurring runs (/loop, /schedule, cron); or when modeling a knowledge graph. Also covers progressive disclosure, skill descriptions, evals, keeping every skill identical across the .claude/skills and .agents/skills or .codex/skills lanes, and optional SkillOpt evaluation for skills with measurable outcomes.
---

# Graph Engineering

Every workflow is a graph: **nodes** (also called steps) are units of work (an LLM call, a script, a human check), **edges** mean "this node needs that node's output". A skill, an automation and a team of agents are all graphs. Most get built by accident as a straight line, and that costs wall-clock time, tokens and reliability.

Graph engineering means drawing the graph, questioning every edge, and choosing the right shape for each part. Prompts still matter, but they live inside nodes; the structure around them decides how fast, cheap and reliable the whole is.

Terms used throughout: **node**, **edge**, **evaluator** (whatever judges an output: a script, a test, a rubric agent, the user). The references also call the evaluator a critic, reviewer, verifier or validator; same thing.

## Pick the mode

Route from the request. Ask the user only when it is genuinely ambiguous.

| Mode | When | Go to |
|---|---|---|
| **Audit / Design** | An existing workflow (skill, script, n8n/Zapier flow, agent code, a described process), or a goal with no workflow yet | Core method, starting from what exists or from a naive chain |
| **Skill** | The target is an Agent Skill: write, review, improve, lint, mirror across harness lanes, or make it trigger better | Core method including step 7, with `references/skill-authoring.md` |
| **Multi-agent** | An agent system: orchestrator, sub-agents, delegation, tools, shared state (ADK, Agent SDK, LangGraph, CrewAI, Claude Code subagents) | Core method, then `references/multi-agent-design.md` |
| **Loop** | Something that runs by itself (schedule, interval, until a goal is met), or a loop orchestrator skill | Core method, then `references/loops.md` |
| **Knowledge graph** | Data as nodes + relationships, graph schemas, Cypher, structured data + documents for retrieval | `references/knowledge-graphs.md` |

Modes combine: a skill that runs on a schedule is Skill + Loop. Working inside a SymphonAI TAC (a repo with platform-managed `symphonai-*` skills)? Also read `references/symphonai-tac.md`.

## The four shapes

Real workflows combine several.

**Chain** (A → B → C). Each node waits for the one before. Easiest to build and debug; slow (time = sum of nodes) and brittle (one failure stops everything). Every workflow should *start* as a chain to learn what the nodes are, and shouldn't *stay* one by default.

**Diamond / fan-out** (A → {B, C, D} → E). Independent nodes run at once, then a join combines them: research across sources, multi-angle reviews, variants, N files. Wall-clock drops to roughly the slowest branch.

**Branch / router** (A → B *or* C *or* D). One entry node sends the input down exactly one path. This is skill routing: one skill, several workflows, picked by context.

**Loop / critic** (A → evaluate → pass? done : feedback → A). A producer works, an independent evaluator judges against a real standard, failures go back with specific feedback. The loop is only as good as its evaluator.

Loops come at two levels and nest. The **inner loop** revises one output until it passes a check. The **outer loop** reruns the whole workflow on a trigger until a goal in the world is met; it needs a trigger, proven execution skills, a goal paired with its verification, and memory between runs. Run the four-condition test in `references/loops.md` before building one.

Implementation patterns and failure modes per shape: `references/shapes.md`.

## Core method

Copy this checklist and tick it off. For small workflows it is a few minutes of thought; don't turn it into ceremony.

```
Graph engineering progress:
- [ ] 1. Define done
- [ ] 2. List nodes as contracts
- [ ] 3. Draw edges, run the wait test
- [ ] 4. Choose shapes
- [ ] 5. Risk pass
- [ ] 6. Map to the user's environment
- [ ] 7. Skill quality pass (Skill mode only)
- [ ] 8. Empirical test (recurring skills with measurable outcomes only)
```

### 1. Define done
One sentence: what artifact exists at the end, and how to tell a good one from a bad one. If "good" can't be stated, no loop can be built later, so pin it down now.

### 2. List nodes as contracts
For each node: what it **consumes**, what it **produces**, and **who runs it** (LLM, deterministic code, or human). This is the step people skip, and everything after depends on it.

Push anything deterministic out of LLM nodes into code. Agents are slow, nondeterministic and cost tokens each call; a script that formats, validates, counts or moves files is none of those. A strong pattern: the LLM node produces a *plan* (a schema, a file list, a `changes.json`), a script validates it, and a deterministic tool executes it.

### 3. Draw the edges and run the wait test
For every edge ask:

> **Does this node actually need the output of the one before it?**

- **Yes** → keep the edge; sequential is correct.
- **No** → the edge is fake: the node waits for something it doesn't use. Remove it; both can run in parallel.

Sequencing is usually an artifact of how instructions get written (numbered lists), not of the work. Be suspicious of every "then".

Check the opposite too: nodes drawn as parallel that secretly share state (both write one file, one needs a decision the other makes). False independence fails quietly, which is worse than a slow chain.

### 4. Choose shapes
- Independent nodes with a shared consumer → **diamond**.
- One entry node, several distinct kinds of request → **branch**.
- An output that something other than its producer can check → inner **loop**.
- A task that repeats, has a checkable definition of done, and whose steps already work as skills → candidate outer **loop**; run the four-condition test first.
- Everything else → **chain**. Sequential is not a bug when the dependency is real.

### 5. Risk pass
Check each shape for its known failure (see "What to avoid"). A faster graph that fails silently is not an improvement.

### 6. Map to the user's environment
Translate the graph into what they will build: SKILL.md structure, parallel Agent tool calls, a script, framework code (ADK `SequentialAgent`/`ParallelAgent`/`LoopAgent`, LangGraph nodes), an n8n flow. Concrete beats abstract; see `references/shapes.md` → "Implementation in Claude Code" and `references/multi-agent-design.md`.

Reference files that copy an outside system (a provider console, API rules, prices, a third-party UI, an external doc) carry a `checked_on` / `checked_against` / `revision` frontmatter stamp, and the node that reads them runs a drift check. Convention and rules: `references/staleness-stamps.md`.

### 7. Skill quality pass (Skill mode)
A skill is a graph whose routing edge is its `description`, whose reference files are lazy nodes and whose scripts are deterministic nodes. For a skill, steps 1–6 can be a short paragraph each; the wait test covers the skill's *workflow* steps, while file-load edges (SKILL.md → references) are the linter's job.

**Scale rigor to stakes.** Irreversible or outside-system writes (invoices, deploys, sends), shared or shipped skills, and skills that run often get the full pass: evals before edits, a trigger test when a neighbouring skill overlaps, and the fresh-agent test on every model it runs on. A small personal skill gets the light pass: lint at 0 errors, a description check, a quick graph read, and at most one smoke-test eval; name anything skipped and why in one line of the report. When unsure, pick the fuller pass. (Local deviation: the source page applies its testing checklist to every skill.) Lanes and the hard rules (frontmatter limits, third-person description, the 500-line budget, one-level references, forward slashes) apply at every level.

1. **Lint first**, before or alongside steps 1–6; it depends on nothing they produce. Execute it, don't read it into context: `uv run <this skill's base directory>/scripts/lint_skill.py <target-skill-dir>` (`python3` also works, stdlib only). It checks frontmatter limits, third-person description with a "when", body under 500 lines, broken or orphaned file links, two-level-deep references, missing tables of contents, backslash paths, time-sensitive wording, stale stamps, eval count and lane parity.
2. **Judgment review** after the graph pass, which decides what is branch-only: work through `references/skill-authoring.md` (conciseness, degrees of freedom, terminology, examples, templates, scripts, triggering).
3. **Evals before edits.** Write or extend at least three evals that capture the failures found; they are the evaluator for step 4.
4. **Edit, then re-lint** until it reports 0 errors and every warning is fixed or justified in the report. Max 3 rounds; at the cap, report what remains instead of looping. In a dry run (no edits allowed), label the "after" result as predicted.
5. **Lanes.** Every skill lives in `.claude/skills/<name>` (Claude Code) *and* in `.agents/skills/<name>` or `.codex/skills/<name>` (Codex and other agent harnesses) under the same base, with identical content. Prefer one real folder plus a relative symlink (`ln -s ../../.claude/skills/<name> .agents/skills/<name>`) so the copies cannot drift; if a harness needs real files, copy the whole folder in the same change as every edit. Because the copies are identical, a skill never hardcodes its own lane path (`~/.claude/skills/<name>/scripts/<file>`): it refers to bundled files relative to its own folder (`scripts/<file>` from the skill's base directory) and to other skills by name. The linter warns on hardcoded lane paths. After creating or editing any skill, run `uv run <this skill's base directory>/scripts/lint_skill.py --lanes <base>` (the repo root, or `~` for personal skills) and fix every error. When two copies differ, the linter names the most recently edited one; confirm with the user before overwriting the other, since it may hold changes of its own.
6. **Independent test, when stakes justify it.** A fresh agent (Claude B) uses the skill on a real task, on each model it will run on. Do it for skills that write to outside systems, shared or shipped skills, and large rewrites; skip it for a small personal skill or a wording fix, and say in the report that it was skipped. The author grading their own edit is a self-grading evaluator, which is acceptable only where a mistake is cheap to notice and undo. (Local deviation: the source page lists this test for every skill.)

### 8. Empirical test (recurring skills with measurable outcomes)
For a skill used on repeatable tasks, establish a baseline and check a revision on tasks it didn't see. Fix graph structure first: SkillOpt can propose bounded text edits, but its score doesn't prove dependencies, authority or tool behavior are correct. Use it only with enough representative tasks and an independent scoring rule; keep the candidate separate from the live skill, treat contract checks as hard gates, and review the diff before adopting. Details: `references/skillopt.md`. One-off designs don't need this.

## What to avoid

| Shape | Failure | Guard |
|---|---|---|
| Chain | Slow; one broken node kills the run | Start here, then apply the wait test. Checkpoint outputs to disk so a rerun resumes instead of restarting. |
| Diamond | **False independence**: branches that needed each other's context duplicate or miss it. **Silent failure**: one branch dies and the join merges the rest. | Run the wait test honestly. Give each branch a self-contained brief (subagents don't see each other or the parent conversation). The join verifies every branch returned a valid result and reports any that didn't. |
| Branch | **Over-engineering**: one mega-skill routing to everything. | Keep it to about five branches; past that, split into separate skills. Each branch must be meaningfully different work, not a parameter tweak. |
| Loop | **Infinite loop**: the evaluator never says yes. **Weak evaluator**: the producer grades itself. | Always cap iterations (3 by default; 5 for cheap ones) and state what happens at the cap: return the best attempt plus unresolved feedback. Use an independent evaluator. Stop early when feedback stops changing. |
| Outer loop | **Amnesia**: each run repeats old mistakes. **Unattended burn**. **Unproven steps** multiplied. | Read `lessons.md` / `run-log.md` at the start of each run, write at the end. Start in training mode (approve each step) until a few good runs. Loop only skills proven by hand. Add human checkpoints at decisions that steer everything after. |
| Skill | **Never triggers or mis-triggers**: vague, first-person description. **Bloat**: SKILL.md carries content most runs never use. **Lost nodes**: references linked two deep or not at all. **Lane drift**: the Claude and Codex/agents copies diverge, or one is missing. | Third-person description with "Use when…" and real trigger terms. Move branch-only content to references linked directly from SKILL.md. Symlink one lane to the other. Run `scripts/lint_skill.py`, plus `--lanes <base>` after every skill change. |

## Output format

Default structure for Audit / Design, Skill and Multi-agent modes. Adapt it: a three-node flow doesn't need every section.

```markdown
## Goal
<one sentence: the artifact and what "good" means>

## Current graph            (for Design, show the naive chain)
<mermaid flowchart>

## Wait test
| Edge | Needs the output? | Verdict |
|---|---|---|
| research-youtube → research-google | No, different source | Fake edge, parallelize |
| research → write-report | Yes, report uses both | Keep |

## Proposed graph
<mermaid flowchart marking shapes: parallel groups, router, loop with its cap>

## Changes and why
1. <change> — <what it buys: time, tokens, reliability> — <risk and guard>

## Skill quality              (Skill mode)
<linter result before → after; judgment findings by checklist area; evals added>

## Implementation
<concrete edits: SKILL.md structure, agent definitions, code, scripts to extract, stamps for references that copy an outside system>

## Risks checked
- Diamond: <independence verified? join validates branches?>
- Branch: <n branches, justified?>
- Loop: <evaluator, max iterations, behavior at the cap>
- Outer loop (if any): <trigger, memory files, training mode, checkpoints>
- Staleness: <references copying an outside system: stamped? drift check in the consuming node?>
- Lanes (Skill mode): <present in .claude/skills and .agents/ or .codex/skills, identical? `--lanes` result>
```

Use Mermaid `flowchart LR` or `TD`. For a polished visual, hand off to a diagram skill if one is available.

Be honest when the existing graph is already right. "This is a chain and it should be; every node depends on the last" is a valid finding. Don't add shapes to look thorough.

## Worked examples

**Workflow.** "My weekly report skill researches YouTube, then Google, then writes the report, reviews it, and sends it. Takes forever."
- Wait test: Google research doesn't need YouTube results → fake edge. Write needs both → keep. Review needs the draft → keep. Send needs approval → keep.
- Shapes: diamond for the two research nodes (≈2× faster there). Review becomes a loop: separate reviewer with a rubric, max 2 revisions, then send the best version with notes.
- Risks: each researcher gets a self-contained brief (topic, date range, output format); the writer checks both research files exist and are non-empty.
- Implementation: launch both research subagents in one message, each writing `research/<source>.md`; the writer reads both.

**Skill.** "Review my god-seo skill against the best practices."
- Linter: its `templates.md` reference is 154 lines with no `## Contents`; its `checklist.md` reference says `since August 2023` (time-sensitive); no evals file.
- Judgment: description is third person with strong triggers (keep); check whether audit-script steps are low-freedom where they must be exact.
- Changes: add a contents list, restate the dated rule as the current method (or stamp the file), write three evals from real audit requests, re-run the linter to 0 errors.

## Reference files

All are linked from here (one level deep); read only what the current mode needs. Files that copy an outside system carry a `checked_on` stamp; when one is about six months old or the live source has new headings, trust the live source and say which rows look stale.

- `references/shapes.md` — each shape in depth, combined shapes, implementation in Claude Code, audit prompts.
- `references/skill-authoring.md` — Anthropic's skill authoring best practices mapped onto the graph method: discovery, progressive disclosure, degrees of freedom, writing patterns, scripts, evals, the review checklist. Read in Skill mode. Stamped.
- `references/multi-agent-design.md` — hierarchy, description vs instruction, delegation vs agent-as-tool, shared state, plan-then-execute, human checkpoints. Read in Multi-agent mode.
- `references/loops.md` — inner vs outer loops, the four-condition test, the four building blocks, review skills as verifiers, training mode, an orchestrator template. Read in Loop mode or whenever a design includes a loop.
- `references/knowledge-graphs.md` — nodes/relationships, Cypher, domain/lexical/subject graphs, agentic schema design. Read in Knowledge graph mode.
- `references/staleness-stamps.md` — the `checked_on` stamp convention and drift check. Read when a skill copies an outside system.
- `references/symphonai-tac.md` — skill ownership, sync, and platform seams in a SymphonAI TAC. Read when working in one.
- `references/skillopt.md` — optional, validation-gated SkillOpt workflow. Read when asked to optimize a skill empirically.
- `scripts/lint_skill.py` — execute, don't read: mechanical best-practice checks for any skill directory.
