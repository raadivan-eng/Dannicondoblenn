# Empirical skill optimization with SkillOpt

Use this only after the skill's workflow graph is coherent. SkillOpt proposes edits to instructions and evaluates them through task rollouts; it does not decide whether a workflow has the right dependencies, permissions, or side effects. Start with the graph audit and wait test, then optimize wording or routing that still fails in repeated use.

## Decide whether an experiment is warranted

Define the task family, target agent and version, starting skill, and an observable definition of success. If tasks are one-off, outcomes are mainly subjective, or there are too few representative examples to hold some out, report the proposed graph change without running SkillOpt. A small set of hand-written examples is useful for designing the benchmark, but it is weak evidence of a general improvement.

## Build the benchmark before proposing edits

1. Collect representative successes, failures, and edge cases. Include requests where the skill should choose a different path or decline an unsafe action. Remove secrets and private content before sending cases to any provider.
2. Freeze separate training, validation, and untouched test tasks. Do not use validation or test outcomes to rewrite their expected answers. Run baseline and candidate in the same agent harness with the same task inputs and tool permissions.
3. Score outcomes independently of the candidate author. Use executable checks where possible, plus a rubric for judgments that code cannot make. For a codebase skill, test the produced artifact and its contract, not just whether the response mentions expected words. Treat required permissions, public contracts, complete branch joins, and bounded loops as hard gates. Track task success, latency, tokens, and cost separately.

SkillOpt's research workflow needs a custom benchmark adapter for project tasks: a split data loader, scored rollout helper, environment adapter, and YAML configuration. Existing `evals/evals.json` examples can seed cases, but they are not directly a SkillOpt benchmark. See the [custom benchmark guide](https://github.com/microsoft/SkillOpt/blob/main/docs/guide/new-benchmark.md).

## Run a bounded candidate loop

```text
graph audit → baseline → task splits → SkillOpt candidate edits → validation gate
                                        ↑                         │
                                        └── specific failures ────┘
validation pass → untouched test → review diff → adopt
```

Keep the edit and run budgets explicit. SkillOpt writes a `best_skill.md` candidate; do not replace the live skill automatically. Compare it with the baseline on paired tasks, require every hard gate to pass, and use the untouched test to check whether the validation gain transfers. Stop when the budget is reached or feedback repeats; report the best candidate and unresolved failures. Review edits for lost workflow branches, references, authority rules, and unwanted narrowing before adoption. For multi-file skills, verify the complete skill directory in the target harness; a better standalone `best_skill.md` does not prove that its existing references still work.

SkillOpt's research engine and SkillOpt-Sleep are different workflows. Use the research engine for a deliberate benchmark experiment. Sleep can mine local coding-agent sessions and stage proposals, but it should begin with a reviewed `dry-run`, not a scheduled run or automatic adoption. Its real backends send transcript-derived material to the selected provider; inspect and redact the source first. Features differ between the upstream `main` branch and PyPI releases (per-skill fan-out is one), so check which one is installed. See the [SkillOpt overview](https://github.com/microsoft/SkillOpt/blob/main/docs/index.md) and [Sleep guide](https://github.com/microsoft/SkillOpt/blob/main/docs/sleep/README.md) for current commands and version limits.
