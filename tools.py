import json
from datetime import date, timedelta
from hmac import new
from pathlib import Path

# --- helpers ---
# open the file from DATA_FOLDER (utf-8), json.load -> turns JSON text into a Python list of dicts,return the list
DATA_FOLDER = Path(__file__).parent / "data"

def _load(filename: str) -> list:
    with open(DATA_FOLDER / filename, encoding="utf-8") as f:
        return json.load(f)

 # open the file in write mode ("w", utf-8), json.dump the list back (indent=2, ensure_ascii=False keeps Hebrew readable)
def _save(filename: str, data: list) -> None:
    with open(DATA_FOLDER / filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_today() -> str:
    """Returns today's date as YYYY-MM-DD. Use before saving or comparing any date the user gives without a full year (e.g. '15.1'), or relative dates like 'next month'."""
    return date.today().isoformat()           # take the obj and make it string and return it


def get_courses() -> list[dict]:
    """Returns all courses with lecturer and credits. Use to answer questions about courses, or to find the exact course name before calling another tool."""
    return _load("courses.json")             #use the helper func and take show the list


def get_assignments(course_name: str) -> list[dict] | str:
    """Returns the assignments of one course, or an error if the course doesn't exist. Use when the user asks about a specific course's assignments. course_name must match exactly a name from get_courses."""
    courses = get_courses() # get the courses
    names = [c["name"] for c in courses]  #run on the names of the courses and save them
    if course_name not in names: #check if name in the list
        return f"Error: course '{course_name}' not found"
    assignments = _load("assignments.json")
    return [a for a in assignments if a["course"] == course_name]


def get_upcoming_deadlines(days: int) -> list[dict]:
    """Returns assignments from all courses due within the next `days` days. Use when the user asks what is due soon, this week, or this month."""
    today = date.today() # date of today
    end = today + timedelta(days=days) #range of days
    assignments = _load("assignments.json") # load the assignments
    return [a for a in assignments if today <= date.fromisoformat(a["due"]) <= end] # return if the ass in the range

def add_course(name: str, lecturer: str, credits: int) -> str:
    """Adds a new course. Returns a confirmation message. Use when the user asks to add or register a course."""
    courses = get_courses() # load all the courses
    new_course = {"name": name, "lecturer": lecturer, "credits": credits} #make new one
    courses.append(new_course) #add the new course to the last place
    _save("courses.json", courses) # save the edit in the json file
    return f"Course '{name}' added"

def add_assignment(course_name: str, title: str, due_date: str, weight: int) -> str:
    """Adds an assignment to a course. due_date must be YYYY-MM-DD. Returns a confirmation message. Use when the user asks to add an assignment, homework or exercise."""
    assignments = _load("assignments.json") # load all ass
    new_assignment = {"course": course_name, "title": title, "due": due_date, "weight": weight} # make new one
    assignments.append(new_assignment) # add the new ass to the last place
    _save("assignments.json", assignments) # save the edit in the json file
    return f"Assignment '{title}' added to '{course_name}'"

def add_note(course_name: str, note: str) -> str:
    """Saves a free-text note for a course. Returns a confirmation message. Use when the user asks to remember or write down something about a course."""
    path = DATA_FOLDER / "notes.json" # search for the path in the folder
    if path.exists():                   # check if exist
        notes = _load("notes.json")
    else:
        notes = []
    new_note = {"course_name" : course_name , "note": note}  # make new one
    notes.append(new_note)  # add the new note to the last place
    _save("notes.json",notes)  #save the edit in the json file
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