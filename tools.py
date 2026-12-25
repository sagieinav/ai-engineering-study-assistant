"""The 7 course-assistant tools. Plain Python, no LLM."""
from datetime import date, timedelta

from constants import ASSIGNMENTS, COURSES, NOTES
import storage
from langchain.tools import tool


def _parse_date(value: str) -> date | None:
    """'YYYY-MM-DD' -> date; anything else -> None (so one bad record can't break a tool)."""
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


# --- READ/GET TOOLS ---

@tool
def get_today() -> str:
    """Returns today's date as YYYY-MM-DD. Use before saving or comparing any date the user gives without a full year (e.g. '15.1'), or relative dates like 'next month'."""
    return date.today().isoformat()


@tool
def get_courses() -> list[dict] | str:
    """Returns all courses with lecturer and credits. Use to answer questions about courses, or to find the exact course name before calling another tool."""
    try:
        return storage.load(COURSES)
    except ValueError as e:
        return f"Error: {e}"


@tool
def get_assignments(course_name: str) -> list[dict] | str:
    """Returns the assignments of one course, or an error if the course doesn't exist. Use when the user asks about a specific course's assignments. course_name must match exactly a name from get_courses."""
    try:
        if course_name not in storage.course_names():
            return f"Error: course '{course_name}' not found"
        assignments = storage.load(ASSIGNMENTS)
    except ValueError as e:
        return f"Error: {e}"

    return [a for a in assignments if a["course"] == course_name]


@tool
def get_upcoming_deadlines(days: int) -> list[dict] | str:
    """Returns assignments from all courses due within the next `days` days. Use when the user asks what is due soon, this week, or this month."""
    if days < 0:
        return "Error: days must be non-negative"
    today = date.today()
    end = today + timedelta(days=days)
    try:
        assignments = storage.load(ASSIGNMENTS)
    except ValueError as e:
        return f"Error: {e}"

    upcoming_assignments = [
        a for a in assignments
        if (due := _parse_date(a.get("due"))) and today <= due <= end
    ]
    return upcoming_assignments


# --- WRITE/ADD TOOLS ---

@tool
def add_course(name: str, lecturer: str, credits: int) -> str:
    """Adds a new course. Returns a confirmation message. Use when the user asks to add or register a course."""
    if credits < 0:
        return "Error: course credits must be non-negative"
    if not name.strip():
        return "Error: course name cannot be empty"

    try:
        if name in storage.course_names():
            return f"Error: course '{name}' already exists"
        courses = storage.load(COURSES)
    except ValueError as e:
        return f"Error: {e}"

    courses.append({"name": name, "lecturer": lecturer, "credits": credits})
    storage.save(COURSES, courses)

    return f"Course '{name}' added"


@tool
def add_assignment(course_name: str, title: str, due_date: str, weight: int) -> str:
    """Adds an assignment to a course. due_date must be YYYY-MM-DD. Returns a confirmation message. Use when the user asks to add an assignment, homework or exercise."""
    if weight < 0 or weight > 100:
        return "Error: weight must be in the range [0, 100]"
    if _parse_date(due_date) is None:
        return "Error: due_date must be YYYY-MM-DD"

    try:
        if course_name not in storage.course_names():
            return f"Error: course '{course_name}' not found"
        assignments = storage.load(ASSIGNMENTS)
    except ValueError as e:
        return f"Error: {e}"

    assignments.append({"course": course_name, "title": title, "due": due_date, "weight": weight})
    storage.save(ASSIGNMENTS, assignments)
    return f"Assignment '{title}' added to '{course_name}'"


@tool
def add_note(course_name: str, note: str) -> str:
    """Saves a free-text note for a course. Returns a confirmation message. Use when the user asks to remember or write down something about a course."""
    try:
        notes = storage.load(NOTES)  # empty list if no notes yet
    except ValueError as e:
        return f"Error: {e}"
    
    notes.append({"course": course_name, "note": note})
    storage.save(NOTES, notes)
    
    return f"Note added to '{course_name}'"

# "Export" a list of all available tools, for easy import
ALL_TOOLS = [get_today, get_courses, get_assignments, get_upcoming_deadlines, add_course, add_assignment, add_note]
# ALL_TOOLS = [get_courses, get_assignments, get_upcoming_deadlines, add_course, add_assignment, add_note] # for stage 5

if __name__ == "__main__":
    print("today:", get_today.invoke({}))
    print("courses:", get_courses.invoke({}))
    print("AI-Driven assignments:", get_assignments.invoke({"course_name": "AI-Driven Programming"}))
    print("Data Structures assignments:", get_assignments.invoke({"course_name": "Data Structures"}))
    print("missing course:", get_assignments.invoke({"course_name": "Nope"}))
    print("next 30 days:", get_upcoming_deadlines.invoke({"days": 30}))
    print(add_course.invoke({"name": "Test Course", "lecturer": "Dr. Test", "credits": 2}))
    print("courses after add:", get_courses.invoke({}))
    print(add_assignment.invoke({"course_name": "Test Course", "title": "Test HW", "due_date": "2027-01-10", "weight": 5}))
    print("Test Course assignments:", get_assignments.invoke({"course_name": "Test Course"}))
    print(add_note.invoke({"course_name": "Test Course", "note": "This is a test note"}))
