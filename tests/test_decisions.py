"""Tests for the decisions module."""

from context_forge.decisions import init, add, list_decisions


def test_init_creates_file(tmp_path):
    """init should create DECISIONS.md."""
    path = init(str(tmp_path))
    assert path.exists()
    assert "Decision" in path.read_text()


def test_add_and_list(tmp_path):
    """add and list_decisions should work together."""
    init(str(tmp_path))
    add(str(tmp_path), "Use SQLite", "Lightweight, no server needed.")

    decisions = list_decisions(str(tmp_path))
    assert len(decisions) == 1
    assert "SQLite" in decisions[0]["title"]
    assert "lightweight" in decisions[0]["body"].lower()


def test_list_empty(tmp_path):
    """list_decisions should return empty list for non-existent file."""
    decisions = list_decisions(str(tmp_path))
    assert decisions == []


def test_multiple_decisions(tmp_path):
    """Should support multiple decisions."""
    init(str(tmp_path))
    add(str(tmp_path), "Decision A", "Details A")
    add(str(tmp_path), "Decision B", "Details B")

    decisions = list_decisions(str(tmp_path))
    assert len(decisions) == 2
    assert decisions[0]["title"].startswith("Decision A")
    assert decisions[1]["title"].startswith("Decision B")
