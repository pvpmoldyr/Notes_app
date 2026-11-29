"""Evidence for Task 5: reproduces review findings on a temporary file.
Run from the project root:  python review_probes.py
It never touches the real notes.json."""
import contextlib
import io
import pathlib
import subprocess
import sys
import tempfile
import time

from notes.cli import main
from notes.service import NoteService
from notes.storage import save_notes
from notes.models import Note

tmp = pathlib.Path(tempfile.mkdtemp())


def svc(name):
    return NoteService(tmp / name)


print("F4  lower() vs casefold: note 'Straße', keyword 'STRASSE'")
s = svc("f4.json"); s.add("Straße", "x")
print("    result:", [n.title for n in s.search("STRASSE")], "(empty = missed match)")

print("F5  zero-width space accepted as keyword")
s = svc("f5.json"); s.add("a", "b")
print("    result:", s.search("\u200b"), "(no error raised)")

print("F6  terminal escape characters are printed raw")
s = svc("f6.json"); s.add("t", "\x1b[31mRED\x1b[0m")
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    main(["list"], service=s)
print("    raw ESC in output:", "\x1b" in buf.getvalue())

print("F7  id reuse after delete")
s = svc("f7.json"); s.add("one", "a"); n2 = s.add("two", "b"); s.delete(n2.id)
n3 = s.add("three", "c")
print(f"    deleted id {n2.id}, next new note gets id {n3.id}")

print("F9  CLI argument edge cases (exit codes)")
for args in (["search", "-milk"], ["search"]):
    r = subprocess.run([sys.executable, "-m", "notes.cli", *args],
                       capture_output=True, text=True)
    print(f"    {' '.join(args):14} -> exit code {r.returncode}")

print("F10 speed with 20000 notes")
path = tmp / "f10.json"
save_notes([Note(i, f"title {i}", f"text {i}") for i in range(1, 20001)], path)
t = time.perf_counter(); NoteService(path).search("19999")
print(f"    search took {(time.perf_counter() - t) * 1000:.0f} ms")

print("F11 search(None) on the service (not reachable from the CLI)")
try:
    svc("f11.json").search(None)
except Exception as e:
    print("   ", type(e).__name__)