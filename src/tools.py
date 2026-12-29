"""The 7 course-assistant tools. Plain Python, no LLM."""
from datetime import date, timedelta
from src.constants import ASSIGNMENTS, COURSES, NOTES
from src import storage

# --- HELPERS ---
ALL_TOOLS = []
def register_tool(fn):
    ALL_TOOLS.append(fn)
    return fn

def _parse_date(value: str) -> date | None:
    """'YYYY-MM-DD' -> date; anything else -> None (so one bad record can't break a tool)."""
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


# --- READ/GET TOOLS ---
@register_tool
def get_today() -> str:
    """Returns today's date as YYYY-MM-DD. Use before saving or comparing any date the user gives without a full year (e.g. '15.1'), or relative dates like 'next month'."""
    return date.today().isoformat()


@register_tool
def get_courses() -> list[dict] | str:
    """Returns all courses with lecturer and credits. Use to answer questions about courses, or to find the exact course name before calling another tool."""
    try:
        return storage.load(COURSES)
    except ValueError as e:
        return f"Error: {e}"


@register_tool
def get_assignments(course_name: str) -> list[dict] | str:
    """Returns the assignments of one course, or an error if the course doesn't exist. Use when the user asks about a specific course's assignments. course_name must match exactly a name from get_courses."""
    try:
        if course_name not in storage.course_names():
            return f"Error: course '{course_name}' not found"
        assignments = storage.load(ASSIGNMENTS)
    except ValueError as e:
        return f"Error: {e}"

    return [a for a in assignments if a["course"] == course_name]


@register_tool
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
    upcoming_assignments.sort(key=lambda a: a["due"])
    return upcoming_assignments


# --- WRITE/ADD TOOLS ---

@register_tool
def add_course(name: str, lecturer: str, credits: int) -> str:
    """Adds a new course. Returns a confirmation message. Use when the user asks to add or register a course."""
    if credits < 0:
        return "Error: course credits must be non-negative"
    if not name.strip():
        return "Error: course name cannot be empty"
    if not lecturer.strip():
        return "Error: lecturer name cannot be empty"

    try:
        if any(c.casefold() == name.casefold() for c in storage.course_names()):
            return f"Error: course '{name}' already exists"
        courses = storage.load(COURSES)
    except ValueError as e:
        return f"Error: {e}"

    courses.append({"name": name, "lecturer": lecturer, "credits": credits})
    storage.save(COURSES, courses)

    return f"Course '{name}' added"


@register_tool
def add_assignment(course_name: str, title: str, due_date: str, weight: int) -> str:
    """Adds an assignment to a course. due_date must be YYYY-MM-DD. Returns a confirmation message. Use when the user asks to add an assignment, homework or exercise."""
    if not title.strip():
        return "Error: assignment title cannot be empty"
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


@register_tool
def add_note(course_name: str, note: str) -> str:
    """Saves a free-text note for a course. Returns a confirmation message. Use when the user asks to remember or write down something about a course."""
    if not note.strip():
        return "Error: note cannot be empty"
    try:
        if course_name not in storage.course_names():
            return f"Error: course '{course_name}' not found"
        notes = storage.load(NOTES)  # empty list if no notes yet
    except ValueError as e:
        return f"Error: {e}"

    notes.append({"course": course_name, "note": note})
    storage.save(NOTES, notes)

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
