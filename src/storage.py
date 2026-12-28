"""JSON file persistence helpers for the course assistant."""
import json
import os

from src import constants


# read a JSON list from DATA_FOLDER
# missing or empty file -> empty list; broken file -> clear error
def load(filename: str) -> list:
    path = constants.DATA_FOLDER / filename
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
def save(filename: str, data: list) -> None:
    text = json.dumps(data, indent=2, ensure_ascii=False)
    constants.DATA_FOLDER.mkdir(parents=True, exist_ok=True)
    path = constants.DATA_FOLDER / filename
    tmp = path.with_suffix(".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)  # atomic: the old file is replaced in one step


def course_names() -> list[str]:
    """Exact names of all existing courses."""
    return [c["name"] for c in load(constants.COURSES)]
