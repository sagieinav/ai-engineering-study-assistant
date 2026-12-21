DATA_FOLDER = Path(__file__).parent

def get_today() -> str:
    """Returns today's date. Use when the user mentions a date, and/or you're not sure what is the full date today."""

def get_courses() -> list[dict]:
    """Returns the courses list. Use when you need context of one or more course/s."""

def get_assignments(course_name: str) -> list[dict] | str:
    """Returns the assignments list, or an error if the course doesn't exist. Use when you need context of one or more assignments."""

def get_upcoming_deadlines(days: int) -> list[dict]:
    """Returns assignments due in the next X days. Use when you need upcoming deadlines in a specified time period"""

def add_course(name: str, lecturer: str, credits: int) -> str:
    """Adds a new course to the courses list. Returns confirmation/error. Use when you need to add a new course."""

def add_assignment(course_name: str, title: str, due_date: str, weight: int) -> str:
    """Adds a new assignment to the assignments list. Returns confirmation/error. Use when you need to add a new assignment"""

def add_note(course_name: str, note: str) -> str:
    """Adds a new note to a course. Returns confirmation. Use when you need to add a new note to a course."""



if __name__ == "__main__":
    pass
