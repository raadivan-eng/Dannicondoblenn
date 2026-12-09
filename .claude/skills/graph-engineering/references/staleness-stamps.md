# Staleness Stamps

Read this when a skill or workflow node copies an outside system (a provider console, menu names, API rules, prices, limits, a third-party UI, an external doc) into a reference file. Such content goes stale without anyone touching the skill.

## The stamp

When that knowledge lives in a `references/*.md` file, give the file YAML frontmatter that says what it was verified against and when:

```yaml
---
checked_on: 2026-09-29            # the day someone compared it with the live system
checked_against: <the system, the surface and the version or interface language>
revision: 1                       # +1 after each review that changes the file
sections_covered: [...]           # optional: the outside system's own headings this file gives a value for
sections_reviewed_no_tracking_effect: [...]   # optional: headings read and left out on purpose
---
```

Rules that make the stamp useful:
- **Never invent a date.** Stamp only what someone actually compared with the live system. An unverified file stays unstamped; say so in the audit rather than guess.
- **The router or the verify step reads it.** Add a drift check to the node that consumes the file: a heading on the live surface that is in neither list is new, so report it and ask before recommending a value; a listed heading that is missing or reads differently is stale, so trust the screen and name the stale row; an old `checked_on` (about six months) means expect drift.
- **The skill's main file says the convention exists**, in one sentence where it introduces its references, so a reader who opens a stamped file knows what to do with it.
- **Update the stamp with the content.** A review that changes a row bumps `checked_on` and `revision` in the same edit.
- Skip it for references that describe your own graph or ideas; a stamp on those is noise.
