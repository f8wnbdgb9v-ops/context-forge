"""Diff context - compare two snapshots and generate change summary for AI."""

import difflib
from pathlib import Path
from datetime import datetime

from .utils import get_output_dir


def _parse_snapshot(snapshot_path: Path) -> dict[str, str]:
    """Parse a snapshot file into {filepath: content} mapping."""
    content = snapshot_path.read_text(encoding="utf-8")
    files = {}
    current_file = None
    current_lines = []

    for line in content.splitlines():
        if line.startswith("### `") and line.endswith("`"):
            if current_file and current_lines:
                files[current_file] = "\n".join(current_lines)
            current_file = line[4:-1]  # strip ### ` and `
            current_lines = []
        elif current_file:
            # Skip code fence markers
            if line.startswith("```") and not current_lines and line.strip() != "```":
                continue
            if line == "```" and current_lines:
                continue
            current_lines.append(line)

    if current_file and current_lines:
        files[current_file] = "\n".join(current_lines)

    return files


def diff(old_snapshot: str, new_snapshot: str) -> str:
    """Compare two snapshot files and return a human-readable diff summary.

    Args:
        old_snapshot: Path to the older snapshot file.
        new_snapshot: Path to the newer snapshot file.

    Returns:
        A markdown string describing what changed.
    """
    old_files = _parse_snapshot(Path(old_snapshot))
    new_files = _parse_snapshot(Path(new_snapshot))

    old_set = set(old_files.keys())
    new_set = set(new_files.keys())

    added = sorted(new_set - old_set)
    removed = sorted(old_set - new_set)
    common = sorted(old_set & new_set)

    parts = [
        f"# Diff Context",
        "",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"**Old:** `{Path(old_snapshot).name}` → **New:** `{Path(new_snapshot).name}`",
        "",
    ]

    if added:
        parts.append(f"## Added Files ({len(added)})")
        parts.append("")
        for f in added:
            parts.append(f"- `{f}`")
        parts.append("")

    if removed:
        parts.append(f"## Removed Files ({len(removed)})")
        parts.append("")
        for f in removed:
            parts.append(f"- `{f}`")
        parts.append("")

    # Check for modifications
    modified = []
    for f in common:
        if old_files[f] != new_files[f]:
            modified.append(f)

    if modified:
        parts.append(f"## Modified Files ({len(modified)})")
        parts.append("")
        for f in modified:
            parts.append(f"### `{f}`")
            parts.append("")
            diff_lines = list(difflib.unified_diff(
                old_files[f].splitlines(),
                new_files[f].splitlines(),
                fromfile="old",
                tofile="new",
                lineterm="",
            ))
            if diff_lines:
                parts.append("```diff")
                parts.extend(diff_lines)
                parts.append("```")
            parts.append("")

    if not added and not removed and not modified:
        parts.append("No changes detected between snapshots.")

    return "\n".join(parts)


def diff_and_save(old_snapshot: str, new_snapshot: str) -> Path:
    """Generate diff context and save to file."""
    result = diff(old_snapshot, new_snapshot)
    snap_dir = Path(new_snapshot).parent
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = snap_dir / f"diff_{timestamp}.md"
    out_path.write_text(result, encoding="utf-8")
    return out_path
