import hashlib
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

cases = (
    ("handbook/automation/73-testing-linting-and-type-checking-automation.md",
     "### Practice: establish the failing case before editing"),
    ("handbook/automation/75-task-runners-builds-and-repeatable-environments.md",
     "### Practice: give the focused check a repeatable entry point"),
    ("handbook/system-design/107-interfaces-contracts-and-evolution.md",
     "### Practice: test a persisted setting against old and new readers"),
)

with TemporaryDirectory(prefix="handbook-retry-practice-") as directory:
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
print("Verified the initial v1.7.0 change lifecycle fixtures.")
