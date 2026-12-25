import json

import pytest

import constants
import storage
import tools


@pytest.fixture(autouse=True)
def temp_data(tmp_path, monkeypatch):
    """Every test gets its own empty data folder - real data/ is never touched."""
    (tmp_path / "courses.json").write_text(json.dumps([{"name": "DS", "lecturer": "Dr. C", "credits": 4}]))
    (tmp_path / "assignments.json").write_text("[]")
    monkeypatch.setattr(constants, "DATA_FOLDER", tmp_path)


def test_unknown_course_returns_error():
    assert tools.get_assignments("Nope").startswith("Error")  # pyright: ignore[reportAttributeAccessIssue]


def test_add_course_then_read_back():
    tools.add_course("AI", "Keren", 3)
    assert "AI" in [c["name"] for c in tools.get_courses()]


def test_first_note_creates_file():
    tools.add_note("DS", "hello")
    assert storage.load("notes.json") == [{"course": "DS", "note": "hello"}]


def test_bad_data_does_not_wipe_file():
    before = tools.get_courses()
    with pytest.raises(TypeError):
        storage.save("courses.json", [{"bad": {1, 2}}])  # a set can't become JSON
    assert tools.get_courses() == before  # file still intact


def test_empty_file_is_empty_list(tmp_path):
    (tmp_path / "notes.json").write_text("")
    assert storage.load("notes.json") == []


def test_broken_file_raises_clear_error(tmp_path):
    (tmp_path / "courses.json").write_text("{not json")
    with pytest.raises(ValueError, match="not valid JSON"):
        storage.load("courses.json")


def test_deadlines_skip_bad_dates(tmp_path):
    soon = (tools.date.today() + tools.timedelta(days=3)).isoformat()
    (tmp_path / "assignments.json").write_text(json.dumps([
        {"course": "DS", "title": "ok", "due": soon, "weight": 5},
        {"course": "DS", "title": "bad", "due": "15.1", "weight": 5},
    ]))
    assert [a["title"] for a in tools.get_upcoming_deadlines(7)] == ["ok"]
