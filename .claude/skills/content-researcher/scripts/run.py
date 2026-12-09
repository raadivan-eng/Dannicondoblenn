#!/usr/bin/env python3
"""Run one research pass with the researcher's profile and core sources applied.

Usage:
  run.py "TOPIC" --plan PLAN.json [--days N] [--depth quick|default|deep] [--x-handle H] [--meta-ads-page ID] [--native-search]
  run.py "A vs B" --compare COMPARE.json [...]  (comparison: per-entity targeting, see references/query-plan.md)
  run.py --discover [DOMAIN] [--days N]        (DOMAIN defaults to the profile niche)
  run.py "TOPIC" --mock                        (fixtures, no network; smoke test)
  run.py ... --dry-run                         (print the engine command, run nothing)

Creates RUN_DIR = <output_dir>/<YYYY-MM-DD>-<slug>/ holding plan.json, engine.md (the engine's
compact output) and the engine's raw file. Prints engine.md, then 'RUN_DIR=<path>' as the last line.
Exit codes: 0 ok, 1 engine failed, 2 bad input, 3 setup incomplete.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from datetime import date
from pathlib import Path

from skillconfig import ENGINE, ENV_FILE, SKILL_DIR, parse_profile, parse_sources, slugify


def load_plan(path: str) -> tuple[dict | None, str]:
    try:
        plan = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return None, f"plan {path}: {exc}"
    subs = plan.get("subqueries") if isinstance(plan, dict) else None
    if not isinstance(subs, list) or not 1 <= len(subs) <= 4:
        return None, "plan needs a 'subqueries' list with 1-4 entries"
    for i, sq in enumerate(subs):
        if not isinstance(sq, dict) or not str(sq.get("search_query", "")).strip():
            return None, f"plan subqueries[{i}] needs a non-empty 'search_query'"
        if not isinstance(sq.get("sources", []), list):
            return None, f"plan subqueries[{i}].sources must be a list"
    return plan, ""


VS = re.compile(r"\s(?:vs\.?|versus)\s", re.I)
COMPARE_FIELDS = {"x_handle", "x_related", "subreddits", "github_user", "github_repos", "context"}


def load_compare(path: str, core_subs: list[str], core_x: list[str]) -> tuple[dict | None, str]:
    """Validate a comparison plan {entity: {x_handle?, subreddits?, context, ...}} and add core sources to every entity."""
    try:
        plan = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return None, f"compare plan {path}: {exc}"
    if not isinstance(plan, dict) or len(plan) < 2:
        return None, "compare plan must map at least 2 entity names to targeting objects"
    for name, entry in plan.items():
        if not isinstance(entry, dict):
            return None, f"compare plan entry {name!r} must be an object"
        unknown = set(entry) - COMPARE_FIELDS
        if unknown:
            return None, f"compare plan entry {name!r} has unknown fields {sorted(unknown)}; allowed: {sorted(COMPARE_FIELDS)}"
        if not str(entry.get("context", "")).strip():
            return None, f"compare plan entry {name!r} needs a 'context' that disambiguates it (e.g. 'Make.com automation platform')"
        entry["subreddits"] = list(dict.fromkeys([*(entry.get("subreddits") or []), *core_subs]))
        entry["x_related"] = list(dict.fromkeys([*(entry.get("x_related") or []), *core_x]))
    return plan, ""


def next_run_dir(root: Path, label: str) -> Path:
    base = root / f"{date.today().isoformat()}-{slugify(label)}"
    run_dir, n = base, 2
    while run_dir.exists():
        run_dir, n = Path(f"{base}-{n}"), n + 1
    return run_dir


def clean_engine_output(text: str) -> str:
    """Drop upstream last30days formatting instructions; this skill's references/report-format.md replaces them."""
    text = text.split("# END OF last30days CANONICAL OUTPUT", 1)[0].rstrip().rstrip("-").rstrip()
    text = re.sub(r"<!-- EVIDENCE FOR SYNTHESIS:[^>]*-->",
                  "<!-- EVIDENCE FOR SYNTHESIS: read and synthesize per references/report-format.md; never paste -->", text)
    text = re.sub(r"<!-- PASS-THROUGH FOOTER:[^>]*-->",
                  "<!-- PASS-THROUGH FOOTER: copy the lines between these markers into the report -->", text)
    text = re.sub(r"^> \*\*SYNTHESIS CONTRACT.*(?:\n>.*)*\n?", "", text, flags=re.M)
    text = re.sub(r"[^.\n]*\bLAW \d+[^.\n]*\.?", "", text)
    return text + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("topic", nargs="*")
    ap.add_argument("--plan")
    ap.add_argument("--compare", help="comparison plan JSON for 'A vs B' topics (replaces --plan)")
    ap.add_argument("--discover", nargs="?", const="__niche__", default=None)
    ap.add_argument("--days", type=int)
    ap.add_argument("--depth", choices=("quick", "default", "deep"))
    ap.add_argument("--x-handle")
    ap.add_argument("--meta-ads-page", help="Ad Library page id when name resolution picks the wrong advertiser")
    ap.add_argument("--native-search", action="store_true", help="host agent has WebSearch; skip keyless web floor")
    ap.add_argument("--no-core-sources", action="store_true")
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if sys.version_info < (3, 12):
        print(f"ERROR python {sys.version.split()[0]} is too old; need 3.12+ (try: uv run --python 3.12 ...)")
        return 2
    profile, p_problems = parse_profile()
    if profile is None or not ENV_FILE.is_file():
        print("NEEDS_SETUP: run the SETUP.md interview first (scripts/setup.py status)")
        return 3
    blocking = [p for p in p_problems if "needs" in p]
    if blocking:
        print("\n".join(f"ERROR {p}" for p in blocking))
        return 2
    sources, s_problems = parse_sources()
    for p in s_problems:
        print(f"WARN sources.md {p}", file=sys.stderr)

    topic = " ".join(args.topic).strip()
    days = args.days or profile.days
    depth = args.depth or profile.depth
    cmd = [sys.executable, str(ENGINE)]

    if args.discover is not None:
        domain = profile.niche if args.discover == "__niche__" else args.discover
        label = f"discover-{domain}"
        cmd += ["--discover", domain]
    else:
        if not topic:
            print("ERROR give a topic, or use --discover")
            return 2
        is_vs = bool(VS.search(f" {topic} "))
        if is_vs and not args.compare and not args.mock:
            print("ERROR 'A vs B' topics: run one topic per entity in parallel, each with its own --plan, "
                  "or pass --compare COMPARE.json. The engine ignores --plan in comparison mode. "
                  "See references/query-plan.md, section Comparisons.")
            return 2
        if args.compare and not is_vs:
            print("ERROR --compare needs a topic written as 'A vs B'")
            return 2
        if not is_vs and not args.plan and not args.mock:
            print("ERROR --plan is required for topic runs (see references/query-plan.md)")
            return 2
        label = topic
        cmd.append(topic)

    use_core = not args.no_core_sources and args.discover is None
    compare = None
    if args.compare:
        compare, err = load_compare(
            args.compare,
            sources.lists["reddit"] if use_core else [],
            sources.lists["x"] if use_core else [],
        )
        if compare is None:
            print(f"ERROR {err}")
            return 2
    plan = None
    if args.plan and not args.compare:
        plan, err = load_plan(args.plan)
        if plan is None:
            print(f"ERROR {err}")
            return 2
    run_dir = next_run_dir(profile.output_dir, label)
    if plan is not None:
        cmd += ["--plan", str(run_dir / "plan.json")]
    if compare is not None:
        cmd += ["--competitors-plan", str(run_dir / "compare-plan.json")]

    cmd += ["--emit=compact", f"--save-dir={run_dir}", f"--days={days}"]
    if depth != "default":
        cmd.append(f"--{depth}")
    if args.mock:
        cmd.append("--mock")
    if args.x_handle:
        cmd.append(f"--x-handle={args.x_handle.lstrip('@')}")
    if args.meta_ads_page:
        cmd.append(f"--meta-ads-page={args.meta_ads_page}")

    lists = sources.lists
    if use_core and compare is None:
        for flag, key in (
            ("--subreddits", "reddit"),
            ("--x-related", "x"),
            ("--ig-creators", "instagram"),
            ("--tiktok-creators", "tiktok_creators"),
            ("--tiktok-hashtags", "tiktok_hashtags"),
            ("--github-repo", "github_repos"),
        ):
            if lists[key]:
                cmd.append(f"{flag}={','.join(lists[key])}")

    env = {**os.environ, "LAST30DAYS_CONFIG_DIR": str(SKILL_DIR)}
    off = [name for name, on in sources.toggles.items() if not on]
    if off:
        existing = [s for s in env.get("EXCLUDE_SOURCES", "").split(",") if s]
        env["EXCLUDE_SOURCES"] = ",".join(dict.fromkeys(existing + off))
    if args.native_search:
        env["LAST30DAYS_NATIVE_SEARCH"] = "1"

    if args.dry_run:
        print("EXCLUDE_SOURCES=" + env.get("EXCLUDE_SOURCES", ""))
        print(shlex.join(cmd))
        print(f"RUN_DIR={run_dir} (not created: dry run)")
        return 0

    run_dir.mkdir(parents=True)
    if plan is not None:
        (run_dir / "plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")
    if compare is not None:
        (run_dir / "compare-plan.json").write_text(json.dumps(compare, indent=2), encoding="utf-8")

    proc = subprocess.run(cmd, capture_output=True, text=True, env=env)
    (run_dir / "engine.md").write_text(proc.stdout, encoding="utf-8")
    (run_dir / "engine.stderr.txt").write_text(proc.stderr, encoding="utf-8")
    print(clean_engine_output(proc.stdout))
    m = re.search(r"^- Sources: [^(\n]*\(([^)\n]*)\)", proc.stdout, re.M)
    active = {s.strip() for s in m.group(1).split(",")} if m else set()
    if m and "X" not in active and sources.toggles.get("x", True):
        print("NOTE X returned no data this run (not configured or failed); say so in one line of the report.")
    if proc.returncode != 0:
        tail = "\n".join(proc.stderr.strip().splitlines()[-15:])
        print(f"ERROR engine exited {proc.returncode}. Last stderr lines:\n{tail}")
        print(f"RUN_DIR={run_dir}")
        return 1
    print(f"RUN_DIR={run_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
