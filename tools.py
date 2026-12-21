"""The 7 course-assistant tools + JSON helpers. Plain Python, no LLM."""
import json
import os
from datetime import date, timedelta
from pathlib import Path

DATA_FOLDER = Path(__file__).parent / "data"
COURSES = "courses.json"
ASSIGNMENTS = "assignments.json"
NOTES = "notes.json"


# --- helpers ---

# read a JSON list from DATA_FOLDER
# missing or empty file -> empty list; broken file -> clear error (never overwrite it with [])
def _load(filename: str) -> list:
    path = DATA_FOLDER / filename
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    if not text.strip():  # empty file
        return []
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"{filename} is not valid JSON: {e}") from e
    if not isinstance(data, list):
        raise ValueError(f"{filename} must contain a JSON list, got {type(data).__name__}")
    return data


# serialize first (fails before touching the file), write to a temp file, then swap it in
# (indent=2 = readable, ensure_ascii=False = keeps Hebrew readable)
def _save(filename: str, data: list) -> None:
    text = json.dumps(data, indent=2, ensure_ascii=False)
    path = DATA_FOLDER / filename
    tmp = path.with_suffix(".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)  # atomic: the old file is replaced in one step


def _course_names() -> list[str]:
    """Exact names of all existing courses."""
    return [c["name"] for c in _load(COURSES)]


def _parse_date(value: str) -> date | None:
    """'YYYY-MM-DD' -> date; anything else -> None (so one bad record can't break a tool)."""
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


# --- read tools ---

def get_today() -> str:
    """Returns today's date as YYYY-MM-DD. Use before saving or comparing any date the user gives without a full year (e.g. '15.1'), or relative dates like 'next month'."""
    return date.today().isoformat()


def get_courses() -> list[dict]:
    """Returns all courses with lecturer and credits. Use to answer questions about courses, or to find the exact course name before calling another tool."""
    return _load(COURSES)


def get_assignments(course_name: str) -> list[dict] | str:
    """Returns the assignments of one course, or an error if the course doesn't exist. Use when the user asks about a specific course's assignments. course_name must match exactly a name from get_courses."""
    if course_name not in _course_names():
        return f"Error: course '{course_name}' not found"
    return [a for a in _load(ASSIGNMENTS) if a["course"] == course_name]


def get_upcoming_deadlines(days: int) -> list[dict]:
    """Returns assignments from all courses due within the next `days` days. Use when the user asks what is due soon, this week, or this month."""
    today = date.today()
    end = today + timedelta(days=days)
    return [
        a for a in _load(ASSIGNMENTS)
        if (due := _parse_date(a.get("due"))) and today <= due <= end
    ]


# --- write tools ---
# NOTE: no duplicate / course-exists checks on purpose (stage 4 bug)

def add_course(name: str, lecturer: str, credits: int) -> str:
    """Adds a new course. Returns a confirmation message. Use when the user asks to add or register a course."""
    courses = _load(COURSES)
    courses.append({"name": name, "lecturer": lecturer, "credits": credits})
    _save(COURSES, courses)
    return f"Course '{name}' added"


def add_assignment(course_name: str, title: str, due_date: str, weight: int) -> str:
    """Adds an assignment to a course. due_date must be YYYY-MM-DD. Returns a confirmation message. Use when the user asks to add an assignment, homework or exercise."""
    assignments = _load(ASSIGNMENTS)
    assignments.append({"course": course_name, "title": title, "due": due_date, "weight": weight})
    _save(ASSIGNMENTS, assignments)
    return f"Assignment '{title}' added to '{course_name}'"


def add_note(course_name: str, note: str) -> str:
    """Saves a free-text note for a course. Returns a confirmation message. Use when the user asks to remember or write down something about a course."""
    notes = _load(NOTES)  # empty list if no notes yet
    notes.append({"course": course_name, "note": note})
    _save(NOTES, notes)
    return f"Note added to '{course_name}'"


if __name__ == "__main__":
    print("today:", get_today())
    print("courses:", get_courses())
    print("AI-Driven assignments:", get_assignments("AI-Driven Programming"))
    print("Data Structures assignments:", get_assignments("Data Structures"))
    print("missing course:", get_assignments("Nope"))
    print("next 30 days:", get_upcoming_deadlines(30))
    print(add_course("Test Course", "Dr. Test", 2))
    print("courses after add:", get_courses())
    print(add_assignment("Test Course", "Test HW", "2027-01-10", 5))
    print("Test Course assignments:", get_assignments("Test Course"))
    print(add_note("Test Course", "This is a test note"))
