# Best-practices coverage benchmark

Every recommendation on Anthropic's "Skill authoring best practices" page, extracted 2026-10-02 as 186 atomic rules (R001–R186). Coverage audit of `references/skill-authoring.md` + `SKILL.md` + `scripts/lint_skill.py` against this list: round 6 found 186/186 covered, 0 misstated. To re-audit, give a fresh agent this file, the live page and the skill, and have it mark each rule COVERED / PARTIAL / MISSING / MISSTATED.

# Skill authoring best practices: atomic rules

Source: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices.md (1185 lines, fetched 2026-10-02)

## (Introduction)
- R001 | Keep Skills concise. | src: "Good Skills are concise, well-structured, and tested with real usage."
- R002 | Keep Skills well-structured. | src: "Good Skills are concise, well-structured, and tested with real usage."
- R003 | Test Skills with real usage. | src: "Good Skills are concise, well-structured, and tested with real usage."

## Core principles
### Concise is key
- R004 | Treat the context window as a shared public good; your Skill competes with system prompt, history, other Skills' metadata and the request. | src: "The context window is a public good."
- R005 | Keep SKILL.md concise even though it loads only when relevant; once loaded every token competes with other context. | src: "being concise in SKILL.md still matters"
- R006 | Assume Claude is already very smart by default. | src: "Default assumption: Claude is already very smart"
- R007 | Only add context Claude doesn't already have. | src: "Only add context Claude doesn't already have."
- R008 | Challenge each piece of information: ask "Does Claude really need this explanation?" | src: "Does Claude really need this explanation?"
- R009 | Ask of each piece of information: "Can I assume Claude knows this?" | src: "Can I assume Claude knows this?"
- R010 | Ask of each paragraph whether it justifies its token cost. | src: "Does this paragraph justify its token cost?"
- R011 | Do not explain general background (e.g. what PDFs are, how libraries work, how to install); give the direct instruction and code. | src: "The concise version assumes Claude already has information about PDFs"

### Set appropriate degrees of freedom
- R012 | Match the level of specificity to the task's fragility and variability. | src: "Match the level of specificity to the task's fragility and variability."
- R013 | Use high freedom (text-based instructions) when multiple approaches are valid. | src: "High freedom (text-based instructions)" / "Multiple approaches are valid"
- R014 | Use high freedom when decisions depend on context. | src: "Decisions depend on context"
- R015 | Use high freedom when heuristics guide the approach. | src: "Heuristics guide the approach"
- R016 | Use medium freedom (pseudocode or parameterized scripts) when a preferred pattern exists. | src: "Medium freedom (pseudocode or scripts with parameters)"
- R017 | Use medium freedom when some variation is acceptable. | src: "Some variation is acceptable"
- R018 | Use medium freedom when configuration affects behavior. | src: "Configuration affects behavior"
- R019 | Use low freedom (specific scripts, few or no parameters) when operations are fragile and error-prone. | src: "Operations are fragile and error-prone"
- R020 | Use low freedom when consistency is critical. | src: "Consistency is critical"
- R021 | Use low freedom when a specific sequence must be followed. | src: "A specific sequence must be followed"
- R022 | For low-freedom steps, tell Claude to run the exact command and not modify it or add flags. | src: "Do not modify the command or add additional flags."
- R023 | For "narrow bridge" tasks (e.g. ordered database migrations), provide specific guardrails and exact instructions. | src: "Provide specific guardrails and exact instructions (low freedom)."
- R024 | For "open field" tasks (e.g. code reviews), give general direction and trust Claude to find the best route. | src: "Give general direction and trust Claude to find the best route"

### Test with all models you plan to use
- R025 | Test your Skill with every model you plan to use it with. | src: "Test your Skill with all the models you plan to use it with."
- R026 | When testing with Claude Haiku, check the Skill provides enough guidance. | src: "Claude Haiku (fast, economical): Does the Skill provide enough guidance?"
- R027 | When testing with Claude Sonnet, check the Skill is clear and efficient. | src: "Claude Sonnet (balanced): Is the Skill clear and efficient?"
- R028 | When testing with Claude Opus, check the Skill avoids over-explaining. | src: "Claude Opus (powerful reasoning): Does the Skill avoid over-explaining?"
- R029 | Expect instructions sufficient for Opus may need more detail for Haiku. | src: "What works perfectly for Opus might need more detail for Haiku."
- R030 | For multi-model Skills, aim for instructions that work well with all target models. | src: "aim for instructions that work well with all of them"

## Skill structure
- R031 | Include both required frontmatter fields in SKILL.md: `name` and `description`. | src: "The SKILL.md frontmatter requires two fields"
- R032 | Keep `name` to a maximum of 64 characters. | src: "Maximum 64 characters"
- R033 | Use only lowercase letters, numbers, and hyphens in `name`. | src: "Must contain only lowercase letters, numbers, and hyphens"
- R034 | Do not put XML tags in `name`. | src: "Cannot contain XML tags"
- R035 | Do not use reserved words "anthropic" or "claude" in `name`. | src: "Cannot contain reserved words: \"anthropic\", \"claude\""
- R036 | Make `description` non-empty. | src: "Must be non-empty"
- R037 | Keep `description` to a maximum of 1,024 characters. | src: "Maximum 1,024 characters"
- R038 | Do not put XML tags in `description`. | src: "Cannot contain XML tags"
- R039 | Have `description` state what the Skill does. | src: "Should describe what the Skill does and when to use it"
- R040 | Have `description` state when to use the Skill. | src: "Should describe what the Skill does and when to use it"

### Naming conventions
- R041 | Use consistent naming patterns across Skills. | src: "Use consistent naming patterns to make Skills easier to reference"
- R042 | Prefer gerund form (verb + -ing) for Skill names, e.g. `processing-pdfs`. | src: "Consider using gerund form (verb + -ing) for Skill names"
- R043 | Noun phrases (`pdf-processing`) or action-oriented names (`process-pdfs`) are acceptable alternatives. | src: "Acceptable alternatives: Noun phrases ... Action-oriented"
- R044 | Avoid vague names such as `helper`, `utils`, `tools`. | src: "Vague names: helper, utils, tools"
- R045 | Avoid overly generic names such as `documents`, `data`, `files`. | src: "Overly generic: documents, data, files"
- R046 | Avoid reserved words in names, e.g. `anthropic-helper`, `claude-tools`. | src: "Reserved words: anthropic-helper, claude-tools"
- R047 | Avoid inconsistent naming patterns within your skill collection. | src: "Inconsistent patterns within your skill collection"

### Writing effective descriptions
- R048 | Include in the description both what the Skill does and when to use it. | src: "should include both what the Skill does and when to use it"
- R049 | Always write the description in third person (e.g. "Processes Excel files..."). | src: "Always write in third person"
- R050 | Do not write the description in first person ("I can help you..."). | src: "Avoid: \"I can help you process Excel files\""
- R051 | Do not write the description in second person ("You can use this..."). | src: "Avoid: \"You can use this to process Excel files\""
- R052 | Be specific and include key terms in the description. | src: "Be specific and include key terms"
- R053 | Include specific triggers/contexts for when to use the Skill (e.g. file types, user phrases). | src: "Include both what the Skill does and specific triggers/contexts"
- R054 | Give the description enough detail for Claude to select it among 100+ available Skills. | src: "choose the right Skill from potentially 100+ available Skills"
- R055 | Put selection info in the description; put implementation details in the SKILL.md body. | src: "while the rest of SKILL.md provides the implementation details"
- R056 | Avoid vague descriptions like "Helps with documents", "Processes data", "Does stuff with files". | src: "Avoid vague descriptions like these"

### Progressive disclosure patterns
- R057 | Use SKILL.md as an overview that points Claude to detailed materials as needed, like a table of contents. | src: "SKILL.md serves as an overview that points Claude to detailed materials"
- R058 | Keep SKILL.md body under 500 lines for optimal performance. | src: "Keep SKILL.md body under 500 lines for optimal performance"
- R059 | Split content into separate files when approaching the 500-line limit. | src: "Split content into separate files when approaching this limit"
- R060 | Bundle additional content (reference, forms, examples) in separate files Claude loads only when needed. | src: "bundle additional content that Claude loads only when needed"
- R061 | Place utility scripts in a `scripts/` directory to be executed, not loaded. | src: "Utility script (executed, not loaded)"
- R062 | Pattern 1: keep a quick start in SKILL.md and link advanced topics (forms, API reference, examples) to separate files. | src: "Pattern 1: High-level guide with references"
- R063 | Pattern 2: for multi-domain Skills, organize reference content by domain to avoid loading irrelevant context. | src: "organize content by domain to avoid loading irrelevant context"
- R064 | Provide grep commands in SKILL.md so Claude can find specific items in reference files. | src: "Find specific metrics using grep"
- R065 | Pattern 3: show basic content inline and link advanced/conditional content to separate files. | src: "Show basic content, link to advanced content"

### Avoid deeply nested references
- R066 | Keep references one level deep from SKILL.md. | src: "Keep references one level deep from SKILL.md."
- R067 | Link all reference files directly from SKILL.md, not from other reference files. | src: "All reference files should link directly from SKILL.md"
- R068 | Avoid chains like SKILL.md → advanced.md → details.md; Claude may only partially read (e.g. `head -100`) nested files. | src: "Claude might use commands like head -100 to preview content"

### Structure longer reference files with table of contents
- R069 | Include a table of contents at the top of reference files longer than 100 lines. | src: "For reference files longer than 100 lines, include a table of contents at the top."
- R070 | Make the TOC list the file's full scope so partial previews still reveal available information. | src: "see the full scope of available information even when previewing with partial reads"

## Workflows and feedback loops
### Use workflows for complex tasks
- R071 | Break complex operations into clear, sequential steps. | src: "Break complex operations into clear, sequential steps."
- R072 | For particularly complex workflows, provide a checklist Claude can copy into its response and check off. | src: "provide a checklist that Claude can copy into its response and check off"
- R073 | Use the checklist pattern for non-code analysis tasks too, not only code workflows. | src: "The checklist pattern works for any complex, multistep process."
- R074 | Give each workflow step explicit detail, including the exact command to run where applicable. | src: "Run: `python scripts/analyze_form.py input.pdf`"
- R075 | Include in workflows explicit "if it fails, return to Step N" loop-back instructions. | src: "If verification fails, return to Step 2."
- R076 | Use clear steps to prevent Claude from skipping critical validation. | src: "Clear steps prevent Claude from skipping critical validation."

### Implement feedback loops
- R077 | Implement feedback loops: run validator → fix errors → repeat. | src: "Common pattern: Run validator → fix errors → repeat"
- R078 | Reference documents (e.g. STYLE_GUIDE.md) can serve as the validator when there is no script. | src: "The \"validator\" is STYLE_GUIDE.md"
- R079 | Validate immediately after each edit. | src: "Validate immediately"
- R080 | Instruct Claude to proceed only when validation passes / all requirements are met. | src: "Only proceed when validation passes"
- R081 | On validation failure, instruct Claude to review the error carefully, fix, and re-run validation. | src: "Review the error message carefully"
- R082 | Test the final output after rebuilding. | src: "Test the output document"
- R186 | In review loops, note each issue with a specific section reference before revising and re-checking. | src: "Note each issue with specific section reference"

## Content guidelines
### Avoid time-sensitive information
- R083 | Don't include information that will become outdated (e.g. "before August 2025, use the old API"). | src: "Don't include information that will become outdated"
- R084 | Put deprecated/legacy guidance in an "Old patterns" section (e.g. collapsible `<details>`), separate from the current method. | src: "use \"old patterns\" section"

### Use consistent terminology
- R085 | Choose one term per concept and use it throughout the Skill. | src: "Choose one term and use it throughout the Skill"
- R086 | Don't mix synonyms like "API endpoint"/"URL"/"API route"/"path" or "field"/"box"/"element"/"control". | src: "Mix \"field\", \"box\", \"element\", \"control\""

## Common patterns
### Template pattern
- R087 | Provide templates for output format. | src: "Provide templates for output format."
- R088 | Match template strictness to your needs. | src: "Match the level of strictness to your needs."
- R089 | For strict requirements (API responses, data formats), say "ALWAYS use this exact template structure". | src: "ALWAYS use this exact template structure"
- R090 | For flexible guidance, present a sensible default and tell Claude to use judgment and adjust sections. | src: "Here is a sensible default format, but use your best judgment"

### Examples pattern
- R091 | When output quality depends on seeing examples, provide input/output pairs. | src: "provide input/output pairs just like in regular prompting"
- R092 | Use examples to convey desired style and detail; they beat descriptions alone. | src: "Examples convey the desired style and level of detail to Claude more clearly"

### Conditional workflow pattern
- R093 | Guide Claude through decision points with explicit branches (e.g. creating vs editing → different workflows). | src: "Guide Claude through decision points"
- R094 | If workflows get large or complicated, push them into separate files and tell Claude which to read per task. | src: "consider pushing them into separate files"

## Evaluation and iteration
### Build evaluations first
- R095 | Create evaluations BEFORE writing extensive documentation. | src: "Create evaluations BEFORE writing extensive documentation."
- R096 | Identify gaps by running Claude on representative tasks without the Skill and documenting failures. | src: "Run Claude on representative tasks without a Skill."
- R097 | Build three evaluation scenarios that test the identified gaps. | src: "Build three scenarios that test these gaps"
- R098 | Establish a baseline by measuring Claude's performance without the Skill. | src: "Measure Claude's performance without the Skill"
- R099 | Write minimal instructions: just enough to address the gaps and pass evaluations. | src: "Create just enough content to address the gaps and pass evaluations"
- R100 | Iterate: execute evaluations, compare against baseline, and refine. | src: "Execute evaluations, compare against baseline, and refine"
- R101 | Solve actual observed problems rather than anticipating requirements that may never materialize. | src: "rather than anticipating requirements that may never materialize"
- R102 | Structure evals with skills, query, files, and an expected_behavior list. | src: "\"expected_behavior\": ["
- R103 | Build your own evaluation system; there is no built-in runner. | src: "Users can create their own evaluation system."
- R104 | Treat evaluations as the source of truth for measuring Skill effectiveness. | src: "Evaluations are your source of truth for measuring Skill effectiveness."

### Develop Skills iteratively with Claude
- R105 | Use one Claude instance (Claude A) to create/refine the Skill and another (Claude B) to test it on real tasks. | src: "Work with one instance of Claude (\"Claude A\") to create a Skill"
- R106 | Start by completing the task with Claude A without a Skill, noticing what information you repeatedly provide. | src: "Notice what information you repeatedly provide."
- R107 | After the task, identify the reusable context useful for similar future tasks. | src: "identify what context you provided that would be useful"
- R108 | Ask Claude A directly to create the Skill; no special system prompt or "writing skills" skill is needed. | src: "You don't need special system prompts or a \"writing skills\" skill"
- R109 | Review Claude A's draft for conciseness and remove unnecessary explanations. | src: "Check that Claude A hasn't added unnecessary explanations."
- R110 | Improve information architecture, e.g. move table schemas into a separate reference file. | src: "Ask Claude A to organize the content more effectively."
- R111 | Test the Skill with Claude B (a fresh instance with it loaded) on related use cases. | src: "Use the Skill with Claude B (a fresh instance with the Skill loaded)"
- R112 | Observe whether Claude B finds the right information, applies rules correctly, and succeeds. | src: "Observe whether Claude B finds the right information"
- R113 | When Claude B struggles, return to Claude A with specifics of what went wrong. | src: "return to Claude A with specifics"
- R114 | When iterating, give Claude B actual tasks in real workflows, not test scenarios. | src: "actual tasks, not test scenarios"
- R115 | Note where Claude B struggles, succeeds, or makes unexpected choices. | src: "Note where it struggles, succeeds, or makes unexpected choices"
- R116 | Share the current SKILL.md and your observations with Claude A when asking for improvements. | src: "Share the current SKILL.md and describe what you observed."
- R117 | If a rule is ignored, make it more prominent or use stronger language (e.g. "MUST filter" not "always filter"). | src: "using stronger language such as \"MUST filter\" instead of \"always filter\""
- R118 | Apply refinements, then re-test with Claude B on similar requests. | src: "then test again with Claude B on similar requests"
- R119 | Repeat the observe-refine-test cycle as new scenarios arise, based on real behavior, not assumptions. | src: "Continue this observe-refine-test cycle as you encounter new scenarios."
- R120 | Share Skills with teammates and observe their usage. | src: "Share Skills with teammates and observe their usage"
- R121 | Ask teammates: does it activate when expected, are instructions clear, what's missing? | src: "Does the Skill activate when expected? Are instructions clear?"
- R122 | Incorporate team feedback to cover gaps in your own usage patterns. | src: "Incorporate feedback to address gaps in your own usage patterns"

### Observe how Claude navigates Skills
- R123 | Watch how Claude actually uses the Skill in practice while iterating. | src: "pay attention to how Claude actually uses them in practice"
- R124 | If Claude reads files in an unexpected order, reconsider whether the structure is intuitive. | src: "This might indicate your structure isn't as intuitive"
- R125 | If Claude fails to follow references to important files, make links more explicit or prominent. | src: "Your links might need to be more explicit or prominent"
- R126 | If Claude repeatedly reads the same file, consider moving that content into SKILL.md. | src: "consider whether that content should be in the main SKILL.md"
- R127 | If Claude never accesses a bundled file, remove it or signal it better in the main instructions. | src: "it might be unnecessary or poorly signaled"
- R128 | Ensure name and description clearly state what the Skill does and when to use it; they drive triggering. | src: "Make sure they clearly describe what the Skill does and when"

## Anti-patterns to avoid
### Avoid Windows-style paths
- R129 | Always use forward slashes in file paths, even on Windows (`scripts/helper.py`, not `scripts\helper.py`). | src: "Always use forward slashes in file paths, even on Windows"

### Avoid offering too many options
- R130 | Don't present multiple approaches unless necessary. | src: "Don't present multiple approaches unless necessary"
- R131 | Provide one default tool/approach, plus an escape hatch for the specific exception case (e.g. OCR). | src: "Provide a default (with escape hatch)"

## Advanced: Skills with executable code
### Solve, don't defer
- R132 | Have scripts handle error conditions themselves rather than deferring to Claude. | src: "handle error conditions rather than deferring to Claude"
- R133 | On recoverable errors (missing file, permission denied), provide a fallback/default and print what happened instead of failing. | src: "Provide alternative instead of failing"
- R134 | Justify and document configuration parameters; avoid "voodoo constants" (Ousterhout's law). | src: "avoid \"voodoo constants\" (Ousterhout's law)"
- R135 | Comment each constant with why that value was chosen; no unexplained magic numbers. | src: "Bad example: Magic numbers"

### Provide utility scripts
- R136 | Provide pre-made utility scripts even when Claude could write them (more reliable, save tokens and time, consistent). | src: "Even if Claude could write a script, pre-made scripts offer advantages"
- R137 | State explicitly whether Claude should execute a script or read it as reference. | src: "Make clear in your instructions whether Claude should"
- R138 | Prefer execution for most utility scripts; use read-as-reference only for complex logic. | src: "For most utility scripts, execution is preferred"
- R139 | Document each utility script with its purpose, exact command, and output format. | src: "Output format:"

### Use visual analysis
- R140 | When inputs can be rendered as images, have Claude analyze them visually. | src: "When inputs can be rendered as images, have Claude analyze them"
- R141 | Supply the conversion script (e.g. `pdf_to_images.py`) yourself if visual analysis needs one. | src: "you'd need to write the pdf_to_images.py script"

### Create verifiable intermediate outputs
- R142 | For complex open-ended tasks, use plan-validate-execute: structured plan, validate with a script, then execute. | src: "The \"plan-validate-execute\" pattern catches errors early"
- R143 | Add an intermediate plan file (e.g. `changes.json`) validated before changes apply: analyze → plan → validate → execute → verify. | src: "add an intermediate changes.json file that gets validated"
- R144 | Use this pattern for batch operations, destructive changes, complex validation rules, and high-stakes operations. | src: "Batch operations, destructive changes, complex validation rules, high-stakes operations."
- R145 | Make validation scripts verbose, with specific error messages listing available valid options. | src: "Make validation scripts verbose with specific error messages"

### Package dependencies
- R146 | Account for platform limits: claude.ai can install from npm/PyPI/GitHub; Claude API has no network or runtime installs. | src: "Claude API: Has no network access and no runtime package installation"
- R147 | List required packages in SKILL.md. | src: "List required packages in your SKILL.md"
- R148 | Verify required packages are available per the Code execution tool documentation. | src: "verify they're available in the Code execution tool documentation"

### Runtime environment
- R149 | Use forward slashes in skill file paths (`reference/guide.md`), not backslashes. | src: "Use forward slashes (reference/guide.md), not backslashes"
- R150 | Name files descriptively (`form_validation_rules.md`, not `doc2.md`). | src: "Use names that indicate content"
- R151 | Organize directories by domain or feature (`reference/finance.md`, not `docs/file1.md`). | src: "Structure directories by domain or feature"
- R152 | Bundle comprehensive resources (full API docs, examples, large datasets); no context cost until accessed. | src: "Bundle comprehensive resources"
- R153 | Prefer scripts for deterministic operations over asking Claude to generate code. | src: "Prefer scripts for deterministic operations"
- R154 | Make execution intent clear: "Run X" to execute vs "See X" to read as reference. | src: "Make execution intent clear"
- R155 | Test file access patterns with real requests to confirm Claude can navigate the directory structure. | src: "Test file access patterns"
- R156 | Rely on scripts executing via bash so only their output consumes tokens; don't load script contents. | src: "Only the script's output consumes tokens"

### MCP tool references
- R157 | Always use fully qualified MCP tool names in format `ServerName:tool_name` (e.g. `BigQuery:bigquery_schema`). | src: "always use fully qualified tool names"
- R158 | Never omit the server prefix, especially when multiple MCP servers are available. | src: "Without the server prefix, Claude may fail to locate the tool"

### Avoid assuming tools are installed
- R159 | Don't assume packages are available. | src: "Don't assume packages are available"
- R160 | Be explicit about dependencies: give the install command (e.g. `pip install pypdf`) before usage. | src: "Explicit about dependencies"

## Technical notes
### YAML frontmatter requirements
- R161 | Validate frontmatter: `name` ≤64 chars, lowercase/numbers/hyphens, no XML, no reserved words; `description` ≤1,024 chars, non-empty, no XML. | src: "requires name and description fields with specific validation rules"

### Token budgets
- R162 | If SKILL.md body exceeds 500 lines, split it into separate files via progressive disclosure patterns. | src: "If your content exceeds this, split it into separate files"

## Checklist for effective Skills
- R163 | Run the checklist before sharing a Skill. | src: "Before sharing a Skill, verify:"

### Core quality
- R164 | Verify the description is specific and includes key terms. | src: "Description is specific and includes key terms"
- R165 | Verify the description includes both what the Skill does and when to use it. | src: "Description includes both what the Skill does and when to use it"
- R166 | Verify SKILL.md body is under 500 lines. | src: "SKILL.md body is under 500 lines"
- R167 | Verify additional details live in separate files (if needed). | src: "Additional details are in separate files (if needed)"
- R168 | Verify no time-sensitive information, or that it sits in an "old patterns" section. | src: "No time-sensitive information (or in \"old patterns\" section)"
- R169 | Verify terminology is consistent throughout. | src: "Consistent terminology throughout"
- R170 | Make examples concrete, not abstract. | src: "Examples are concrete, not abstract"
- R171 | Verify file references are one level deep. | src: "File references are one level deep"
- R172 | Verify progressive disclosure is used appropriately. | src: "Progressive disclosure used appropriately"
- R173 | Verify workflows have clear steps. | src: "Workflows have clear steps"

### Code and scripts
- R174 | Verify scripts solve problems rather than defer to Claude. | src: "Scripts solve problems rather than defer to Claude"
- R175 | Make error handling explicit and helpful. | src: "Error handling is explicit and helpful"
- R176 | Verify no "voodoo constants": all values justified. | src: "No \"voodoo constants\" (all values justified)"
- R177 | Verify required packages are listed in instructions and verified as available. | src: "Required packages listed in instructions and verified as available"
- R178 | Give scripts clear documentation. | src: "Scripts have clear documentation"
- R179 | Verify no Windows-style paths (all forward slashes). | src: "No Windows-style paths (all forward slashes)"
- R180 | Include validation/verification steps for critical operations. | src: "Validation/verification steps for critical operations"
- R181 | Include feedback loops for quality-critical tasks. | src: "Feedback loops included for quality-critical tasks"

### Testing
- R182 | Create at least three evaluations. | src: "At least three evaluations created"
- R183 | Test with Haiku, Sonnet, and Opus. | src: "Tested with Haiku, Sonnet, and Opus"
- R184 | Test with real usage scenarios. | src: "Tested with real usage scenarios"
- R185 | Incorporate team feedback (if applicable). | src: "Team feedback incorporated (if applicable)"
