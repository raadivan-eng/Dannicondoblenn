# The Four Shapes in Depth

## Contents
1. Chain
2. Diamond / fan-out
3. Branch / router
4. Loop / critic
5. Combining shapes
6. Implementation in Claude Code
7. Audit prompts

---

## 1. Chain

```mermaid
flowchart LR
  A[Step 1] --> B[Step 2] --> C[Step 3] --> D[Step 4]
```

**Use when** every step truly consumes the previous step's output: parse → transform → validate → publish. Also use it as the first version of any new workflow, because it's the easiest shape to observe and debug.

**Costs:** latency is the sum of all steps; one failure halts everything downstream; a late failure throws away all the earlier work.

**Improve without changing shape:**
- Persist each step's output to a file so a failure at step 4 can resume from step 3's artifact instead of rerunning from scratch.
- Put the cheapest, most-likely-to-fail checks first (fail fast).
- Move deterministic steps into scripts.

## 2. Diamond / fan-out

```mermaid
flowchart LR
  A[Split / brief] --> B1[Worker 1]
  A --> B2[Worker 2]
  A --> B3[Worker 3]
  B1 --> J[Join + validate]
  B2 --> J
  B3 --> J
```

**Use when** several steps share an input or a consumer but don't need each other: research across sources, multi-angle code review (security, performance, correctness, tests), one page/slide/file per worker, generating N variants to compare, running evals with and without a change.

**Don't use when:**
- Workers need each other's decisions (a consistent naming scheme, a shared outline). Decide those first in the split node and pass them down, or keep it a chain.
- The work is tiny. Spawning a subagent has overhead (context setup, a fresh prompt); three 10-second tasks are not worth parallelizing.
- A single failure would ruin the result and you can't detect it.

**Design rules:**
- **Split node writes the briefs.** Each worker starts with zero context. Its brief must contain everything: the goal, the shared decisions, the constraints, the exact output format and location. If you'd have to explain it again when the worker asks, it belongs in the brief.
- **Shared decisions go upstream.** Style, schema, terminology, file naming: decide once before the fan-out.
- **Structured outputs.** Ask each worker for the same shape (a file at a known path, a JSON object, a fixed markdown template). The join can then check completeness mechanically.
- **Join validates before merging.** Count results, check each exists and is non-empty, check for error markers. Report missing branches explicitly instead of producing a quietly partial result.
- **Group work per worker sensibly.** One item per worker for a handful; batches of 2–3 per worker for larger sets to keep overhead down.

## 3. Branch / router

```mermaid
flowchart LR
  I[Input] --> R{Router}
  R -->|audit| A[Audit path]
  R -->|create| B[Create path]
  R -->|fix| C[Fix path]
```

**Use when** one entry point receives meaningfully different kinds of requests. Example: an "improve system" skill that routes to (a) improve a skill from this conversation, (b) audit the whole setup, (c) mine conversation history for new skill ideas.

**Don't use when:**
- The branches differ only by a parameter. That's one path with a variable.
- You're past ~5 branches. Ask whether the router is secretly several skills. Separate skills get separate descriptions, which makes triggering more precise.

**Design rules:**
- Put the routing table near the top of the SKILL.md: condition → path → where the details live.
- Keep each path's detailed instructions in its own reference file, so only the chosen path gets loaded.
- Routing criteria should be observable from the request (file types present, verbs used, whether something already exists), not vibes.
- Define a default path for ambiguous input, or say when to ask one clarifying question.

Note that a skill's frontmatter `description` is itself a router: it's what decides whether the skill loads at all. Across many skills, the descriptions form a branch graph at the system level.

## 4. Loop / critic

```mermaid
flowchart LR
  P[Produce] --> E{Evaluate}
  E -->|pass| D[Done]
  E -->|fail + feedback| P
  E -->|cap reached| X[Return best + open issues]
```

**Use when** you can check the output with something other than the producer's own opinion:
- **Objective:** tests pass, build succeeds, linter clean, schema validates, screenshot has no overflow, word count in range.
- **Rubric-based:** a separate reviewer agent with explicit criteria (anti-slop checklist, brand rules, a proposal checklist). A proposer/critic agent pair designing a schema is the same thing.
- **Human:** the user reviews and gives feedback. Slowest evaluator, but the most trustworthy for taste.

**The evaluator is the whole game.** A loop where the producer asks itself "is this good?" mostly returns yes. Make the evaluator independent (different agent, different prompt, or code), give it concrete criteria, and have it return actionable feedback, not just a score.

**Mandatory guards:**
- **Max iterations.** Default 3. Cheap mechanical fixes can go to 5. Never unbounded.
- **Behavior at the cap.** Return the best attempt so far, plus the feedback that's still unresolved, and say so plainly.
- **Stall detection.** If the feedback is the same two rounds in a row, stop; more rounds won't help, a human needs to look.
- **Budget awareness.** For expensive loops (long agents, image generation), mention the cost per iteration so the user can set the cap.

This section covers the inner loop (revising one output). For outer loops that rerun a whole workflow on a trigger, with memory between runs and training mode, see `references/loops.md`.

## 5. Combining shapes

Real systems nest shapes. Common combinations:

- **Router → per-path chains.** The standard multi-mode skill.
- **Chain with a diamond in the middle.** Plan → fan-out workers → join → publish. Most "generate a deck/doc with N pages" jobs.
- **Diamond of loops.** Each worker loops on its own output against a check (e.g., each page rendered and checked for overflow), then the join assembles.
- **Loop around a diamond.** A reviewer checks the joined result and sends specific items back to specific workers. Cap it.
- **Plan-then-execute.** LLM nodes reason and produce a plan artifact; a deterministic tool executes it. Example: agents propose a *graph construction plan* and a *knowledge extraction plan*; a single tool then builds the graph from those plans.

Keep the top-level picture simple enough to draw on one screen. If you can't, the system probably wants splitting.

## 6. Implementation in Claude Code

| Shape | How to build it |
|---|---|
| Chain | Numbered steps in a SKILL.md. Each step writes its artifact to disk so reruns can resume. |
| Diamond | Launch several subagents (Agent tool) **in a single message** so they run concurrently. Each gets a self-contained prompt with the output path. The join step reads the files and checks all exist. For large or deterministic fan-outs, a script (`xargs -P`, `asyncio.gather`) is cheaper than agents. |
| Branch | Routing table at the top of SKILL.md; per-path details in `references/<path>.md`. Or split into separate skills with sharp descriptions when there are more than ~5 paths. |
| Loop | Producer step, then an evaluation step that runs a script/test or spawns a reviewer subagent with a rubric. State the iteration cap and cap behavior in the skill text itself, so it survives into every run. |
| Large orchestrations | A Workflow script (`parallel`, `pipeline`, `agent`) gives deterministic fan-out and verification, but it can spawn many agents and cost a lot. Use it only when the user explicitly asks for workflow/multi-agent orchestration. |

**Reference files that copy an outside system** (a Provider's console, an API's rules, a UI's menu names) carry frontmatter with `checked_on`, `checked_against` and `revision`, and the branch or verify node that reads them runs a drift check. The full convention is in `references/staleness-stamps.md`.

Other environments: n8n/Make/Zapier have native parallel branches, switch/router nodes, and loop nodes with max-iteration settings. In code, use `asyncio.gather` / `Promise.all` for diamonds, a dispatch dict for branches, a bounded `for` loop for critics. Agent frameworks: see `references/multi-agent-design.md`.

## 7. Audit prompts

Hand these to the user when they want to run an audit themselves, or run them yourself against their files.

**Wait-test audit**
> Map every skill, script, and automation in this project as a graph of steps. For each step, list what it consumes and produces. Then, for every sequential edge, answer: does this step actually need the previous step's output? Flag every edge that fails and propose which steps can run in parallel, noting any shared state that would make parallelizing unsafe.

**Diamond audit**
> Find workflows where independent steps run one after another (research across sources, reviews from different angles, per-file or per-page generation). For each, propose a fan-out: what the split step decides upfront, what each worker's brief contains, and how the join verifies every branch returned.

**Branch audit**
> List every skill and what triggers it. Identify skills that overlap and could become paths of one routed skill, and any skill with more than five internal paths that should be split. For each proposal, write the routing table.

**Loop audit**
> Find every loop, retry, or review-and-revise cycle. For each, report: what the evaluator is, whether it's independent of the producer, the max iteration count, and what happens at the cap. Flag any loop with no cap or a self-grading evaluator, and propose a fix.
