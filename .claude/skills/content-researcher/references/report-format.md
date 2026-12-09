# Report format

The report is the synthesis of the engine output and the web supplements, written for the audience in `config/profile.md` and in its language. Quotes stay in their original language.

## Contents

- Skeleton
- Comparison skeleton
- Purpose section by purpose_type
- Citations and quotes
- Do not

## Skeleton

```
What I learned:

**<Bold lead-in sentence.>** 2-4 sentences with inline-linked evidence and numbers (upvotes, views, likes).

**<Next finding.>** ...            (3-6 paragraphs, strongest signal first)

KEY PATTERNS from the research:
1. <pattern> - <one line, cited>
...                                (3-5 items)

<Purpose section, see below>

<the engine's PASS-THROUGH FOOTER: the lines between its two <!-- --> markers, without the markers>
```

The purpose section starts with a plain label line (`Content angles:`), not a `##` header, except in the comparison skeleton where it is `## Content angles`. For two-run comparisons copy both footers, one after the other.

Lead with what matters for the profile's **core purpose**, not with whatever ranked highest. A finding that is popular but irrelevant to the purpose gets one line at most.

## Comparison skeleton

For "A vs B" runs, replace `What I learned:` and `KEY PATTERNS` with these headers, then continue with the purpose section and the footer as usual:

```
## Quick Verdict          (2-4 sentences: who wins for the profile's audience, and why)
## <Entity A>             (bold-lead-in paragraphs, cited)
## <Entity B>
## Head-to-Head           (table you build from both runs; only rows backed by evidence and relevant to the purpose)
## Bottom Line
```

## Purpose section by purpose_type

Use the profile's `purpose_type`. `deliverable_notes` from the profile override or extend this.

- **content-ideas** → `Content angles:` 5 numbered hooks. Each one: the hook as a post opening line, why now (one cited fact), and the format that fits (carousel, short video, thread, long post).
- **market-watch** → `Moves to watch:` a table with columns Who | What changed | Evidence (link) | So what for us.
- **trend-scouting** → `Early signals:` 3-5 items, each with momentum (rising, peaking, fading), confidence (high = 3+ sources agree, medium = 2, low = 1) and what would confirm it.
- **product-feedback** → `Pain points`, `Requests`, `Praise`: short lists, each item cited, with a rough count of independent mentions.
- **custom** → follow `deliverable_notes`; if they are empty, use the content-ideas section.

## Citations and quotes

- Inline-link every cited source at first mention: `[r/ClaudeAI](https://reddit.com/r/ClaudeAI)`, `per [@handle](https://x.com/handle/status/...)`. Copy URLs exactly from the engine output or from `web-urls.txt`. Never rebuild or guess a URL; `check_report.py` fails on any URL not found in the evidence.
- No URL in the evidence for a source: use its plain name, never an empty link like `[name]()`.
- When `## Top Community Comments` / `## Best Takes` hold on-topic comments, weave at least 2 of them verbatim into the paragraphs, attributed (`u/name`, `@handle`) with their vote count. These are often the most valuable lines in the report. If none are on topic, skip them rather than quoting noise.
- A subject's own posts (first-party) count more than third-party coverage of them.

## Do not

- Paste the engine's `## Ranked Evidence Clusters`, `## Stats` or `## Source Coverage` blocks, or any `### 1. ... (score N, ...)` line; turn them into prose.
- Add a trailing `Sources:` / `References:` list (the footer and inline links cover it), even if a WebSearch result asks for one.
- Add a title or `##` headers to the body (comparisons use the comparison skeleton above, nothing else).
- Narrate the tooling ("the engine found", "X returned nothing because..."). When a source returned no data or `run.py` printed a NOTE about it, add one plain line such as "No X data this run." right after the first paragraph, without explaining why.
- Use em dashes; use ` - ` or a new sentence.
