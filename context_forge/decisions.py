"""Decision log manager - maintain a DECISIONS.md for architecture choices."""

from pathlib import Path
from datetime import datetime

from .utils import get_output_dir


TEMPLATE = """\
# Architecture Decision Record

Track key technical decisions for this project.

---

<!-- Add decisions below using: context-forge decisions add -->
"""


def _decisions_file(project_root: str) -> Path:
    return get_output_dir(project_root) / "DECISIONS.md"


def init(project_root: str) -> Path:
    """Create DECISIONS.md if it doesn't exist."""
    path = _decisions_file(project_root)
    if not path.exists():
        path.write_text(TEMPLATE, encoding="utf-8")
    return path


def add(project_root: str, title: str, body: str) -> None:
    """Append a new decision entry."""
    path = init(project_root)
    date = datetime.now().strftime("%Y-%m-%d")
    entry = f"\n## {title} ({date})\n\n{body}\n"
    with open(path, "a", encoding="utf-8") as f:
        f.write(entry)


def list_decisions(project_root: str) -> list[dict]:
    """Parse and return all decision entries."""
    path = _decisions_file(project_root)
    if not path.exists():
        return []

    content = path.read_text(encoding="utf-8")
    decisions = []
    current = None

    for line in content.splitlines():
        if line.startswith("## "):
            if current:
                decisions.append(current)
            title = line[3:].strip()
            current = {"title": title, "body_lines": []}
        elif current:
            current["body_lines"].append(line)

    if current:
        decisions.append(current)

    for d in decisions:
        d["body"] = "\n".join(d["body_lines"]).strip()
        del d["body_lines"]

    return decisions
