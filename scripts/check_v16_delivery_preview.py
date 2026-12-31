import hashlib
import platform
import re
import sqlite3
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

CASES = (
    ("handbook/automation/76-scheduling-concurrency-and-work-queues.md", "### Practice: verify that shutdown drained admitted work"),
    ("handbook/observability/120-logs-and-structured-events.md", "### Practice: verify context after two requests interleave"),
    ("handbook/aws/105-infrastructure-as-code-and-a-complete-aws-delivery-lifecycle.md", "### Practice: separate no-op, proposed change, and failed plan"),
    ("handbook/automation/71-python-environments-dependencies-and-packaging.md", "### Practice: reproduce package data missing from the wheel"),
    ("handbook/appendices/engineering-patterns.md", "### Practice: reject completion from a former owner"),
    ("handbook/containers/89-a-complete-container-delivery-workflow.md", "### Practice: prove the release target includes its test stage"),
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
            [sys.executable, str(example)], cwd=root, capture_output=True, text=True, timeout=300,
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
