"""Tests for the scanner module."""

import tempfile
from pathlib import Path

from context_forge.scanner import scan


def test_scan_detects_python_project(tmp_path):
    """Scanner should detect Python project from pyproject.toml."""
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "test"\n')
    (tmp_path / "main.py").write_text('print("hello")\n')

    info = scan(str(tmp_path))
    assert "Python" in info.languages
    assert info.total_files >= 2


def test_scan_skips_venv(tmp_path):
    """Scanner should skip virtual environment directories."""
    venv = tmp_path / ".venv"
    venv.mkdir()
    (venv / "big.py").write_text("# should be skipped\n" * 1000)
    (tmp_path / "main.py").write_text('print("hello")\n')

    info = scan(str(tmp_path))
    assert info.total_files == 1  # only main.py


def test_scan_finds_entry_files(tmp_path):
    """Scanner should identify common entry point files."""
    (tmp_path / "main.py").write_text('pass\n')
    (tmp_path / "server.py").write_text('pass\n')
    (tmp_path / "other.py").write_text('pass\n')

    info = scan(str(tmp_path))
    assert len(info.entry_files) == 2
    assert any("main.py" in e for e in info.entry_files)


def test_scan_respects_max_depth(tmp_path):
    """Scanner should stop at max_depth."""
    deep = tmp_path / "a" / "b" / "c" / "d"
    deep.mkdir(parents=True)
    (deep / "deep.py").write_text("# deep\n")
    (tmp_path / "top.py").write_text("# top\n")

    info = scan(str(tmp_path), max_depth=2)
    assert "top.py" in info.file_tree
    assert "deep.py" not in info.file_tree


def test_scan_counts_lines(tmp_path):
    """Scanner should count lines of source files."""
    (tmp_path / "app.py").write_text("line1\nline2\nline3\n")

    info = scan(str(tmp_path))
    assert info.total_lines == 3
