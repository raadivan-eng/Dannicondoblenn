# Loop Engineering

Read this when the user wants to build, audit, or automate a loop: "run this every morning", "keep going until X is done", "automate this so I don't have to prompt it", `/loop`, `/schedule`, an orchestrator skill, or any review-and-revise cycle that runs without them.

Loop engineering is the sub-discipline of graph engineering that deals with the loop shape. The shift it asks for: stop prompting the agent by hand 100 times and instead design the loop that prompts the agent.

## Contents
1. Two kinds of loop
2. The four-condition test (should this be a loop?)
3. The four building blocks
4. Turning abstract goals into verifiable ones
5. Memory between runs
6. Training mode
7. Human checkpoints for fuzzy goals
8. Orchestrator skill template
9. Audit prompt

---

## 1. Two kinds of loop

They nest, and they fail differently, so name which one you're designing.

| | Inner loop (critic loop) | Outer loop (goal loop) |
|---|---|---|
| What repeats | Produce → evaluate → revise on **one output** | A whole run of the workflow, again and again, until a **goal in the world** is met or on a cadence |
| Example | Draft a proposal until the anti-slop reviewer approves | Every morning, draft replies to all unread emails; every hour, check the deploy until it's live |
| Started by | The step before it | A trigger: `/loop`, `/schedule`, a cron, a command |
| Main risk | Infinite revisions, self-grading evaluator | Silent token burn across many runs; repeating the same mistake every run |
| Key guards | Max iterations, independent evaluator, stall detection | Four-condition test, per-run budget, memory file, training mode |

Most real loops are an outer loop whose body contains one or more inner loops.

## 2. The four-condition test

Before building a loop, all four must be yes. If any is no, use a plain prompt or a skill the user runs by hand.

1. **Does the task repeat?** One-time task → just prompt it. A loop is infrastructure; it only pays off across many runs (outer loop) or many revisions (inner loop).
2. **Is there a clear definition of done?** The loop needs to know when to stop. "Better emails" isn't done; "every unread email from a client has a draft that passed the voice and fact checks" is.
3. **Can you afford the waste?** Loops re-prompt themselves and will spend tokens on dead ends. If the user is often near their limits, loop less, cap harder, or run on a slower cadence.
4. **Does the loop have the tools to act and to verify?** A loop that deploys a site must also be able to fetch the live URL and measure it. If verification needs a tool it doesn't have, the loop can't know it's done, and it will either stop too early or never stop.

When ranking candidates across a workspace, score each task on the four conditions and start with the one that passes all four and is smallest.

## 3. The four building blocks

Every loop has these. When auditing a loop, check each one exists and is explicit.

**1. Trigger** — what starts the run.
- `/loop <interval> <prompt>`: runs on an interval in the local session. Simple, but stops when the machine or session closes. Good for watching something during a work session.
- `/schedule`: runs in the cloud on a cron (e.g. 8:00 every weekday). Survives the laptop closing. Good for daily/weekly jobs.
- **Loop orchestrator skill**: one skill (`/check-weather-loop`, `/draft-emails-loop`) that holds the goal, the steps, the verification, the caps, and the memory location. The user types one command; the skill can itself be put on `/loop` or `/schedule`. This is the most maintainable form, because the loop's definition lives in one versioned file.

**2. Execution skills** — the nodes that do the work.
The orchestrator calls specialized skills, one job each (`/analyze-workout`, `/email-voice`, `/fact-check`). This is the most important block. The skills carry the user's preferences: a weather loop without an `/analyze-workout` skill says "it's raining, cancel the run"; with one that records "I love running in the rain" it says the opposite.

**Skill-driven loop development:** don't build a loop on steps that aren't already battle-tested as skills the user runs by hand. A loop multiplies whatever its steps do, including their mistakes. Prove the skill manually first, then loop it.

**3. Goal + verification** — always as a pair.
The goal says what done looks like; the verification is the rule that confirms it. A goal you can't verify isn't a loop goal. See section 4.

**4. Output + memory**
The output is obvious (a document, a code change, drafts, a message). Memory is what most loops forget: see section 5.

## 4. Turning abstract goals into verifiable ones

**Technical goals** are usually directly checkable. Goal: "launch the site on this domain, loading in under 2s." Verification: fetch the domain, confirm the expected content is present, measure load time, and get an approved verdict from a code-review step.

**Non-technical goals** need a bridge from abstract to checkable. The bridge is a review skill that ends with a verdict.

- Take an existing skill that encodes a standard (voice, anti-slop, brand rules, fact-checking, proposal style).
- Add a verification mode: it reviews a given output and ends with a fixed, parseable verdict, e.g. `VERDICT: APPROVED` / `VERDICT: REJECTED` plus a numbered list of specific fixes, or a 1–10 score with a pass threshold.
- The loop's verification becomes: every item has an output **and** every relevant review skill returned APPROVED.

Example: `/draft-emails-loop`. Goal: every unread email needing a reply has a draft. Verification: each draft approved by `/email-review`, `/writing-voice`, and `/fact-check`.

Make the verifier independent of the producer: a separate subagent with only the rubric and the output (not the producer's reasoning), a script, or a different model. A producer grading its own work mostly approves itself.

Prefer scripts for anything mechanical (length, banned words, required sections, links resolve, file exists) and reserve LLM reviewers for judgment.

## 5. Memory between runs

Every run starts from zero unless the loop writes down what happened. No memory means no improvement: the loop hits the same issue every run and pays for it every time. The agent forgets; the repo doesn't.

Keep it simple — markdown files next to the orchestrator skill or in the project:

- **`run-log.md`** — append one entry per run: date, what triggered it, items processed, verdicts, iterations used, caps hit, failures, tokens/time if known. Keep it short; trim or archive old entries so reading it stays cheap.
- **`lessons.md`** — durable learnings the next run should apply: "client X's emails are always in Spanish", "the staging URL needs 30s after deploy before checking", "reviewer rejects drafts over 150 words". The orchestrator reads this at the start of every run and appends when a run discovers something new.

Rules: read memory at the start of the run, write at the end (and on failure). A lesson that keeps getting re-learned should graduate into the execution skill itself.

## 6. Training mode

For the first few runs of a new loop, pause for user approval at every step: show what the loop is about to do and what it will cost, then wait. Something like: "Quick check before I burn the tokens: I'm about to draft 14 replies using /email-voice. Proceed?"

Why: it proves the loop does what the user intended before it runs unattended, and it teaches the user how the loop behaves. Once a few runs look right, switch training mode off. Implement it as a flag at the top of the orchestrator skill (`training_mode: true`) so turning it off is a one-line change, and have the run log record which mode each run used.

A loop that is about to go unattended on `/schedule` should have passed at least a couple of runs in training mode first.

## 7. Human checkpoints for fuzzy goals

The less quantifiable the goal, the smaller the loops should be, with human checkpoints at the decisions that steer everything after them.

Treat the agent like an intern. "Plan the corporate party" could go anywhere. The decisions that shape the rest (date, venue, theme) are where a wrong pick ruins everything downstream. Those are the checkpoints. Everything between them can loop freely.

To find checkpoints: ask "if the loop picks wrong here, is the rest of the run wasted?" If yes, checkpoint. If a wrong pick is cheap to redo, let the loop run. Each checkpoint you skip lets the loop drift further on fuzzy tasks.

## 8. Orchestrator skill template

```markdown
---
name: <task>-loop
description: <what it achieves and when to run it>
---

# <Task> Loop

## Settings
- training_mode: true        # pause for approval at each step; set false once trusted
- max_iterations_per_item: 3
- max_items_per_run: 20
- memory: ./loop-memory/<task>/  (run-log.md, lessons.md)

## Goal
<one sentence; what done looks like for this run>

## Verification
<the rule that confirms done: which checks/review skills must return APPROVED, which scripts must pass>

## Steps
1. Read lessons.md and the last few run-log.md entries.
2. Gather work items (<source>). If none, log "nothing to do" and stop.
3. For each item (in parallel if items are independent):
   a. Run /<execution-skill>.
   b. Verify with /<review-skill> (separate subagent) and <script>.
   c. If rejected, revise with the specific feedback. Stop at max_iterations_per_item or if the feedback repeats; mark the item "needs human".
   d. In training mode, show the result and wait for approval before the next item.
4. Deliver outputs to <destination>.
5. Append to run-log.md; add any new lessons to lessons.md.
6. Report: done items, items needing human attention (with the unresolved feedback), caps hit.
```

Trigger it by hand while in training mode; later wrap it with `/loop` or `/schedule`.

## 9. Audit prompt

> Look at my skills, scripts, and recent session history. List the tasks I repeat. For each, score the four loop conditions (repeats? clear definition of done? affordable to run wastefully? has the tools to act and verify?) and name the existing skills it would call. Rank the candidates, starting with the smallest one that passes all four. For the top candidate, draft the orchestrator skill with trigger, goal and verification pair, iteration caps, memory files, and training mode on.

For existing loops:

> For every loop I have, check: What triggers it? Which execution skills does it call, and are they proven? What is the goal and what exactly verifies it? Is the verifier independent of the producer? What are the caps and what happens when one is hit? Does it read and write memory? Is training mode on or off, and has it earned off? Flag every missing block.
