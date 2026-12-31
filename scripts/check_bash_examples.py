#!/usr/bin/env python3
"""Run explicitly selected handbook exercises in disposable Bash sessions."""

from __future__ import annotations

import os
import re
import subprocess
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

    check_container_lab()


def check_container_lab() -> None:
    chapter = ROOT / "handbook/containers/78-why-containers-work-isolation-not-tiny-virtual-machines.md"
    laboratory = chapter.read_text(encoding="utf-8").split("## 18.", 1)[1].split("## 19.", 1)[0]
    matches = re.findall(r"^\x60{3}bash\n(.*?)\n\x60{3}$", laboratory, re.MULTILINE | re.DOTALL)
    if len(matches) != 1:
        raise SystemExit("Expected one Bash script in the container isolation lab")

    image = "docker.io/library/alpine:3.23.4@sha256:4d889c14e7d5a73929ab00be2ef8ff22437e7cbc545931e52554a7b00e123d8b"
    print("Checking the Chapter 78 container isolation lab on Linux", flush=True)
    subprocess.run(
        ["docker", "pull", "--platform", "linux/amd64", image],
        check=True,
        timeout=90,
    )
    with TemporaryDirectory(prefix="handbook-container-observation-") as directory:
        observation = subprocess.run(
            ["bash", "--noprofile", "--norc", "-s"],
            cwd=directory,
            env={**os.environ, "HANDBOOK_LAB_IMAGE": image},
            input=matches[0],
            text=True,
            encoding="utf-8",
            capture_output=True,
            timeout=60,
        )
    print(observation.stdout, end="")
    if observation.returncode:
        raise SystemExit(observation.stderr or "The live container exercise failed")

    expected = (
        r"engine-pid=[1-9][0-9]*",
        r"rootfs-readonly=true pids-limit=64",
        r"(?m)^CapEff:\s+0+$",
        r"(?m)^NoNewPrivs:\s+1$",
        r"root mount options=ro(?:,|$)",
        r"tmpfs accepted a write from the configured user",
    )
    for evidence in expected:
        if re.search(evidence, observation.stdout) is None:
            raise SystemExit(f"Missing expected live evidence: {evidence}")
    container = re.search(r"(?m)^container=([0-9a-f]{64})", observation.stdout)
    if not container:
        raise SystemExit("The lab did not report a container ID")
    remaining = subprocess.check_output(
        ["docker", "ps", "--all", "--quiet", "--no-trunc", "--filter", f"id={container.group(1)}"],
        text=True,
        encoding="utf-8",
        timeout=15,
    )
    if remaining.strip():
        raise SystemExit("The lab container still exists after cleanup")
    print("Verified live isolation evidence and exact-container cleanup.", flush=True)


if __name__ == "__main__":
    main()
