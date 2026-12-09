#!/usr/bin/env python3
"""Check a synthesized report against the evidence it was built from.

Usage:
  check_report.py RUN_DIR [--also OTHER_RUN_DIR ...] [--report RUN_DIR/report.md] [--min-citations 3]

Evidence = every *.md in RUN_DIR (and each --also dir, for per-entity comparison runs) except the report itself (engine.md, the engine raw file)
plus RUN_DIR/web-urls.txt (one URL per line, from WebSearch supplements).

Fails (exit 1) when:
  - a link in the report points to a URL that appears nowhere in the evidence (fabricated or mangled)
  - the raw evidence block was pasted instead of synthesized ('### 1. ... (score N, ...')
  - fewer than --min-citations distinct cited URLs
  - an empty link like [name]()
  - the engine's PASS-THROUGH FOOTER (emoji tree) is missing
Warns (no fail) on em dashes outside quoted lines.
Prints one line per problem, then 'RESULT: PASS' or 'RESULT: FAIL'.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]*)\)")
BARE_URL = re.compile(r"(?<![(\[])https?://[^\s)\]>\"']+")
DUMP = re.compile(r"^#{2,3}\s*\d+\.\s.*\(score\s+\d+", re.MULTILINE)


def norm(url: str) -> str:
    url = url.strip().rstrip(".,;:")
    url = re.sub(r"^https?://", "", url, flags=re.I)
    url = re.sub(r"^(www\.|old\.|m\.|mobile\.)", "", url, flags=re.I)
    url = url.replace("twitter.com/", "x.com/")
    return url.split("#")[0].rstrip("/").lower()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir")
    ap.add_argument("--also", action="append", default=[], help="extra run dir whose evidence counts (comparisons)")
    ap.add_argument("--report")
    ap.add_argument("--min-citations", type=int, default=3)
    args = ap.parse_args()

    run_dir = Path(args.run_dir).expanduser()
    report_path = Path(args.report).expanduser() if args.report else run_dir / "report.md"
    if not report_path.is_file():
        print(f"ERROR report not found: {report_path}")
        print("RESULT: FAIL")
        return 1
    report = report_path.read_text(encoding="utf-8")

    evidence_text = ""
    for d in [run_dir, *(Path(a).expanduser() for a in args.also)]:
        for p in sorted(d.glob("*.md")):
            if p.resolve() != report_path.resolve():
                evidence_text += p.read_text(encoding="utf-8", errors="replace") + "\n"
        web = d / "web-urls.txt"
        if web.is_file():
            evidence_text += web.read_text(encoding="utf-8") + "\n"
    if not evidence_text.strip():
        print(f"ERROR no evidence files in {run_dir}")
        print("RESULT: FAIL")
        return 1

    known = {norm(u) for u in re.findall(r"https?://[^\s)\]>\"'|]+", evidence_text)}
    # Accept profile-level links (x.com/handle, reddit.com/r/sub) when the evidence cites deeper URLs under them.
    # Generic path stems ("reddit.com/r", "x.com/i/status") never count as a profile link.
    generic = {"r", "u", "user", "status", "comments", "watch", "p", "reel", "reels", "i", "search", "video", "shorts"}
    prefixes = set()
    for k in known:
        parts = k.split("/")
        for i in range(2, len(parts)):
            if parts[i - 1] not in generic:
                prefixes.add("/".join(parts[:i]))

    problems: list[str] = []
    cited: set[str] = set()
    for text, url in LINK.findall(report):
        if not url:
            problems.append(f"empty link: [{text}]()")
            continue
        if not url.lower().startswith("http"):
            continue
        n = norm(url)
        cited.add(n)
        if n not in known and n not in prefixes:
            problems.append(f"unverified URL (not in evidence): {url}  [{text}]")
    for url in BARE_URL.findall(LINK.sub("", report)):
        n = norm(url)
        cited.add(n)
        if n not in known and n not in prefixes:
            problems.append(f"unverified bare URL (not in evidence): {url}")
    if "PASS-THROUGH FOOTER" in evidence_text and "└─" not in report:
        problems.append("engine footer missing: copy the PASS-THROUGH FOOTER block (emoji tree) into the report")
    dashes = sum(line.count("\u2014") for line in report.splitlines() if not line.lstrip().startswith(">") and "\"" not in line)
    if dashes:
        print(f"WARN {dashes} em dash(es) outside quotes; report-format.md asks for ' - ' instead")
    if DUMP.search(report):
        problems.append("raw evidence cluster pasted ('### N. ... (score N, ...)'); synthesize it instead")
    if len(cited) < args.min_citations:
        problems.append(f"only {len(cited)} distinct cited URLs; need at least {args.min_citations}")

    for p in problems:
        print(p)
    print(f"cited={len(cited)} evidence_urls={len(known)}")
    print("RESULT: " + ("FAIL" if problems else "PASS"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
