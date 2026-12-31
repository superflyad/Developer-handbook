import hashlib
import re
import subprocess
import sys
import sqlite3
import platform
from pathlib import Path
from tempfile import TemporaryDirectory

cases = (
    ("handbook/automation/73-testing-linting-and-type-checking-automation.md", "### Practice: establish the failing case before editing"),
    ("handbook/automation/75-task-runners-builds-and-repeatable-environments.md", "### Practice: give the focused check a repeatable entry point"),
    ("handbook/system-design/107-interfaces-contracts-and-evolution.md", "### Practice: test a persisted setting against old and new readers"),
    ("handbook/git/27-reading-history-and-investigating-changes.md", "### Practice: trace the revision that changed a default"),
    ("handbook/automation/67-structured-inputs-outputs-and-data-formats.md", "### Practice: check field presence across a partial update"),
    ("handbook/system-design/108-data-models-and-storage-selection.md", "### Practice: verify the old reader after adding a column"),
    ("handbook/system-design/108-data-models-and-storage-selection.md", "### Practice: verify the database after a migration aborts"),
    ("handbook/git/32-rebasing-cherry-picking-and-history-rewriting.md", "### Practice: compare two review rounds after rebasing"),
    ("handbook/git/33-undoing-changes-and-recovering-work.md", "### Practice: separate a source revert from data recovery"),
    ("handbook/automation/73-testing-linting-and-type-checking-automation.md", "### Practice: verify that a database fixture enforces its contract"),
    ("handbook/automation/76-scheduling-concurrency-and-work-queues.md", "### Practice: distinguish queued cancellation from active work"),
    ("handbook/observability/123-cpu-profiling-and-concurrency-bottlenecks.md", "### Practice: compare performance only after verifying the result"),
    ("handbook/automation/68-python-programs-modules-and-the-standard-library.md", "### Practice: check import behavior separately from command execution"),
    ("handbook/automation/70-subprocesses-http-clients-and-external-boundaries.md", "### Practice: compare a retry hint with the remaining deadline"),
    ("handbook/operating-systems/42-process-creation-execution-and-lifecycle.md", "### Practice: separate stored settings from a process's startup state"),
    ("handbook/system-design/116-architecture-decisions-tradeoffs-and-evolution.md", "### Practice: measure the data condition for an older fallback"),
    ("handbook/observability/126-load-testing-capacity-planning-and-failure-injection.md", "### Practice: carry the success denominator into a latency review"),
    ("handbook/git/32-rebasing-cherry-picking-and-history-rewriting.md", "### Practice: verify the backported behavior on its own branch"),
    ("handbook/observability/119-reproducing-failures-and-building-minimal-cases.md", "### Practice: prove a sanitized fixture still fails the same way"),
    ("handbook/system-design/108-data-models-and-storage-selection.md", "### Practice: check what a successful restore actually contains"),
)

print(platform.platform(), "Python", platform.python_version(), "SQLite", sqlite3.sqlite_version)
print(subprocess.check_output(["git", "--version"], text=True).strip())
with TemporaryDirectory(prefix="handbook-delivery-practice-") as directory:
    root = Path(directory)
    for path, heading in cases:
        manuscript = Path(path).read_text(encoding="utf-8")
        marker = f"\n{heading}\n"
        assert manuscript.count(marker) == 1
        section = re.split(r"(?m)^#{1,6} ", manuscript.split(marker, 1)[1], maxsplit=1)[0]
        snippet, = re.findall(r"(?ms)^\x60{3}python\n(.*?)^\x60{3}$", section)
        digest = hashlib.sha256(snippet.encode()).hexdigest()
        print(heading.lstrip("# "), digest)
        script = root / "test_retry_limit.py"
        script.write_text(snippet, encoding="utf-8")
        run = subprocess.run(
            [sys.executable, str(script)], cwd=root, capture_output=True, text=True, timeout=30,
        )
        if heading == cases[0][1]:
            assert run.returncode == 1 and run.stderr.count(" ... FAIL") <= 1
            assert "FAIL: test_zero_disables_retries" in run.stderr
            assert "Ran 5 tests" in run.stderr and "failures=1" in run.stderr
            assert snippet.count("return selected or 3") == 1
            corrected = snippet.replace("return selected or 3", "return 3 if selected is None else selected")
            script.write_text(corrected, encoding="utf-8")
            fixed = subprocess.run(
                [sys.executable, str(script)], cwd=root, capture_output=True, text=True, timeout=30,
            )
            assert fixed.returncode == 0 and "Ran 5 tests" in fixed.stderr
            print("original failed only on zero; the corrected version passed all five checks")
        else:
            assert run.returncode == 0, run.stderr
            print(run.stdout.rstrip())
print("Verified the exact 20 v1.7.0 delivery fixtures.")
