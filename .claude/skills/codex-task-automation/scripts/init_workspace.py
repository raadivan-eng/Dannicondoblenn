#!/usr/bin/env python3
"""Create a draft macro-task ontology. Never install skills or schedule tasks."""

import argparse
import json
import re
import sys
from pathlib import Path


def slug(value):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value) or len(value) > 64:
        raise argparse.ArgumentTypeError("Use a lowercase hyphenated name, at most 64 characters")
    return value


def initialize(base, name, tasks, client):
    base = base.expanduser().resolve()
    root = base / "codex" / "tasks" / name
    # Reject existing symlinks that would redirect writes outside the chosen base.
    directories = [root, root / "shared/schemas", root / "shared/scripts",
                   root / "skills", root / "data", root / "tests"]
    for task in tasks:
        directories.extend(root / "tasks" / task / part
                           for part in ("state", "logs", "outputs"))
    documents = {"brief.md": "# Brief\n\nStatus: draft; discovery pending.\n",
                 "architecture.md": "# Architecture\n\nTask contracts and graph pending.\n",
                 "validation.md": "# Validation\n\nNo tests or real-data acceptance recorded.\n"}
    manifest_path = root / "manifest.json"
    candidates = directories + [root / file for file in documents] + [manifest_path]
    for path in candidates:
        if not path.resolve().is_relative_to(base):
            raise ValueError(f"Path escapes the selected base: {path}")
    manifest = {"version": 1, "client": client, "macro_task": name,
                "root": str(root), "status": "draft",
                "tasks": [{"task_id": task, "status": "draft", "schedule_id": None}
                          for task in tasks]}
    if manifest_path.exists():
        existing = json.loads(manifest_path.read_text())
        identity = (existing.get("client"), existing.get("macro_task"), existing.get("root"))
        task_ids = [task["task_id"] for task in existing.get("tasks", [])]
        if identity != (client, name, str(root)) or set(task_ids) != set(tasks):
            raise ValueError("Existing manifest differs; inspect it and explicitly update the task plan")
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
    documents["manifest.json"] = json.dumps(manifest, indent=2) + "\n"
    created = []
    for filename, content in documents.items():
        try:
            with (root / filename).open("x") as stream:
                stream.write(content)
            created.append(filename)
        except FileExistsError:
            pass  # Repeated setup preserves user edits and existing task status.
    return {"root": str(root), "created": created, "status": "draft-scaffold"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True,
                        help="Client system directory; codex/tasks is appended")
    parser.add_argument("--name", type=slug, required=True, help="Client-namespaced macro-task")
    parser.add_argument("--client", help="Stable client ID; defaults to the macro-task name")
    parser.add_argument("--task", type=slug, action="append", required=True)
    args = parser.parse_args()
    if len(set(args.task)) != len(args.task):
        parser.error("Task IDs must be unique")
    try:
        result = initialize(args.base, args.name, args.task, args.client or args.name)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Workspace initialization failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
