#!/usr/bin/env python3
"""content-researcher setup: deterministic half of the SETUP.md interview.

Usage:
  setup.py status                     -> prints READY or NEEDS_SETUP (plus what is missing)
  setup.py init                       -> creates .env (chmod 600) from .env.example if missing
  setup.py write-config ANSWERS.json [--force]
                                      -> validates answers, renders config/profile.md + config/sources.md
  setup.py check [--offline]          -> validates config files, keys (live unless --offline) and engine sources

Exit codes: 0 ok, 1 validation problem, 2 usage error.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import date

from skillconfig import (
    DEPTHS,
    ENGINE,
    ENV_EXAMPLE,
    ENV_FILE,
    PROFILE_FILE,
    SKILL_DIR,
    SOURCE_SECTIONS,
    SOURCES_FILE,
    TOGGLES,
    parse_profile,
    parse_sources,
    read_env,
)

PURPOSES = {
    "content-ideas": "Find content angles, hooks and debates worth posting about",
    "market-watch": "Track competitors, launches, pricing and what customers complain about",
    "trend-scouting": "Spot rising topics in the niche before they go mainstream",
    "product-feedback": "Collect pain points, feature requests and praise for a product or category",
}

SECTION_TITLES = {v: k.title().replace("Tiktok", "TikTok").replace("Github", "GitHub") for k, v in SOURCE_SECTIONS.items()}
SECTION_TITLES["x"] = "X"
SECTION_TITLES["youtube"] = "YouTube"


def cmd_status() -> int:
    missing = []
    if not ENV_FILE.is_file():
        missing.append(".env")
    if not PROFILE_FILE.is_file():
        missing.append("config/profile.md")
    if not SOURCES_FILE.is_file():
        missing.append("config/sources.md")
    if missing:
        print("NEEDS_SETUP")
        print("missing: " + ", ".join(missing))
        return 0
    print("READY")
    return 0


def cmd_init() -> int:
    if ENV_FILE.exists():
        print(f".env already exists at {ENV_FILE} (left untouched)")
    else:
        shutil.copyfile(ENV_EXAMPLE, ENV_FILE)
        print(f"created {ENV_FILE}")
    if os.name != "nt":
        os.chmod(ENV_FILE, 0o600)
    print(f"edit keys with: ${{EDITOR:-nano}} {ENV_FILE}")
    return 0


def _as_list(value, field: str, errors: list[str]) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        value = [v.strip() for v in value.split(",")]
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        errors.append(f"{field} must be a list of strings")
        return []
    return [v.strip() for v in value if v.strip()]


def validate_answers(data: dict) -> tuple[dict, list[str]]:
    errors: list[str] = []
    out: dict = {}
    for key in ("purpose", "niche", "audience"):
        val = data.get(key)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"'{key}' is required (non-empty string)")
        out[key] = (val or "").strip() if isinstance(val, str) else ""
    ptype = data.get("purpose_type", "content-ideas")
    if ptype not in PURPOSES and ptype != "custom":
        errors.append(f"'purpose_type' must be one of {', '.join([*PURPOSES, 'custom'])}")
    out["purpose_type"] = ptype
    out["language"] = str(data.get("language") or "English").strip()
    out["deliverable_notes"] = str(data.get("deliverable_notes") or "").strip()
    out["angles"] = _as_list(data.get("angles"), "angles", errors)
    out["ignore"] = _as_list(data.get("ignore"), "ignore", errors)
    try:
        out["days"] = int(data.get("days", 30))
        if not 1 <= out["days"] <= 365:
            raise ValueError
    except (TypeError, ValueError):
        errors.append("'days' must be an integer between 1 and 365")
    out["depth"] = data.get("depth", "default")
    if out["depth"] not in DEPTHS:
        errors.append(f"'depth' must be one of {', '.join(DEPTHS)}")
    out["output_dir"] = str(data.get("output_dir") or "~/Documents/ContentResearch").strip()

    sources = data.get("sources") or {}
    if not isinstance(sources, dict):
        errors.append("'sources' must be an object")
        sources = {}
    unknown = set(sources) - set(SOURCE_SECTIONS.values())
    if unknown:
        errors.append(f"unknown source keys: {', '.join(sorted(unknown))}; use {', '.join(SOURCE_SECTIONS.values())}")
    out["sources"] = {k: _as_list(sources.get(k), f"sources.{k}", errors) for k in SOURCE_SECTIONS.values()}

    toggles = data.get("toggles") or {}
    out["toggles"] = {name: name not in ("polymarket", "jobs") for name in TOGGLES}
    for k, v in toggles.items():
        if k not in TOGGLES or not isinstance(v, bool):
            errors.append(f"toggle '{k}' must be one of {', '.join(TOGGLES)} with a true/false value")
            continue
        out["toggles"][k] = v
    return out, errors


def render_profile(a: dict) -> str:
    lines = [
        "# Researcher profile",
        "",
        f"Generated by setup on {date.today().isoformat()}. Edit freely; `scripts/setup.py check --offline` validates it.",
        "",
        "## Core purpose",
        "",
        a["purpose"],
        "",
        f"Purpose type: {a['purpose_type']}"
        + (f" ({PURPOSES[a['purpose_type']]})" if a["purpose_type"] in PURPOSES else ""),
        "",
        "## Audience",
        "",
        a["audience"],
        "",
        "## Angles to prioritize",
        "",
        *([f"- {x}" for x in a["angles"]] or ["- (none yet)"]),
        "",
        "## Ignore",
        "",
        *([f"- {x}" for x in a["ignore"]] or ["- (nothing)"]),
        "",
        "## Deliverable notes",
        "",
        a["deliverable_notes"] or "(none: use the default section for the purpose type in references/report-format.md)",
        "",
        "## Settings",
        "",
        f"- niche: {a['niche']}",
        f"- language: {a['language']}",
        f"- purpose_type: {a['purpose_type']}",
        f"- days: {a['days']}",
        f"- depth: {a['depth']}",
        f"- output_dir: {a['output_dir']}",
        "",
    ]
    return "\n".join(lines)


def render_sources(a: dict) -> str:
    prefix = {"reddit": "r/", "x": "@", "instagram": "@", "tiktok_creators": "@", "tiktok_hashtags": "#"}
    lines = [
        "# Core sources",
        "",
        "Searched on every run in addition to keyword search. One item per bullet; text after the first word is a note.",
        "YouTube channels and websites steer the query plan and web supplements; the rest are passed to the engine directly.",
        "",
    ]
    for key in SOURCE_SECTIONS.values():
        lines.append(f"## {SECTION_TITLES[key]}")
        lines.append("")
        lines.extend(f"- {prefix.get(key, '')}{item}" for item in a["sources"][key])
        lines.append("")
    lines.append("## Toggles")
    lines.append("")
    for k, v in a["toggles"].items():
        lines.append(f"- {k}: {'on' if v else 'off'}")
    lines.append("")
    return "\n".join(lines)


def cmd_write_config(path: str, force: bool) -> int:
    try:
        data = json.loads(open(path, encoding="utf-8").read())
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR cannot read answers JSON: {exc}")
        return 2
    answers, errors = validate_answers(data)
    if errors:
        for e in errors:
            print(f"ERROR {e}")
        return 1
    existing = [p for p in (PROFILE_FILE, SOURCES_FILE) if p.exists()]
    if existing and not force:
        print("ERROR config already exists: " + ", ".join(str(p) for p in existing) + " (pass --force to overwrite)")
        return 1
    PROFILE_FILE.parent.mkdir(parents=True, exist_ok=True)
    PROFILE_FILE.write_text(render_profile(answers), encoding="utf-8")
    SOURCES_FILE.write_text(render_sources(answers), encoding="utf-8")
    print(f"wrote {PROFILE_FILE}")
    print(f"wrote {SOURCES_FILE}")
    return 0


def _probe(url: str, token: str) -> str:
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "User-Agent": "content-researcher"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return "valid" if resp.status == 200 else f"http {resp.status}"
    except urllib.error.HTTPError as exc:
        return "INVALID (rejected)" if exc.code in (401, 403) else f"unverified (http {exc.code})"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return f"unverified (network: {getattr(exc, 'reason', exc)})"


def cmd_check(offline: bool) -> int:
    ok = True
    print(f"skill dir: {SKILL_DIR}")
    py_ok = sys.version_info >= (3, 12)
    ok &= py_ok
    print(f"python: {sys.version.split()[0]} {'ok' if py_ok else 'TOO OLD (need 3.12+)'}")
    for binary, why in (("yt-dlp", "YouTube search + transcripts"), ("node", "free X search via cookies")):
        print(f"{binary}: {'found' if shutil.which(binary) else 'missing'} ({why})")

    profile, p_problems = parse_profile()
    sources, s_problems = parse_sources()
    for p in p_problems + s_problems:
        print(f"CONFIG {p}")
    ok &= not any("missing" in p or "needs" in p or "must" in p for p in p_problems + s_problems)
    if profile:
        print(f"profile: niche='{profile.niche}' days={profile.days} depth={profile.depth} output={profile.output_dir}")
    counts = ", ".join(f"{k}={len(v)}" for k, v in sources.lists.items() if v) or "none"
    print(f"core sources: {counts}")
    print("toggles: " + ", ".join(f"{k}={'on' if v else 'off'}" for k, v in sources.toggles.items()))

    if not ENV_FILE.is_file():
        print("ERROR .env missing; run: setup.py init")
        return 1
    if os.name != "nt" and ENV_FILE.stat().st_mode & 0o077:
        os.chmod(ENV_FILE, 0o600)
        print("fixed .env permissions to 600")
    env = read_env()
    x_modes = [
        name
        for name, present in (
            ("cookies", env.get("AUTH_TOKEN") and env.get("CT0")),
            ("xai", env.get("XAI_API_KEY")),
            ("x-api", env.get("X_BEARER_TOKEN")),
        )
        if present
    ]
    rows = [
        ("X", "+".join(x_modes) or "MISSING (set AUTH_TOKEN+CT0, XAI_API_KEY or X_BEARER_TOKEN)"),
        ("OpenAI (rerank + transcription)", "set" if env.get("OPENAI_API_KEY") else "not set (optional)"),
        ("Instagram/TikTok (ScrapeCreators)", "set" if env.get("SCRAPECREATORS_API_KEY") else "not set (IG/TikTok off)"),
    ]
    if not offline:
        if env.get("XAI_API_KEY"):
            rows[0] = ("X", rows[0][1] + "; xai key " + _probe("https://api.x.ai/v1/models", env["XAI_API_KEY"]))
        if env.get("OPENAI_API_KEY"):
            rows[1] = ("OpenAI (rerank + transcription)", _probe("https://api.openai.com/v1/models", env["OPENAI_API_KEY"]))
    for name, state in rows:
        print(f"key {name}: {state}")
        if "INVALID" in state:
            ok = False
    if not x_modes and sources.toggles.get("x", True):
        print("WARN no X credential: reports will have no X/Twitter data until one is added to .env")

    run_env = {**os.environ, "LAST30DAYS_CONFIG_DIR": str(SKILL_DIR)}
    try:
        proc = subprocess.run(
            [sys.executable, str(ENGINE), "--diagnose"], capture_output=True, text=True, timeout=90, env=run_env
        )
        diag = json.loads(proc.stdout)
        live = [s for s in diag.get("available_sources", []) if sources.toggles.get(s, True)]
        print("engine sources live (after toggles): " + (", ".join(live) or "NONE"))
        if not live:
            ok = False
    except (subprocess.TimeoutExpired, json.JSONDecodeError, OSError) as exc:
        print(f"ERROR engine --diagnose failed: {exc}")
        ok = False
    print("RESULT: " + ("OK" if ok else "PROBLEMS FOUND"))
    return 0 if ok else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("init")
    wc = sub.add_parser("write-config")
    wc.add_argument("answers")
    wc.add_argument("--force", action="store_true")
    ck = sub.add_parser("check")
    ck.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    if args.cmd == "status":
        return cmd_status()
    if args.cmd == "init":
        return cmd_init()
    if args.cmd == "write-config":
        return cmd_write_config(args.answers, args.force)
    return cmd_check(args.offline)


if __name__ == "__main__":
    sys.exit(main())
