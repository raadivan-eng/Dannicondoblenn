# Setup

One-time interview that turns this generic researcher into the user's own. The LLM asks the questions; `scripts/setup.py` writes and validates every file. Do not hand-write `config/*.md` during setup.

## Contents

- Install (before Claude Code)
- Setup interview
- Reconfigure

## Install (before Claude Code)

A teammate who got the folder (git clone, or the archive from `scripts/package.sh`) runs, from inside it:

```bash
scripts/install.sh                  # personal: your home folder's Claude Code skills
scripts/install.sh --project DIR    # one project: that repo's Claude Code skills
```

It copies the skill, links the `.agents/skills` lane for Codex and other harnesses, creates `.env` with mode 600, and keeps any existing `.env` and `config/` on upgrade. Needs Python 3.12+. Optional: `yt-dlp` (YouTube) and `node` (free X search with cookies). Then in Claude Code: `/content-researcher setup`.

## Setup interview

```
Setup progress:
- [ ] 1. init
- [ ] 2. Interview: purpose, niche, audience, language
- [ ] 3. Core sources
- [ ] 4. write-config
- [ ] 5. Keys (user edits .env)
- [ ] 6. check
- [ ] 7. Resume the original request
```

**1. Init.** `python3 "$SKILL_DIR/scripts/setup.py" init` (creates `.env` if it is missing; never overwrites).

**2. Purpose interview.** One `AskUserQuestion` call with these questions (on hosts without it, ask in one short message):

- *What is this researcher mainly for?* Options: Content ideas (`content-ideas`), Market and competitor watch (`market-watch`), Trend scouting (`trend-scouting`), Product feedback (`product-feedback`). "Other" becomes `custom`.
- *What language should reports be written in?* Options: English, Spanish, Portuguese.
- *How deep should a default run go?* Options: default (Recommended, 2-4 min), quick (about 1 min), deep (5+ min).
- *What time window by default?* Options: 30 days (Recommended), 14 days, 7 days.

Then ask in plain text, in one message: the core purpose in one or two sentences (the "main thing"), the niche in a few words (used for trending sweeps), who reads the output, angles to prioritize, topics to ignore, anything the report must always include (`deliverable_notes`, e.g. "end with 5 post hooks"), and where reports should be saved (default `~/Documents/ContentResearch`). Restate the purpose in one line and get a yes before moving on. This sentence steers every report.

**3. Core sources.** Ask for the subreddits, X accounts, YouTube channels, Instagram accounts, TikTok creators or hashtags, GitHub repos and websites they trust. If they are unsure, run 2-3 WebSearch queries for the niche, propose 3-5 per platform, and let them cut. Then ask which platforms to switch off entirely. Every platform has a toggle: `reddit`, `x`, `youtube`, `instagram`, `tiktok`, `github`, `hackernews` (all default on), and `polymarket` and `jobs` (company job postings; both default off).

**4. Write config.** Write the answers to a temp file outside the skill folder (e.g. `${TMPDIR:-/tmp}/content-researcher-answers.json`), with the shape of `config/answers.example.json` (keys: `purpose`, `purpose_type`, `niche`, `audience`, `language`, `angles`, `ignore`, `deliverable_notes`, `days`, `depth`, `output_dir`, `sources`, `toggles`), then run:

```bash
python3 "$SKILL_DIR/scripts/setup.py" write-config <answers.json>
```

Fix every `ERROR` line it prints and rerun, then delete the temp file. Add `--force` only when the user confirmed replacing an existing profile.

**5. Keys.** Never ask for a key in chat. Tell the user to open the file in their own editor (in Claude Code they can type `! nano <SKILL_DIR>/.env`, or use any editor) and fill in:

- **X**, one option: `AUTH_TOKEN` + `CT0` (free; from x.com browser cookies), or `XAI_API_KEY` (console.x.ai), or `X_BEARER_TOKEN` (developer.x.com).
- **OpenAI** (`OPENAI_API_KEY`, recommended): reranks results and transcribes videos without captions. Reddit works without it.
- **ScrapeCreators** (`SCRAPECREATORS_API_KEY`, optional): turns on Instagram, TikTok, the Meta Ad Library lane and backfills Reddit. 100 free calls.

Wait for them to say they are done. Skipping keys is fine: Reddit, YouTube, Hacker News and GitHub work without any.

**6. Check.** `python3 "$SKILL_DIR/scripts/setup.py" check`. Show the user its key and source lines as a short table. `INVALID` means the key was rejected: ask them to re-copy it. `unverified (network ...)` is not a failure. Pass on every `WARN` line in plain words (for example, no X key means reports will have no X data). End with `RESULT: OK` before research.

**7. Resume.** If setup interrupted a research or discover request, continue it now with SKILL.md section 2 or 3. Otherwise offer a first run on the niche.

## Reconfigure

For small changes, edit the files directly instead of rerunning the interview:

- Purpose, audience, angles, language, days, depth or output folder: edit `config/profile.md` (settings live as `- key: value` bullets under `## Settings`).
- Sources or toggles: edit `config/sources.md` (one bullet per item; toggles look like `- hackernews: on`).
- Keys: the user edits `.env` themselves (step 5).

Then run `python3 "$SKILL_DIR/scripts/setup.py" check --offline` (add a live `check` after key changes). For a full redo, rerun steps 2-6 and pass `--force` to `write-config`.
