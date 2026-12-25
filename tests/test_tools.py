from datetime import date, timedelta
import json
from pathlib import Path

import pytest

import constants
import storage
import tools


def test_unknown_course_returns_error() -> None:
    result = tools.get_assignments.invoke({"course_name": "Nope"})
    assert isinstance(result, str)
    assert result.startswith("Error")


def test_add_course_then_read_back() -> None:
    tools.add_course.invoke({"name": "AI", "lecturer": "Keren", "credits": 3})
    courses = tools.get_courses.invoke({})
    assert isinstance(courses, list)
    assert "AI" in [c["name"] for c in courses]


def test_first_note_creates_file() -> None:
    tools.add_note.invoke({"course_name": "DS", "note": "hello"})
    assert storage.load(constants.NOTES) == [{"course": "DS", "note": "hello"}]


def test_bad_data_does_not_wipe_file() -> None:
    before = tools.get_courses.invoke({})
    with pytest.raises(TypeError):
        storage.save(constants.COURSES, [{"bad": {1, 2}}])  # a set can't become JSON
    assert tools.get_courses.invoke({}) == before  # file still intact


def test_empty_file_is_empty_list(tmp_path: Path) -> None:
    (tmp_path / constants.NOTES).write_text("", encoding="utf-8")
    assert storage.load(constants.NOTES) == []


def test_broken_file_raises_clear_error(tmp_path: Path) -> None:
    (tmp_path / constants.COURSES).write_text("{not json", encoding="utf-8")
    with pytest.raises(ValueError, match="not valid JSON"):
        storage.load(constants.COURSES)


def test_deadlines_skip_bad_dates(tmp_path: Path) -> None:
    soon = (date.today() + timedelta(days=3)).isoformat()
    (tmp_path / constants.ASSIGNMENTS).write_text(
        json.dumps([
            {"course": "DS", "title": "ok", "due": soon, "weight": 5},
            {"course": "DS", "title": "bad", "due": "15.1", "weight": 5},
        ]),
        encoding="utf-8",
    )
    deadlines = tools.get_upcoming_deadlines.invoke({"days": 7})
    assert isinstance(deadlines, list)
    assert [a["title"] for a in deadlines] == ["ok"]


def test_add_course_rejects_duplicate() -> None:
    result = tools.add_course.invoke({"name": "DS", "lecturer": "Dr. C", "credits": 4})
    assert result.startswith("Error:")
    assert len(tools.get_courses.invoke({})) == 1


def test_add_course_validates_inputs() -> None:
    assert tools.add_course.invoke({"name": "   ", "lecturer": "Dr. X", "credits": 3}).startswith("Error:")
    assert tools.add_course.invoke({"name": "OS", "lecturer": "Dr. X", "credits": -1}).startswith("Error:")
    assert len(tools.get_courses.invoke({})) == 1


def test_add_assignment_to_existing_course() -> None:
    result = tools.add_assignment.invoke({
        "course_name": "DS",
        "title": "HW 1",
        "due_date": "2027-01-15",
        "weight": 10,
    })
    assert "added" in result
    assignments = tools.get_assignments.invoke({"course_name": "DS"})
    assert isinstance(assignments, list)
    assert [a["title"] for a in assignments] == ["HW 1"]


def test_add_assignment_rejects_missing_or_partial_course() -> None:
    for bad_name in ("Operating Systems", "ds", "D"):
        result = tools.add_assignment.invoke({
            "course_name": bad_name,
            "title": "HW 1",
            "due_date": "2027-01-20",
            "weight": 5,
        })
        assert result.startswith("Error:")
    assert storage.load(constants.ASSIGNMENTS) == []


def test_add_assignment_validates_inputs() -> None:
    for weight in (-1, 101):
        res = tools.add_assignment.invoke({
            "course_name": "DS",
            "title": "HW 1",
            "due_date": "2027-01-15",
            "weight": weight,
        })
        assert res.startswith("Error:")

    res = tools.add_assignment.invoke({
        "course_name": "DS",
        "title": "HW 1",
        "due_date": "15.1",
        "weight": 10,
    })
    assert res.startswith("Error:")
    assert storage.load(constants.ASSIGNMENTS) == []


def test_write_tools_handle_corrupt_courses_file(tmp_path: Path) -> None:
    (tmp_path / constants.COURSES).write_text("{broken", encoding="utf-8")
    assert tools.add_course.invoke({"name": "OS", "lecturer": "Dr. X", "credits": 3}).startswith("Error:")
    assert tools.add_assignment.invoke({
        "course_name": "DS",
        "title": "HW 1",
        "due_date": "2027-01-15",
        "weight": 10,
    }).startswith("Error:")

