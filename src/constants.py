"""Project-wide paths and data filenames."""
from pathlib import Path

DATA_FOLDER = Path(__file__).resolve().parent.parent / "data"
COURSES = "courses.json"
ASSIGNMENTS = "assignments.json"
NOTES = "notes.json"
