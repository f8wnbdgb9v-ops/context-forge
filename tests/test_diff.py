"""Tests for the diff_context module."""

from pathlib import Path

from context_forge.diff_context import diff


def test_detect_added_files(tmp_path):
    """Diff should detect new files."""
    old = tmp_path / "old.md"
    new = tmp_path / "new.md"

    old.write_text("# Snapshot\n\n### `main.py`\n\n```python\nprint('v1')\n```\n")
    new.write_text(
        "# Snapshot\n\n"
        "### `main.py`\n\n```python\nprint('v1')\n```\n\n"
        "### `new_file.py`\n\n```python\nprint('new')\n```\n"
    )

    result = diff(str(old), str(new))
    assert "Added Files" in result
    assert "new_file.py" in result


def test_detect_removed_files(tmp_path):
    """Diff should detect removed files."""
    old = tmp_path / "old.md"
    new = tmp_path / "new.md"

    old.write_text(
        "# Snapshot\n\n"
        "### `main.py`\n\n```python\nprint('v1')\n```\n\n"
        "### `old_file.py`\n\n```python\nprint('old')\n```\n"
    )
    new.write_text("# Snapshot\n\n### `main.py`\n\n```python\nprint('v1')\n```\n")

    result = diff(str(old), str(new))
    assert "Removed Files" in result
    assert "old_file.py" in result


def test_detect_modified_files(tmp_path):
    """Diff should detect content changes."""
    old = tmp_path / "old.md"
    new = tmp_path / "new.md"

    old.write_text("# Snapshot\n\n### `main.py`\n\n```python\nprint('v1')\n```\n")
    new.write_text("# Snapshot\n\n### `main.py`\n\n```python\nprint('v2')\n```\n")

    result = diff(str(old), str(new))
    assert "Modified Files" in result
    assert "-print('v1')" in result
    assert "+print('v2')" in result


def test_no_changes(tmp_path):
    """Diff should report no changes when snapshots are identical."""
    old = tmp_path / "old.md"
    new = tmp_path / "new.md"

    content = "# Snapshot\n\n### `main.py`\n\n```python\nprint('hello')\n```\n"
    old.write_text(content)
    new.write_text(content)

    result = diff(str(old), str(new))
    assert "No changes" in result
