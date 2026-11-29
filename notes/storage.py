import json
import os
from dataclasses import asdict
from pathlib import Path

from .models import Note

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "notes.json"

def _to_note(item):
    """Build a Note from one JSON item and check the field types."""
    note = Note(**item)  # TypeError for missing/unknown fields or a non-dict item
    if not (
        isinstance(note.id, int)
        and not isinstance(note.id, bool)
        and isinstance(note.title, str)
        and isinstance(note.text, str)
        and isinstance(note.created_at, str)
    ):
        raise TypeError("wrong field type in note")
    return note


def load_notes(path=DEFAULT_PATH):
    """Return the list of saved notes (empty list if the file doesn't exist).

    Raises ValueError with a clear message if the file is corrupted.
    """
    path = Path(path)
    if not path.exists():
        return []
    try:
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
        return [_to_note(item) for item in data]
    except (json.JSONDecodeError, TypeError) as error:
        raise ValueError(f"Cannot read notes file {path.name}: {error}") from error


def save_notes(notes, path=DEFAULT_PATH):
    """Write all notes to the JSON file (temp file first, then replace)."""
    path = Path(path)
    tmp_path = path.with_name(path.name + ".tmp")
    try:
        with tmp_path.open("w", encoding="utf-8") as f:
            json.dump([asdict(n) for n in notes], f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, path)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise