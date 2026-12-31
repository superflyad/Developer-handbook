#!/usr/bin/env python3
"""Run explicitly selected handbook exercises in disposable Bash sessions."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
EXERCISES = (
    ("handbook/foundations/05-the-shell.md", "shell-command-lookup"),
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

    check_volume_lab()


def check_volume_lab() -> None:
    chapter = ROOT / "handbook/containers/83-container-filesystems-volumes-and-persistent-data.md"
    source = chapter.read_text(encoding="utf-8")
    model = source.split("## 21.", 1)[1].split("## 22.", 1)[0]
    runtime = source.split("## 22.", 1)[1].split("## 23.", 1)[0]
    tests, = re.findall(r"^\x60{3}python\n(.*?)\n\x60{3}$", model, re.MULTILINE | re.DOTALL)
    lab, = re.findall(r"^\x60{3}bash\n(.*?)\n\x60{3}$", runtime, re.MULTILINE | re.DOTALL)
    image = "docker.io/library/alpine:3.23.4@sha256:4d889c14e7d5a73929ab00be2ef8ff22437e7cbc545931e52554a7b00e123d8b"
    print("Checking the Chapter 83 storage model and volume replacement on Linux", flush=True)
    subprocess.run(["docker", "pull", "--platform", "linux/amd64", image], check=True, timeout=90)
    with TemporaryDirectory(prefix="handbook-volume-observation-") as directory:
        (Path(directory) / "test_storage_lifecycle.py").write_text(tests + "\n", encoding="utf-8")
        subprocess.run(
            [sys.executable, "-m", "unittest", "-v", "test_storage_lifecycle.py"],
            cwd=directory,
            check=True,
            timeout=15,
        )
        result = subprocess.run(
            ["bash", "--noprofile", "--norc", "-s"],
            input=lab,
            text=True,
            encoding="utf-8",
            cwd=directory,
            env={**os.environ, "HANDBOOK_LAB_IMAGE": image},
            capture_output=True,
            timeout=45,
        )
    print(result.stdout, end="", flush=True)
    if result.returncode:
        raise SystemExit(result.stderr or "The container volume lab failed")
    if "verified volume data, fresh writable state, and tmpfs" not in result.stdout:
        raise SystemExit("The replacement check did not run")
    resources = dict(re.findall(r"(?m)^(lab-volume|first-container|second-container)=(\S+)$", result.stdout))
    if len(resources) != 3 or resources["first-container"] == resources["second-container"]:
        raise SystemExit("Expected two different container identifiers and one volume identifier")
    running_or_stopped = subprocess.check_output(
        ["docker", "ps", "--all", "--quiet", "--no-trunc"], text=True, encoding="utf-8", timeout=15,
    ).splitlines()
    volumes = subprocess.check_output(
        ["docker", "volume", "ls", "--quiet"], text=True, encoding="utf-8", timeout=15,
    ).splitlines()
    if resources["first-container"] in running_or_stopped or resources["second-container"] in running_or_stopped:
        raise SystemExit("A lab container remained after cleanup")
    if resources["lab-volume"] in volumes:
        raise SystemExit("The lab volume remained after cleanup")
    print("Verified volume persistence, discarded instance state, and exact-resource cleanup.", flush=True)


if __name__ == "__main__":
    main()
