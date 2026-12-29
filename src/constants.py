"""Project-wide paths and data filenames."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_ROOT / "data"
SERVER_SCRIPT = PROJECT_ROOT / "src" / "server" / "mcp_server.py"

COURSES = "courses.json"
ASSIGNMENTS = "assignments.json"
NOTES = "notes.json"
