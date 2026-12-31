#!/usr/bin/env python3
"""Run explicitly selected handbook exercises in disposable Bash sessions."""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[1]
EXERCISES = (
    ("handbook/foundations/05-the-shell.md", "shell-command-lookup"),
    (
        "handbook/operating-systems/41-space-allocation-caching-and-durability.md",
        "sparse-file-allocation",
    ),
    (
        "handbook/terminal/20-permissions-in-daily-work.md",
        "unix-directory-permissions",
    ),
)


def main() -> None:
    for chapter, name in EXERCISES:
        source = (ROOT / chapter).read_text(encoding="utf-8")
        marker = f"<!-- bash-exercise: {name} -->"
        matches = re.findall(
            rf"^{re.escape(marker)}\n\n```bash\n(.*?)\n```$",
            source,
            flags=re.MULTILINE | re.DOTALL,
        )
        if len(matches) != 1:
            raise SystemExit(f"{chapter}: expected one Bash exercise named {name}")

        print(f"Checking {name} from {chapter}", flush=True)
        with TemporaryDirectory(prefix="handbook-exercise-") as directory:
            subprocess.run(
                ["bash", "--noprofile", "--norc", "-s"],
                input=matches[0],
                text=True,
                encoding="utf-8",
                cwd=directory,
                env={
                    "PATH": os.environ.get("PATH", os.defpath),
                    "TMPDIR": directory,
                    "LC_ALL": "C",
                },
                check=True,
                timeout=20,
            )


    check_image_timestamps()


def check_image_timestamps() -> None:
    chapter = ROOT / "handbook/containers/80-reproducible-and-efficient-container-builds.md"
    sample = chapter.read_text(encoding="utf-8").split("### Practice: isolate a timestamp", 1)[1].split("\n## Common", 1)[0]
    exercise, = re.findall(r"^\x60{3}python\n(.*?)\n\x60{3}$", sample, re.MULTILINE | re.DOTALL)
    builder = f"handbook-time-{uuid4().hex[:10]}"
    subprocess.run(["docker", "buildx", "create", "--driver", "docker-container",
                    "--name", builder], check=True, timeout=20)
    try:
        subprocess.run(["docker", "buildx", "inspect", "--bootstrap", builder],
                       check=True, timeout=90)
        with TemporaryDirectory(prefix="handbook-timestamp-test-") as temporary:
            source = Path(temporary) / "test_image_timestamps.py"
            source.write_text(exercise, encoding="utf-8")
            subprocess.run(["python", "-m", "unittest", "-v", source.name], cwd=temporary,
                           env={**os.environ, "BUILDX_BUILDER": builder}, check=True, timeout=200)
        print("Verified raw layer timestamp differences and stable rewritten OCI identities.", flush=True)
    finally:
        subprocess.run(["docker", "buildx", "rm", builder], check=True, timeout=20)


if __name__ == "__main__":
    main()
