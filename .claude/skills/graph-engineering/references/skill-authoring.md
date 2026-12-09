---
checked_on: 2026-10-02
checked_against: Anthropic docs, "Skill authoring best practices" (platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), English
revision: 2
sections_covered: [Core principles, Skill structure, Workflows and feedback loops, Content guidelines, Common patterns, Evaluation and iteration, Anti-patterns to avoid, "Advanced: Skills with executable code", Technical notes, Checklist for effective Skills]
sections_reviewed_no_tracking_effect: [Next steps]
---

# Skill Authoring

Read this in Skill mode: whenever the thing being designed, audited or improved is an Agent Skill (a `SKILL.md` and its folder). It condenses Anthropic's skill authoring best practices and maps each one onto the graph method, so a skill review fixes both the structure and the text.

## Contents
1. A skill is a graph
2. The improvement procedure
3. Discovery: name and description
4. Context budget and progressive disclosure
5. Degrees of freedom
6. Writing the instructions
7. Scripts and executable code
8. Evaluation and iteration
9. Review checklist
10. Drift check for this file

---

## 1. A skill is a graph

| Skill part | Graph role | What goes wrong |
|---|---|---|
| `description` | The routing edge into the skill. Claude picks among potentially 100+ skills using only name + description. | Vague or first-person text: the skill never fires, or fires on the wrong request. |
| `SKILL.md` body | The entry node and router. Loaded in full once the skill triggers; every token competes with the conversation. | Bloat, explanations Claude already knows, branches that most runs never take. |
| `references/*.md` | Lazy nodes. Zero cost until read. | Not linked from SKILL.md (never read), or reachable only through another reference (read partially with `head`). |
| `scripts/*` | Deterministic nodes. Executed, not read: only their output costs tokens. | Claude regenerates the logic each run, or the script fails and leaves Claude to guess. |
| Checklists, validators | Inner loops. | No evaluator, so errors reach the final output. |
| `evals/` | The evaluator for the skill itself: the source of truth for whether it works. | Skill grows from imagined needs instead of observed failures. |

So the core method applies directly: define done for the skill, list its nodes as contracts, wait-test the steps, choose shapes, then apply the text-level practices below.

## 2. The improvement procedure

Copy this checklist and tick it off:

```
Skill review progress:
- [ ] 1. Run the linter: uv run <graph-engineering dir>/scripts/lint_skill.py <skill-dir>
- [ ] 2. Read SKILL.md and every reference fully; note what each run actually needs
- [ ] 3. Graph pass: draw the skill, wait test, shapes, risks (core method)
- [ ] 4. Text pass: sections 3–7 below, plus the judgment rows in section 9
- [ ] 5. Write or extend evals (at least 3) for the failures found
- [ ] 6. Apply edits; re-lint until 0 errors and every warning is fixed or justified (max 3 rounds)
- [ ] 7. When stakes justify it (SKILL.md step 7.6), test with a fresh agent (Claude B) on a real task; fix what it trips on
- [ ] 8. Mirror lanes: run lint_skill.py --lanes <base> until it reports 0 errors
```

Step 1 is a cheap deterministic check that needs nothing else, so it runs first (or alongside step 2). Step 4 depends on step 3, because the graph pass decides which content is branch-only and belongs in a reference. Evals (step 5) come before edits so the edits have an evaluator. Step 7 is the independent evaluator: the author (Claude A) judging their own edit mostly says yes.

## 3. Discovery: name and description

**Frontmatter rules (hard; the linter checks them):**
- `name`: at most 64 characters, lowercase letters, numbers and hyphens only, no XML tags, must not contain "anthropic" or "claude".
- `description`: non-empty, at most 1,024 characters, no XML tags.

**Name.** Prefer gerund form (`processing-pdfs`, `analyzing-spreadsheets`); noun phrases (`pdf-processing`) and action form (`process-pdfs`) are acceptable. Avoid vague (`helper`, `utils`), generic (`documents`, `data`), and inconsistent patterns across one collection. Renaming an existing skill breaks its `/name` invocation, so only rename when the gain is real.

**Description.** It is injected into the system prompt, so:
- Write in **third person**: "Processes Excel files and generates reports", never "I can help…" or "You can use this…".
- Say **what it does and when to use it**: capabilities, then "Use when…" with the concrete terms a user would type (file types, tool names, verbs, other languages the user works in).
- Be specific. "Helps with documents" loses to every neighbour.
- There is exactly one description. Together with the name, it is all Claude sees when choosing among potentially 100+ skills, so put selection detail there and implementation detail in the body.

## 4. Context budget and progressive disclosure

**Concise is key.** Only name and description are preloaded; SKILL.md loads when the skill triggers and then shares the context window with the system prompt, conversation history, other skills' metadata and the request. Claude is already very smart; add only what it lacks. For each paragraph ask: does Claude really need this explanation, can I assume Claude already knows it, and does it justify its token cost? Cut definitions of common concepts and "why this library is popular" prose; keep the command, the rule, the exception.

**Budget.** Keep the SKILL.md body under 500 lines. Approaching that, split into reference files.

**Patterns for splitting:**
1. *High-level guide with references*: quick start in SKILL.md, then "Form filling: see `FORMS.md`", "API: see `REFERENCE.md`".
2. *Domain-specific*: one reference per domain (`reference/finance.md`, `reference/sales.md`) so a sales question never loads finance schemas. Put `grep` commands in SKILL.md (e.g. `grep -i "revenue" reference/finance.md`) so Claude can find an item inside a reference without reading the whole file.
3. *Conditional details*: basic path inline; advanced or rare cases ("for tracked changes, see `REDLINING.md`") in their own file.

In graph terms: content used on every run stays in the entry node; content used by one branch goes to that branch's reference.

**One level deep.** Every reference is linked directly from SKILL.md. A reference reachable only through another reference may be previewed with `head -100` and read incompletely.

**Table of contents.** Any reference over 100 lines opens with a `## Contents` list so a partial read still shows its full scope.

**File organisation.** Forward slashes only (`reference/guide.md`). Descriptive names (`form_validation_rules.md`, not `doc2.md`). Directories by domain or feature. Large bundled resources (API docs, datasets) are fine: they cost nothing until read.

## 5. Degrees of freedom

Match specificity to how fragile the step is and how much valid approaches vary: a narrow bridge with cliffs gets exact guardrails; an open field gets a direction.

| Freedom | Form | Use when |
|---|---|---|
| High | Prose heuristics, numbered considerations | Many approaches are valid; context decides; heuristics guide the approach (code review, strategy). |
| Medium | Pseudocode or a script with parameters; a default template | A preferred pattern exists, some variation is fine, or configuration changes the behavior. |
| Low | An exact script and command: "run exactly this, add no flags" | The operation is fragile, consistency is critical, or the order must not change (migrations, invoicing, deploys). |

A common audit finding is a mismatch: a fragile, irreversible step written as loose prose, or a judgment call over-scripted.

## 6. Writing the instructions

**Workflows with checklists.** Break complex tasks into numbered steps, and for particularly complex ones give a copyable checklist (like section 2) so Claude tracks progress and does not skip validation. Each step names exactly what to run or check (the script and its arguments, or the file to compare against). Works for skills with and without code. When a workflow grows large, move it into its own file and route to it.

**Feedback loops.** Run validator → fix → repeat, and "only proceed when validation passes". When validation fails, read the error message carefully before fixing. After the final build or rebuild, test the output itself, not just the intermediate files. Validate immediately after each edit, not once at the end, so an error is caught where it was made. Inside a checklist, name the loop-back target explicitly: "If validation fails, return to Step 2." The validator can be a script or a reference document (a style guide Claude compares against); when it is a document, note each issue with its section reference first, then revise, then re-check. This is the loop shape: state the cap and what happens at it.

**Conditional workflows.** At a decision point, route explicitly: "Creating new content? → Creation workflow. Editing existing? → Editing workflow." This is the branch shape.

**Templates.** Give the output format. Strict requirements: "ALWAYS use this exact structure". Flexible ones: "a sensible default; adapt sections to what you find". Choose deliberately.

**Examples.** When output quality depends on seeing examples, give input/output pairs, then state the rule they share. Examples show style and level of detail better than descriptions alone. Concrete beats abstract.

**Consistent terminology.** Pick one term per concept and keep it everywhere (always "field", never also "box" or "element"). Mixed terms make Claude wonder whether they are different things.

**No time-sensitive text.** `Before August 2025 use the old API` becomes wrong. Document the current method; put history in a collapsed "Old patterns" section. If the content copies an outside system that changes on its own, stamp the file (see `references/staleness-stamps.md`).

**One default, one escape hatch.** "Use pdfplumber; for scanned PDFs needing OCR, use pdf2image + pytesseract." Not a menu of five libraries.

**Fully qualified MCP tool names.** `ServerName:tool_name` (e.g. `GitHub:create_issue`); without the server prefix Claude may fail to locate the tool, especially when several servers are connected.

## 7. Scripts and executable code

**Solve, don't defer.** Scripts handle their own errors (missing file → create default or explain; permission denied → fall back) instead of crashing and leaving Claude to diagnose.

**No voodoo constants.** Every timeout, retry count or threshold carries a comment with its reason. If the author can't justify the value, Claude can't either.

**Utility scripts beat generated code.** They are more reliable, save tokens (only output enters context), save time, and behave the same every run. Push validation, formatting, counting and file moves into scripts; this is the graph rule "deterministic work leaves the LLM node".

**State execution intent.** "Run `analyze_form.py` to extract fields" (execute) versus "See `analyze_form.py` for the algorithm" (read). Execution is the usual choice, since it is more reliable and efficient; point Claude at a script to read only when its logic is complex enough to be worth studying. Document each script's purpose, input, output format and an example invocation.

**Plan → validate → execute.** For batch, destructive or high-stakes operations, or ones with complex validation rules, Claude writes a plan file (`changes.json`), a script validates it, and only then does the change run, followed by a verify step. Validation messages should be specific and actionable: "Field 'signature_date' not found. Available fields: customer_name, order_total, signature_date_signed".

**Visual analysis.** When inputs can be rendered (PDF pages, slides, UIs), convert to images and let Claude inspect them; bundle the conversion script with the skill rather than leaving Claude to write it.

**Dependencies.** List required packages and their install command in SKILL.md itself, so they load on every run; never assume they exist. Runtimes differ: claude.ai can install from npm/PyPI and pull from GitHub; the Claude API has no network access and no runtime installs. Claude Code uses whatever the local machine has.

## 8. Evaluation and iteration

**Evals first.** Before writing much documentation:
1. Run Claude on representative tasks *without* the skill and record the specific failures.
2. Write at least three eval scenarios that hit those gaps.
3. Measure the baseline without the skill.
4. Write the minimum instructions that fix the gaps.
5. Re-run, compare against baseline, refine.

Eval shape (there is no built-in runner; any harness works). An abridged version of the doc's example is below; this skill's own `evals/evals.json` uses an `evals` list of `{id, prompt, expected_output, assertions}`, which is the recommended shape here. The linter only checks that the file parses and holds at least three cases.

```json
{"skills": ["pdf-processing"], "query": "Extract all text from this PDF and save it to output.txt",
 "files": ["test-files/document.pdf"],
 "expected_behavior": ["Reads the PDF with a suitable library", "Extracts every page", "Saves readable text to output.txt"]}
```

**Claude A / Claude B.** One instance (A) helps write and refine the skill; a fresh instance with the skill loaded (B) does real tasks. Watch whether B finds the right information, applies the rules correctly and completes the task, and note where it struggles or makes unexpected choices; then give A the current SKILL.md along with those specific observations ("B forgot to filter test accounts on the regional report; is that rule prominent enough?"). A may propose restructuring or stronger wording ("MUST filter"). Repeat as new scenarios arise, refining from B's real behavior, not assumptions. A new skill can start this way: solve the task with A by ordinary prompting, note what context you kept supplying, and ask A to capture that as a skill (no special prompt or "skill-writing" skill is needed; Claude knows the format), then cut the explanations Claude already knows, and have A move bulky detail (such as table schemas) into a reference file.

**Trigger test.** A description is only good if it routes. Write about 10 should-fire prompts (varied wording, other languages the user works in, indirect phrasing) and about 10 near-misses that belong to a neighbouring skill. Run each in a fresh session with the full skill list loaded and record whether the skill fired. Fix misses by adding the user's real terms; fix false fires by adding a "Not for…" boundary. For many prompts, the `skill-creator` skill has a description-optimization loop.

**Watch how B navigates.** Files read in an unexpected order mean the structure isn't intuitive. Missed references need more explicit links. A file read every time belongs in SKILL.md. A file never read is unnecessary or badly signposted. Test file access with real requests to confirm Claude can navigate the directory structure.

**Test on every model you'll use.** Haiku: is there enough guidance? Sonnet: clear and efficient? Opus: does it over-explain? What works for Opus may need more detail for Haiku, so aim for text that works across all the models you plan to use.

**Team feedback.** Share the skill with teammates and watch them use it. Ask: does it trigger when expected, are the instructions clear, what's missing? Fold the answers in, since they cover usage patterns you don't have.

## 9. Review checklist

Run this before sharing a skill, and after every significant change. `[lint]` rows are checked by `scripts/lint_skill.py`; the rest need judgment.

**Core quality**
- [ ] `[lint]` Name and description meet the frontmatter rules
- [ ] `[lint]` Description is third person and includes a "when to use"
- [ ] Description is specific, with the key terms users actually type
- [ ] `[lint]` SKILL.md body under 500 lines
- [ ] Detail that only some runs need lives in reference files
- [ ] `[lint]` Every bundled file is linked from SKILL.md (one level deep)
- [ ] `[lint]` References over 100 lines have a table of contents
- [ ] `[lint]` No time-sensitive wording (or it's in "Old patterns" / stamped)
- [ ] Consistent terminology throughout
- [ ] Examples are concrete, not abstract
- [ ] Workflows have clear steps; long ones have a copyable checklist
- [ ] Degrees of freedom match each step's fragility
- [ ] One default per choice, with an escape hatch

**Code and scripts**
- [ ] Scripts solve errors rather than defer to Claude
- [ ] Error messages are specific and actionable
- [ ] No voodoo constants
- [ ] Required packages listed in SKILL.md and verified as available in the target runtime (for the Claude API, check the code execution tool's package list)
- [ ] Execute-vs-read intent is explicit for each script
- [ ] `[lint]` No Windows-style paths
- [ ] Validation steps for critical operations; feedback loops for quality-critical ones
- [ ] MCP tools referenced as `ServerName:tool_name`

**Distribution** (local convention, not from the Anthropic doc)
- [ ] `[lint]` Identical copy in `.claude/skills` and in `.agents/skills` or `.codex/skills` (symlink preferred)

**Testing**
- [ ] `[lint]` At least three evals (a small personal skill may justify fewer; see "Scale rigor to stakes" in SKILL.md step 7)
- [ ] Tested on Haiku, Sonnet and Opus (or the models actually used), when stakes justify it
- [ ] Tested on real usage by a fresh agent, not only by its author, when stakes justify it (local deviation: the page lists both for every skill; see SKILL.md step 7.6)
- [ ] Trigger test: should-fire prompts fire, near-misses don't
- [ ] Team feedback incorporated, if shared

## 10. Drift check for this file

This file copies an outside document. Before relying on a rule here when it is older than about six months, or when the live page has headings not listed in `sections_covered` or `sections_reviewed_no_tracking_effect`, re-read the source page and trust it over this file; then update the content, `checked_on` and `revision` together. To prove nothing was lost, re-run the coverage audit described in `evals/best-practices-rules.md` (one atomic rule per recommendation on the page).
