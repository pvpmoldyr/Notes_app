import pytest

from notes.models import Note
from notes.storage import load_notes, save_notes


def test_load_missing_file_returns_empty_list(tmp_path):
    assert load_notes(tmp_path / "missing.json") == []


def test_save_then_load_roundtrip(tmp_path):
    path = tmp_path / "notes.json"
    notes = [Note(1, "Title", "Text", "2026-01-01T00:00:00")]
    save_notes(notes, path)
    assert load_notes(path) == notes


@pytest.mark.parametrize("content", ["{broken", '[{"x": 1}]', '{"a": 1}', "null"])
def test_load_invalid_content_raises_value_error(tmp_path, content):
    path = tmp_path / "notes.json"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError, match="Cannot read notes file"):
        load_notes(path)

def test_failed_save_keeps_old_file(tmp_path):
    path = tmp_path / "notes.json"
    save_notes([Note(1, "Old", "data", "2026-01-01T00:00:00")], path)
    with pytest.raises(TypeError):
        # a set cannot be written as JSON, so this save fails
        save_notes([Note(2, "Bad", {1, 2}, "2026-01-01T00:00:00")], path)
    assert load_notes(path)[0].title == "Old"
    assert not (tmp_path / "notes.json.tmp").exists()


@pytest.mark.parametrize(
    "content",
    [
        '[{"id": 1, "title": null, "text": "x", "created_at": "d"}]',
        '[{"id": "1", "title": "t", "text": "x", "created_at": "d"}]',
        '[{"id": 1, "title": "t", "text": 5, "created_at": "d"}]',
    ],
)
def test_load_wrong_field_types_raises_value_error(tmp_path, content):
    path = tmp_path / "notes.json"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError, match="Cannot read notes file"):
        load_notes(path)