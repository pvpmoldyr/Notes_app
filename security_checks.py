"""Task 6 (DAST-style): safe runtime checks with hostile input.
Run from the project root:  python security_checks.py
Works only on a temporary folder; the real notes.json is never touched."""
import contextlib
import io
import pathlib
import tempfile
import time

from notes.cli import main
from notes.service import NoteService

tmp = pathlib.Path(tempfile.mkdtemp())
svc = NoteService(tmp / "notes.json")


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv, service=svc)
    return code, out.getvalue(), err.getvalue()


def show(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")


payloads = {
    "HTML/script": "<script>alert(1)</script>",
    "SQL-like": "'; DROP TABLE notes; --",
    "path-like": "../../etc/passwd",
}
for name, p in payloads.items():
    run(["add", p, "body"])
    code, out, _ = run(["search", p])
    show(f"{name} payload is stored and found as plain text", code == 0 and p in out)

show("no extra files were created by path-like input",
     sorted(f.name for f in tmp.iterdir()) == ["notes.json"],
     f"(files: {[f.name for f in tmp.iterdir()]})")

before = len(svc.list_all())
run(["add", 'x"},{"id":99,"title":"evil', "y"])
show("JSON-breaking quotes do not inject a second note",
     len(svc.list_all()) == before + 1)

t = time.perf_counter()
code, _, _ = run(["search", "a" * 1_000_000])
show("1,000,000-character keyword is handled", code == 0,
     f"({(time.perf_counter() - t) * 1000:.0f} ms)")

t = time.perf_counter()
code, _, _ = run(["add", "big", "z" * 1_000_000])
show("1 MB note text is saved", code == 0, f"({(time.perf_counter() - t) * 1000:.0f} ms)")

code, _, _ = run(["search", "milk\x00"])
show("null character in keyword does not crash", code == 0)

bad = tmp / "tampered.json"
bad.write_text('[{"id":1,"title":"t","text":"x","created_at":"d","admin":true}]',
               encoding="utf-8")
out, err = io.StringIO(), io.StringIO()
with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
    code = main(["list"], service=NoteService(bad))
show("tampered notes.json gives a clean error, not a crash",
     code == 1 and "Cannot read notes file" in err.getvalue())