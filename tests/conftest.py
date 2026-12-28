import json
from pathlib import Path

import pytest

from src import constants


@pytest.fixture(autouse=True)
def temp_data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Every test gets its own isolated data folder - real data/ is never touched."""
    (tmp_path / constants.COURSES).write_text(
        json.dumps([{"name": "DS", "lecturer": "Dr. C", "credits": 4}]),
        encoding="utf-8",
    )
    (tmp_path / constants.ASSIGNMENTS).write_text("[]", encoding="utf-8")
    monkeypatch.setattr(constants, "DATA_FOLDER", tmp_path)
    return tmp_path
