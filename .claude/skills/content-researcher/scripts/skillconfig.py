"""Shared config helpers for content-researcher: paths, .env, profile.md and sources.md parsing.

Stdlib only. Imported by setup.py, run.py and check_report.py.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = SKILL_DIR / ".env"
ENV_EXAMPLE = SKILL_DIR / ".env.example"
CONFIG_DIR = SKILL_DIR / "config"
PROFILE_FILE = CONFIG_DIR / "profile.md"
SOURCES_FILE = CONFIG_DIR / "sources.md"
ENGINE = SKILL_DIR / "scripts" / "last30days.py"

# sources.md heading (lowercased) -> canonical key
SOURCE_SECTIONS = {
    "reddit": "reddit",
    "x": "x",
    "youtube": "youtube",
    "instagram": "instagram",
    "tiktok creators": "tiktok_creators",
    "tiktok hashtags": "tiktok_hashtags",
    "github repos": "github_repos",
    "websites": "websites",
}
TOGGLES = ("hackernews", "polymarket", "youtube", "reddit", "x", "instagram", "tiktok", "github", "jobs")
DEFAULT_TOGGLES = {name: name not in ("polymarket", "jobs") for name in TOGGLES}
DEPTHS = ("quick", "default", "deep")


@dataclass
class Sources:
    lists: dict[str, list[str]] = field(default_factory=lambda: {k: [] for k in SOURCE_SECTIONS.values()})
    toggles: dict[str, bool] = field(default_factory=lambda: dict(DEFAULT_TOGGLES))


@dataclass
class Profile:
    settings: dict[str, str]
    text: str

    @property
    def niche(self) -> str:
        return self.settings.get("niche", "")

    @property
    def days(self) -> int:
        try:
            return int(self.settings.get("days", "30"))
        except ValueError:
            return 30

    @property
    def depth(self) -> str:
        d = self.settings.get("depth", "default")
        return d if d in DEPTHS else "default"

    @property
    def output_dir(self) -> Path:
        return Path(self.settings.get("output_dir", "~/Documents/ContentResearch")).expanduser()


def read_env(path: Path = ENV_FILE) -> dict[str, str]:
    env: dict[str, str] = {}
    if not path.is_file():
        return env
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        value = value.strip().strip('"').strip("'")
        if value:
            env[key.strip()] = value
    return env


def _clean_item(raw: str, key: str) -> str:
    # "r/ClaudeAI — primary" -> "ClaudeAI"; "@handle (note)" -> "handle"
    token = raw.strip().split()[0] if raw.strip() else ""
    token = token.rstrip(",;")
    if key == "reddit":
        token = re.sub(r"^/?r/", "", token)
    elif key in ("x", "instagram", "tiktok_creators"):
        token = token.lstrip("@")
    elif key == "tiktok_hashtags":
        token = token.lstrip("#")
    return token


def parse_sources(path: Path = SOURCES_FILE) -> tuple[Sources, list[str]]:
    """Parse sources.md. Returns (sources, problems)."""
    sources = Sources()
    problems: list[str] = []
    if not path.is_file():
        return sources, [f"{path} is missing"]
    section: str | None = None
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("## "):
            title = stripped[3:].strip().lower()
            if title == "toggles":
                section = "toggles"
            elif title in SOURCE_SECTIONS:
                section = SOURCE_SECTIONS[title]
            else:
                section = None
                problems.append(f"line {n}: unknown section '## {stripped[3:].strip()}' (ignored)")
            continue
        if not stripped.startswith("- ") or section is None:
            continue
        body = stripped[2:].strip()
        if not body or body.startswith("<!--"):
            continue
        if section == "toggles":
            name, _, value = body.partition(":")
            name, value = name.strip().lower(), value.strip().lower()
            if name not in TOGGLES or value not in ("on", "off"):
                problems.append(f"line {n}: toggle must look like '- hackernews: on|off' (got '{body}')")
                continue
            sources.toggles[name] = value == "on"
            continue
        item = _clean_item(body, section)
        if not item:
            continue
        if section == "github_repos" and not re.fullmatch(r"[\w.-]+/[\w.-]+", item):
            problems.append(f"line {n}: GitHub repo must be owner/repo (got '{item}')")
            continue
        if item not in sources.lists[section]:
            sources.lists[section].append(item)
    return sources, problems


def parse_profile(path: Path = PROFILE_FILE) -> tuple[Profile | None, list[str]]:
    """Parse profile.md; settings come from '- key: value' bullets under '## Settings'."""
    if not path.is_file():
        return None, [f"{path} is missing"]
    text = path.read_text(encoding="utf-8")
    settings: dict[str, str] = {}
    in_settings = False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("## "):
            in_settings = s[3:].strip().lower() == "settings"
            continue
        if in_settings and s.startswith("- ") and ":" in s:
            key, _, value = s[2:].partition(":")
            settings[key.strip().lower()] = value.strip()
    problems = []
    if not settings.get("niche"):
        problems.append("profile.md: '## Settings' needs '- niche: <your niche>'")
    if settings.get("depth") and settings["depth"] not in DEPTHS:
        problems.append(f"profile.md: depth must be one of {', '.join(DEPTHS)}")
    return Profile(settings=settings, text=text), problems


def slugify(text: str, limit: int = 50) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (slug[:limit].rstrip("-")) or "run"
