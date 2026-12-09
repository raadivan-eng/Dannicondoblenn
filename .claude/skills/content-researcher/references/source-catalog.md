---
checked_on: 2026-10-03
checked_against: bundled engine source (last30days v3.26.0, scripts/lib/env.py, pipeline.py, instagram.py, meta_ads.py) and its CHANGELOG; Meta Muse / Meta Model API public coverage as of 2026-10-03
revision: 1
---

# Source catalog

What each source needs and costs. This file copies outside systems, so it carries a `checked_on` stamp: if it is about six months old, or `setup.py check` / the engine disagrees with a row, trust the engine and name the stale row.

## Contents

- Sources and keys
- Instagram and Meta options
- Upgrading the engine

## Sources and keys

| Source | Needs | Notes |
|---|---|---|
| Reddit | nothing | Keyless site search, listings and comments. `SCRAPECREATORS_API_KEY` backfills thin results (spends credits). |
| X | one of `AUTH_TOKEN`+`CT0` (free, browser cookies, needs `node`), `XAI_API_KEY`, `X_BEARER_TOKEN` | When several are set, cookies are tried first. Core X accounts go in as `--x-related`. |
| YouTube | `yt-dlp` on PATH | Search, transcripts, comments. |
| Hacker News | nothing | Toggle in sources.md. |
| GitHub | `gh` login or a GitHub token | Repo activity; core repos go in as `--github-repo`. |
| Polymarket | nothing | Off by default (unreachable from some networks); toggle in sources.md. |
| Instagram, TikTok | `SCRAPECREATORS_API_KEY` | Keyword reels/videos plus named creators (`--ig-creators`, `--tiktok-creators`). Comments come from `INCLUDE_SOURCES` in `.env`. 100 free calls, then pay as you go. |
| Meta Ads | `SCRAPECREATORS_API_KEY` | What a brand pays to say on Facebook/Instagram (Ad Library). Request `meta_ads` in a plan subquery for brand topics; pass `--meta-ads-page <id>` if it resolves the wrong advertiser. Country: `LAST30DAYS_META_ADS_COUNTRY`. |
| Web | host WebSearch (default) or `BRAVE_API_KEY` / `PARALLEL_API_KEY` / `OPENROUTER_API_KEY` | `run.py --native-search` tells the engine the host does web search itself. |
| LLM rerank + transcription | `OPENAI_API_KEY` (or `GROQ_API_KEY` for free transcription) | Optional. Without it the engine ranks locally and skips caption-less videos. |

## Instagram and Meta options

- **ScrapeCreators** (built in): the only Instagram path the engine supports. Public reels by keyword or creator, with captions and comments.
- **Meta Ad Library** (built in, `meta_ads`): paid creatives only, not organic posts.
- **Meta Muse** (consumer agent): reads the user's own Instagram through Accounts Center. There is no developer API, so it cannot be scripted from this skill.
- **Meta Model API / Muse Spark** (US-only public preview): a paid model API. Inside meta.ai, Muse Spark has a `content_search` tool over Instagram, Threads and Facebook posts the user can see, created on or after 2025-01-01. Exposure of that tool through the developer API was not confirmed; test it before building an adapter.
- **Meta Content Library**: for vetted academic and non-profit researchers only.

## Upgrading the engine

The engine is copied from github.com/mvanhorn/last30days-skill (`skills/last30days/scripts/`). To upgrade, copy a newer release's `last30days.py`, `store.py` and `lib/` over these, run `scripts/setup.py check`, do one mock run (`scripts/run.py "test" --mock`), check the CHANGELOG for renamed flags used by `run.py` (`--plan`, `--subreddits`, `--x-related`, `--ig-creators`, `--tiktok-creators`, `--tiktok-hashtags`, `--github-repo`, `--meta-ads-page`, `--discover`), then update this stamp.
