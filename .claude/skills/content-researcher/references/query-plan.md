# Query plan

You are the planner. Each subquery searches only the sources you list for it. Depth changes how much of the plan runs: at `quick` the engine keeps only the first subquery and its first couple of sources, so put the most important ones first, and use `--depth default` or deeper for comparisons and multi-angle topics. A `jobs` source may be added for company topics; it is off unless toggled on.

## Contents

- Shape
- Rules
- Comparisons
- Using the profile
- Intent mappings

## Shape

```json
{
  "intent": "opinion",
  "freshness_mode": "balanced_recent",
  "cluster_mode": "debate",
  "subqueries": [
    {
      "label": "primary",
      "search_query": "claude code skills",
      "ranking_query": "What are people saying about Claude Code skills?",
      "sources": ["reddit", "x", "youtube", "tiktok", "instagram", "hackernews", "github"],
      "weight": 1.0
    },
    {
      "label": "roi",
      "search_query": "claude code skills productivity results",
      "ranking_query": "What results do teams report from Claude Code skills?",
      "sources": ["reddit", "youtube", "x"],
      "weight": 0.7
    }
  ]
}
```

## Rules

- 1-4 subqueries. Primary weight 1.0, secondary 0.6-0.8, peripheral 0.3-0.5.
- The **primary** subquery lists every normal source: `reddit`, `x`, `youtube`, `tiktok`, `instagram`, `hackernews`, `polymarket`, plus `github` for software topics. Unconfigured ones are skipped by the engine, and toggled-off ones are excluded by `run.py`. Secondary subqueries may target a few platforms.
- Optional sources, only when they fit: `meta_ads` (a brand's live Facebook/Instagram ad creatives; needs ScrapeCreators; one brand per run), `threads`, `bluesky`, `grounding` (needs a web search key).
- `search_query`: short and keyword-heavy, phrased the way posts are titled. `ranking_query`: a natural question.
- Never put time words in `search_query` ("last 30 days", "recent", month names, years) or meta words ("news", "updates").
- Keep exact proper nouns. Anchor names that collide with other people or common words to their company or domain in **every** subquery and in the `ranking_query` (`"tella screen recorder"`, not `"tella"`).
- How-to topics: favor YouTube and Reddit. Predictions: include Polymarket.

## Comparisons

A topic written as "A vs B" makes the engine ignore `--plan`, so `run.py` refuses it. Use one of these:

**Default: one run per entity, in parallel.** Neither run needs the other, so launch them together (two background Bash calls in Claude Code). Each gets its own normal plan; anchor every subquery to the entity and the category (`"make.com automation"`, never bare `"make"`), and add a subquery about the rival (`"switched from make.com to n8n"`) so head-to-head posts surface. Write the report into the first RUN_DIR and check it with `check_report.py <RUN_DIR_A> --also <RUN_DIR_B>`.

**Fallback: engine comparison mode.** `run.py "<A> vs <B>" --compare <file>` with a per-entity plan. The engine then plans each side itself, which needs `OPENAI_API_KEY` (or another LLM key) in `.env`; without one it searches only Reddit and Hacker News with the bare names.

```json
{
  "n8n": {"x_handle": "n8n_io", "subreddits": ["n8n"], "context": "n8n workflow automation tool"},
  "Make.com": {"x_handle": "make_hq", "context": "Make.com (formerly Integromat) automation platform"}
}
```

- Keys are the entity names exactly as written in the topic. Write the topic with unambiguous names (`n8n vs Make.com`, not `n8n vs Make`): the engine searches the bare name.
- `context` is required and disambiguates the entity. Optional fields: `x_handle`, `x_related`, `subreddits`, `github_user`, `github_repos`.
- `run.py` adds the core subreddits and X accounts from sources.md to every entity.

## Using the profile

- Turn the profile's **angles** into secondary subqueries when they fit the topic (an angle like "real ROI numbers" becomes a `<topic> results` subquery).
- Leave out anything on the **ignore** list.
- Core sources from `config/sources.md` are added by `run.py` automatically (subreddits, X accounts, Instagram and TikTok creators, GitHub repos). Do not repeat them in the plan.
- YouTube channels and websites from sources.md are not engine flags. Use them in the WebSearch supplements (`site:` queries) and mention their names in a subquery when the topic is clearly in their lane.

## Intent mappings

| intent | freshness_mode | cluster_mode |
|---|---|---|
| breaking_news | strict_recent | story |
| prediction | strict_recent | market |
| comparison, opinion | balanced_recent | debate |
| how_to | evergreen_ok | workflow |
| concept | evergreen_ok | none |
| product, factual, other | balanced_recent | none |
