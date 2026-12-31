import hashlib
import platform
import re
import sqlite3
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

CASES = (
    ("handbook/appendices/engineering-patterns.md", "### Practice: locate the retry boundary"),
    ("handbook/appendices/engineering-patterns.md", "### Practice: match an import to its actual source file"),
    ("handbook/appendices/engineering-patterns.md", "### Practice: keep filenames intact between tools"),
    ("handbook/automation/73-testing-linting-and-type-checking-automation.md", "### Practice: use a negative control for a regression test"),
    ("handbook/system-design/112-messaging-events-and-asynchronous-workflows.md", "### Practice: count delivery attempts and completed effects"),
    ("HOW_TO_USE_THIS_HANDBOOK.md", "### Check a version-sensitive claim against the running program"),
)

print(platform.platform(), "Python", platform.python_version(), "SQLite", sqlite3.sqlite_version)
print(subprocess.check_output(["git", "--version"], text=True).strip())
with TemporaryDirectory(prefix="handbook-cross-chapter-") as directory:
    root = Path(directory)
    for number, (relative, heading) in enumerate(CASES, start=1):
        path = Path(relative)
        source = path.read_text(encoding="utf-8")
        anchor = "\n" + heading + "\n"
        assert source.count(anchor) == 1, (path, heading)
        body = re.split(r"(?m)^#{1,6} ", source.split(anchor, 1)[1], maxsplit=1)[0]
        snippet, = re.findall(r"(?ms)^\x60{3}python\n(.*?)^\x60{3}$", body)
        example = root / f"example-{number}.py"
        example.write_text(snippet, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(example)], cwd=root, capture_output=True, text=True, timeout=25,
        )
        print(heading.lstrip("# "), hashlib.sha256(snippet.encode("utf-8")).hexdigest())
        print(result.stdout.rstrip())
        if result.returncode:
            raise SystemExit(result.stderr)
        if "reader's side" in heading:
            actual = result.stdout.splitlines()
            assert actual[2:4] == ["expanded positional ValueError", "expanded by_name ('r17', 'ready')"]
            assert actual[-1] == "renamed by_name KeyError"
print(f"Verified the exact {len(CASES)} cross-chapter exercises.")
