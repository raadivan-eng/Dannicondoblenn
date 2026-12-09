#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Check a skill directory against the mechanical rules of Anthropic's skill authoring best practices.

Usage: uv run scripts/lint_skill.py <skill-dir>        lint one skill, including its lane mirrors
       uv run scripts/lint_skill.py --lanes <base>     check every skill in <base>/.claude/skills, .agents/skills and .codex/skills
       (python3 works too; stdlib only)

Covers only what a script can decide: frontmatter limits, body length, broken or orphaned
file references, reference depth, tables of contents, path style, time-sensitive wording,
stale verification stamps, eval count, and lane parity: a skill installed for Claude Code
(.claude/skills) must have an identical copy for Codex/agent harnesses (.agents/skills or
.codex/skills) under the same base, and vice versa. A symlink counts as identical. Judgment calls (conciseness, degrees of freedom,
terminology, example quality) stay with the reviewer; see references/skill-authoring.md.

Exit code: 0 when there are no errors (warnings allowed), 1 when any error is found, 2 on bad usage.
"""

import json
import os
import re
import sys
from datetime import date
from pathlib import Path

# Limits from the SKILL.md frontmatter spec and the "Token budgets" guidance.
NAME_MAX = 64
DESCRIPTION_MAX = 1024
BODY_MAX_LINES = 500
# Reference files longer than this need a table of contents so a partial read (head -100) still shows their scope.
TOC_THRESHOLD_LINES = 100
# How far into a reference file a "Contents" heading may appear and still count as "at the top".
TOC_SEARCH_LINES = 40
# Stamped references older than this are treated as likely drifted (matches the staleness-stamp convention).
STAMP_MAX_AGE_DAYS = 180
MIN_EVALS = 3

RESERVED_WORDS = ("anthropic", "claude")
XML_TAG = re.compile(r"<\s*/?\s*[A-Za-z][\w:-]*[^>]*>")
FIRST_OR_SECOND_PERSON = re.compile(r"(^\s*use this to\b)|\b(I|I'm|I'll|we|our|you|your|my)\b")
WHEN_CLAUSE = re.compile(r"\b(use (it |this )?(when|whenever|for|if)|when the user|trigger)", re.I)
# Bundled-file mentions such as references/x.md, scripts/y.py, evals/evals.json, or a bare FORMS.md.
# Absolute paths (~/..., /tmp/...) point outside the skill, so a match may not start after "/", "." or "~".
FILE_MENTION = re.compile(r"(?<![\w/.~-])((?:\.{1,2}/)*(?:[\w-]+/)*[\w.-]+\.(?:md|py|sh|js|ts|json|yaml|yml|txt|csv))(?![\w/])")
DIR_MENTION = re.compile(r"(?<![\w./-])((?:[\w-]+/)+)(?![\w.-])")
# Packaging and lock files support scripts; nobody needs SKILL.md to point at them.
SUPPORT_FILES = {"pyproject.toml", "package.json", "requirements.txt", "LICENSE", "LICENSE.txt"}
LOCKFILE_SUFFIXES = (".lock", "-lock.json", "-lock.yaml")
# Harness metadata read by the harness itself, never by Claude through SKILL.md (Codex: agents/openai.yaml).
HARNESS_METADATA = {"agents/openai.yaml"}
SKIP_DIRS = {"__pycache__", "node_modules"}
# Skill lanes: Claude Code reads .claude/skills; Codex and other agent harnesses read .agents/skills or .codex/skills.
CLAUDE_LANE = ".claude/skills"
OTHER_LANES = (".agents/skills", ".codex/skills")
LANES = (CLAUDE_LANE, *OTHER_LANES)
# How many differing files to name before summarizing; enough to locate the drift without flooding the report.
MAX_DIFFS_SHOWN = 6
WINDOWS_PATH = re.compile(r"\b[\w-]+\\[\w-]+(?:\\[\w.-]+)*\.\w{1,4}\b")
TIME_SENSITIVE = re.compile(
    r"\b(before|after|until|since|as of)\s+(january|february|march|april|may|june|july|august|september|"
    r"october|november|december)?\s*20\d\d\b|\b(currently|right now|at the time of writing|newer than)\b",
    re.I,
)
# A home-lane path inside a skill breaks lane parity: the .claude and .codex copies would need different text.
HARDCODED_LANE = re.compile(r"(~|\$HOME|/home/[^/\s]+|/Users/[^/\s]+)/\.(claude|codex|agents)/skills/[\w.-]+")
# English or Spanish: several skills are written for Spanish-speaking users.
TOC_HEADING = re.compile(r"^#{1,3}\s*((table of )?contents|tabla de contenidos?|contenidos?|[íi]ndice)\b", re.I)
FENCE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE = re.compile(r"`[^`]*`")


class Report:
    def __init__(self) -> None:
        self.items: list[tuple[str, str, str]] = []

    def error(self, where: str, msg: str) -> None:
        self.items.append(("ERROR", where, msg))

    def warn(self, where: str, msg: str) -> None:
        self.items.append(("WARN", where, msg))

    @property
    def errors(self) -> int:
        return sum(1 for level, _, _ in self.items if level == "ERROR")


def split_frontmatter(text: str) -> tuple[dict[str, str], str, int] | None:
    """Return (fields, body, body_start_line) for a file that opens with a --- block, else None.

    Handles plain `key: value` lines plus folded/literal (`>`/`|`) and indented continuation values,
    which covers skill frontmatter without needing PyYAML.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return None
    fields: dict[str, str] = {}
    key = None
    for line in lines[1:end]:
        match = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if match and not line.startswith((" ", "\t")):
            key, value = match.group(1), match.group(2).strip()
            fields[key] = "" if value in (">", "|", ">-", "|-") else value.strip("'\"")
        elif key and line.strip():
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields, "\n".join(lines[end + 1 :]), end + 2


def prose_lines(text: str, first_line: int = 1):
    """Yield (line_number, line) outside fenced code blocks; examples in fences are allowed to show bad patterns."""
    in_fence = False
    for offset, line in enumerate(text.splitlines()):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield first_line + offset, line


def mentioned_files(text: str) -> set[str]:
    return {re.sub(r"^(\.{1,2}/)+", "", m.group(1)) for m in FILE_MENTION.finditer(text)}


def mentioned_dirs(text: str) -> set[str]:
    return {m.group(1) for m in DIR_MENTION.finditer(text)}


def same_file(rel: str, mention: str) -> bool:
    """True when a mention names this bundled file: exact relative path, or a path suffix on a '/' boundary."""
    return rel == mention or rel.endswith("/" + mention)


def check_frontmatter(skill_dir: Path, fields: dict[str, str], report: Report) -> None:
    where = "SKILL.md:frontmatter"
    name = fields.get("name", "")
    if not name:
        report.error(where, "missing `name`.")
    else:
        if len(name) > NAME_MAX:
            report.error(where, f"`name` is {len(name)} chars; the limit is {NAME_MAX}.")
        if not re.fullmatch(r"[a-z0-9-]+", name):
            report.error(where, f"`name` '{name}' may contain only lowercase letters, numbers and hyphens.")
        for word in RESERVED_WORDS:
            if word in name.lower():
                report.error(where, f"`name` '{name}' contains the reserved word '{word}'.")
        if name != skill_dir.name:
            report.warn(where, f"`name` '{name}' differs from the directory name '{skill_dir.name}'.")
        if name in {"helper", "utils", "tools", "documents", "data", "files"}:
            report.warn(where, f"`name` '{name}' is too generic to route on; name the activity (e.g. processing-pdfs).")

    description = fields.get("description", "")
    if not description:
        report.error(where, "missing or empty `description`; it is the only text Claude sees when choosing a skill.")
        return
    if len(description) > DESCRIPTION_MAX:
        report.error(where, f"`description` is {len(description)} chars; the limit is {DESCRIPTION_MAX}.")
    if XML_TAG.search(description) or XML_TAG.search(name):
        report.error(where, "`name`/`description` must not contain XML tags.")
    # Quoted user phrases ("my video is huge") are trigger terms, not the description's own voice.
    person = FIRST_OR_SECOND_PERSON.search(re.sub(r"[\"“][^\"”]*[\"”]", "", description))
    if person:
        report.warn(where, f"`description` uses '{person.group(0).strip()}'; write it in third person ('Processes Excel files…'), since it is injected into the system prompt.")
    if not WHEN_CLAUSE.search(description):
        report.warn(where, "`description` says what the skill does but not when to use it; add 'Use when …' with trigger terms.")
    if len(description) < 80:
        report.warn(where, f"`description` is only {len(description)} chars; vague descriptions lose to 100+ competing skills.")


def check_markdown_file(path: Path, rel: str, text: str, first_line: int, report: Report) -> None:
    # Checked on every line, code blocks included: a hardcoded lane path in a command is the usual case.
    for offset, line in enumerate(text.splitlines()):
        lane_path = HARDCODED_LANE.search(line)
        if lane_path:
            report.warn(
                f"{rel}:{first_line + offset}",
                f"hardcodes the harness path '{lane_path.group(0)}'; lane copies must be identical, so refer to bundled files "
                "relative to this skill's folder and to other skills by name.",
            )
    for line_no, line in prose_lines(text, first_line):
        if WINDOWS_PATH.search(line):
            report.warn(f"{rel}:{line_no}", f"backslash path '{WINDOWS_PATH.search(line).group(0)}'; use forward slashes.")
        # Inline code spans hold quoted examples (often of the bad pattern), like fenced blocks do.
        hit = TIME_SENSITIVE.search(INLINE_CODE.sub("", line))
        if hit:
            report.warn(
                f"{rel}:{line_no}",
                f"time-sensitive wording '{hit.group(0).strip()}'; state the current method and move history to an 'Old patterns' section, or stamp the file.",
            )


def check_stamp(rel: str, fields: dict[str, str], report: Report) -> None:
    checked_on = fields.get("checked_on")
    if not checked_on:
        return
    try:
        age = (date.today() - date.fromisoformat(checked_on.split()[0])).days
    except ValueError:
        report.error(f"{rel}:frontmatter", f"`checked_on: {checked_on}` is not an ISO date (YYYY-MM-DD).")
        return
    if age > STAMP_MAX_AGE_DAYS:
        report.warn(f"{rel}:frontmatter", f"verified {age} days ago (`checked_on: {checked_on}`); expect drift and re-check against `checked_against`.")
    if "checked_against" not in fields:
        report.warn(f"{rel}:frontmatter", "has `checked_on` but no `checked_against`; say what it was compared with.")


def tree_files(root: Path) -> dict[str, Path]:
    """Map relative path → file for everything a harness would load (hidden and cache dirs excluded)."""
    files = {}
    for path in root.rglob("*"):
        parts = path.relative_to(root).parts
        if path.is_file() and not any(part.startswith(".") or part in SKIP_DIRS for part in parts):
            files[path.relative_to(root).as_posix()] = path
    return files


def tree_diff(a: Path, b: Path) -> list[str]:
    """Relative paths that are missing on one side or differ in content; empty when the trees are identical."""
    if a.resolve() == b.resolve():
        return []
    fa, fb = tree_files(a), tree_files(b)
    diffs = [f"{rel} (only in one copy)" for rel in sorted(fa.keys() ^ fb.keys())]
    diffs += [rel for rel in sorted(fa.keys() & fb.keys()) if fa[rel].read_bytes() != fb[rel].read_bytes()]
    return diffs


def newest_mtime(root: Path) -> float:
    return max((p.stat().st_mtime for p in tree_files(root).values()), default=0.0)


def lane_of(skill_dir: Path) -> tuple[Path, str] | None:
    """Return (base, lane) when skill_dir sits at <base>/<lane>/<name>; None for templates or scratch copies."""
    for lane in LANES:
        lane_dir = skill_dir.parent
        if lane_dir.as_posix().endswith("/" + lane):
            return lane_dir.parent.parent, lane
    return None


def check_lanes(skill_dir: Path, report: Report) -> None:
    found = lane_of(skill_dir)
    if found is None:
        return
    base, lane = found
    name = skill_dir.name
    where = f"lanes:{name}"
    copies = {other: base / other / name for other in LANES if (base / other / name / "SKILL.md").is_file()}
    copies.setdefault(lane, skill_dir)
    if CLAUDE_LANE not in copies:
        report.error(where, f"no copy in {base / CLAUDE_LANE / name}; Claude Code won't see this skill. Mirror it there (symlink or exact copy).")
    if not any(other in copies for other in OTHER_LANES):
        targets = " or ".join(str(base / other / name) for other in OTHER_LANES)
        report.error(where, f"no copy in {targets}; Codex and other agent harnesses won't see this skill. Mirror it there (symlink or exact copy).")
    for other, path in copies.items():
        if other == lane:
            continue
        diffs = tree_diff(skill_dir, path)
        if diffs:
            newer = lane if newest_mtime(skill_dir) >= newest_mtime(path) else other
            shown = ", ".join(diffs[:MAX_DIFFS_SHOWN]) + (f" and {len(diffs) - MAX_DIFFS_SHOWN} more" if len(diffs) > MAX_DIFFS_SHOWN else "")
            report.error(where, f"{lane} and {other} copies differ: {shown}. Most recently edited: {newer}. Make them identical (a symlink keeps them that way).")


def sweep_lanes(base: Path) -> Report:
    """Check every skill found in any lane under base, plus broken symlinks in the lanes."""
    report = Report()
    names: set[str] = set()
    for lane in LANES:
        root = base / lane
        if not root.is_dir():
            continue
        for entry in sorted(root.iterdir()):
            if entry.name.startswith("."):
                continue
            if entry.is_symlink() and not entry.exists():
                report.error(f"{lane}/{entry.name}", f"broken symlink -> {os.readlink(entry)}; remove it or restore its target.")
            elif (entry / "SKILL.md").is_file():
                names.add(entry.name)
    for name in sorted(names):
        start = next(base / lane / name for lane in LANES if (base / lane / name / "SKILL.md").is_file())
        check_lanes(start, report)
    return report


def lint(skill_dir: Path) -> Report:
    report = Report()
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        report.error(str(skill_dir), "no SKILL.md found.")
        return report

    text = skill_md.read_text(encoding="utf-8")
    parsed = split_frontmatter(text)
    if parsed is None:
        report.error("SKILL.md:1", "must open with a YAML frontmatter block (--- … ---) holding `name` and `description`.")
        return report
    fields, body, body_start = parsed
    check_frontmatter(skill_dir, fields, report)

    body_lines = len(body.splitlines())
    if body_lines >= BODY_MAX_LINES:  # the guidance is "under 500", so 500 itself fails
        report.error("SKILL.md", f"body is {body_lines} lines; keep it under {BODY_MAX_LINES} and move detail into reference files.")
    check_markdown_file(skill_md, "SKILL.md", body, body_start, report)

    # Bundled files and how SKILL.md reaches them.
    linked_from_skill = mentioned_files(body)
    dirs_from_skill = mentioned_dirs(body)
    for mention in sorted(linked_from_skill):
        # Only paths into the skill's own folders count; `docs/x.md` or `backend/...` point at the surrounding repo.
        inside_skill = "/" in mention and (skill_dir / mention.split("/", 1)[0]).is_dir()
        if inside_skill and not (skill_dir / mention).exists():
            report.error("SKILL.md", f"mentions '{mention}' but that file does not exist in the skill.")

    bundled = sorted(
        p for p in skill_dir.rglob("*")
        if p.is_file() and p.name != "SKILL.md" and p.name not in SUPPORT_FILES and not p.name.endswith(LOCKFILE_SUFFIXES)
        and not any(part.startswith(".") or part in SKIP_DIRS for part in p.relative_to(skill_dir).parts)
    )
    for path in bundled:
        rel = path.relative_to(skill_dir).as_posix()
        if rel.startswith("evals/") or rel in HARNESS_METADATA:
            continue
        named = any(same_file(rel, m) for m in linked_from_skill)
        dir_covered = path.suffix != ".md" and any(rel.startswith(d) for d in dirs_from_skill)
        if not named and not dir_covered:
            report.warn(rel, "not mentioned in SKILL.md; Claude will never load it unless SKILL.md points to it (one level deep).")

        if path.suffix != ".md":
            continue
        ref_text = path.read_text(encoding="utf-8")
        ref_parsed = split_frontmatter(ref_text)
        ref_body, ref_start = (ref_parsed[1], ref_parsed[2]) if ref_parsed else (ref_text, 1)
        if ref_parsed:
            check_stamp(rel, ref_parsed[0], report)
        if len(ref_text.splitlines()) > TOC_THRESHOLD_LINES:
            head = ref_body.splitlines()[:TOC_SEARCH_LINES]
            if not any(TOC_HEADING.match(line) for line in head):
                report.warn(rel, f"is {len(ref_text.splitlines())} lines with no '## Contents' (or '## Índice') near the top; partial reads will miss its scope.")
        check_markdown_file(path, rel, ref_body, ref_start, report)

        # Nested references: a reference that is the only route to another bundled file.
        for mention in mentioned_files(ref_body):
            target = next((b for b in bundled if b != path and same_file(b.relative_to(skill_dir).as_posix(), mention)), None)
            if target is None or target.relative_to(skill_dir).parts[0] == "evals":
                continue
            target_rel = target.relative_to(skill_dir).as_posix()
            if not any(same_file(target_rel, m) for m in linked_from_skill):
                report.warn(rel, f"is the only route to '{target_rel}' (two levels deep); link it from SKILL.md instead.")

    evals = skill_dir / "evals" / "evals.json"
    if not evals.is_file():
        report.warn("evals/", f"no evals/evals.json; write at least {MIN_EVALS} scenarios before expanding the skill "
                    "(a small personal skill may justify fewer in one line).")
    else:
        try:
            data = json.loads(evals.read_text(encoding="utf-8"))
            cases = data.get("evals") if isinstance(data, dict) else data
            if not isinstance(cases, list):
                raise TypeError("expected a list of cases, or an object with an `evals` list")
            if len(cases) < MIN_EVALS:
                report.warn("evals/evals.json", f"has {len(cases)} scenario(s); aim for at least {MIN_EVALS} (a small personal skill may justify fewer in one line).")
        except (json.JSONDecodeError, AttributeError, TypeError) as exc:
            report.error("evals/evals.json", f"is not valid eval JSON: {exc}")
    check_lanes(skill_dir, report)
    return report


def print_report(report: Report, label: str, footer: str) -> int:
    for level, where, msg in report.items:
        print(f"{level:5} {where}: {msg}")
    warnings = len(report.items) - report.errors
    print(f"\n{label}: {report.errors} error(s), {warnings} warning(s). {footer}")
    return 1 if report.errors else 0


def main() -> int:
    usage = "\n".join(__doc__.strip().splitlines()[2:5])
    if len(sys.argv) == 3 and sys.argv[1] == "--lanes":
        base = Path(os.path.abspath(Path(sys.argv[2]).expanduser()))
        if not base.is_dir():
            print(f"ERROR {base}: not a directory. Pass the folder that holds .claude/, .agents/ or .codex/.", file=sys.stderr)
            return 2
        return print_report(sweep_lanes(base), f"lanes under {base}", "Lane parity only; lint each skill for the rest.")
    if len(sys.argv) != 2:
        print(usage, file=sys.stderr)
        return 2
    # abspath(), not resolve(): it collapses "..", but a symlinked skill keeps its lane path for the mirror check.
    skill_dir = Path(os.path.abspath(Path(sys.argv[1]).expanduser()))
    if skill_dir.name == "SKILL.md":
        skill_dir = skill_dir.parent
    if not skill_dir.is_dir():
        print(f"ERROR {skill_dir}: not a directory. Pass the skill folder that contains SKILL.md.", file=sys.stderr)
        return 2

    return print_report(lint(skill_dir), skill_dir.name,
                        "Mechanical checks only; run the judgment checklist in references/skill-authoring.md too.")


if __name__ == "__main__":
    sys.exit(main())
