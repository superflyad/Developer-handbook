import hashlib
import platform
import re
import sqlite3
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

CASES = (
    ("handbook/terminal/23-building-an-efficient-command-line-workflow.md", "### Practice: reproduce a change in launch directory"),
    ("handbook/git/36-a-complete-git-change-lifecycle.md", "### Practice: test the files the reviewer will receive"),
    ("handbook/networking/63-a-complete-network-troubleshooting-workflow.md", "### Practice: isolate HTTP authority on one connection"),
    ("handbook/automation/74-idempotency-state-retries-and-recovery.md", "### Practice: publish only a validated report"),
    ("handbook/appendices/engineering-patterns.md", "### Practice: check compatibility from the reader's side"),
    ("handbook/appendices/engineering-patterns.md", "### Practice: verify a read-only connection"),
    ("handbook/appendices/engineering-patterns.md", "### Practice: change the delivery mode without changing policy"),
    ("handbook/appendices/engineering-patterns.md", "### Practice: bound a local helper call"),
    ("handbook/appendices/engineering-patterns.md", "### Practice: make an effective default observable"),
    ("handbook/operating-systems/37-filesystems-as-namespaces-and-persistent-state.md", "### Practice: compare path identity before and after a replacement"),
    ("handbook/foundations/11-the-unix-way-composability-in-practice.md", "### Practice: verify the producer before trusting the record"),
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
