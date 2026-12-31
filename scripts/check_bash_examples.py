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

    check_network_lab()


def check_network_lab() -> None:
    chapter = ROOT / "handbook/containers/84-container-networking-ports-and-service-discovery.md"
    sample = chapter.read_text(encoding="utf-8").split("## 23.", 1)[1].split("## 24.", 1)[0]
    lab, = re.findall(r"^\x60{3}bash\n(.*?)\n\x60{3}$", sample, re.MULTILINE | re.DOTALL)
    image = "docker.io/library/alpine:3.23.4@sha256:4d889c14e7d5a73929ab00be2ef8ff22437e7cbc545931e52554a7b00e123d8b"
    print("Checking the Chapter 84 peer and host network paths on Linux", flush=True)
    subprocess.run(["docker", "pull", "--platform", "linux/amd64", image], check=True, timeout=90)
    with TemporaryDirectory(prefix="handbook-network-observation-") as directory:
        result = subprocess.run(
            ["bash", "--noprofile", "--norc", "-s"],
            input=lab,
            text=True,
            encoding="utf-8",
            cwd=directory,
            env={**os.environ, "HANDBOOK_LAB_IMAGE": image},
            capture_output=True,
            timeout=60,
        )
    print(result.stdout, end="", flush=True)
    if result.returncode:
        raise SystemExit(result.stderr or "The exact container networking lab failed")
    for expected in (
        r"(?m)^peer endpoint: http://api:8080$",
        r"(?m)^host endpoint: http://127\.0\.0\.1:[0-9]+$",
        r"(?m)^both paths returned network-path-ok$",
    ):
        if not re.search(expected, result.stdout):
            raise SystemExit(f"Missing expected output: {expected}")
    ids = dict(re.findall(r"(?m)^(network-id|server-id)=([0-9a-f]{64})$", result.stdout))
    if len(ids) != 2:
        raise SystemExit("The lab did not record the new network and container")
    networks = subprocess.check_output(
        ["docker", "network", "ls", "--quiet", "--no-trunc"], text=True, encoding="utf-8", timeout=15,
    ).splitlines()
    containers = subprocess.check_output(
        ["docker", "ps", "--all", "--quiet", "--no-trunc"],
        text=True, encoding="utf-8", timeout=15,
    ).splitlines()
    if ids["network-id"] in networks or ids["server-id"] in containers:
        raise SystemExit("The lab's network or server remained after cleanup")
    print("Verified live bridge DNS, loopback publication, and exact-resource cleanup.", flush=True)


if __name__ == "__main__":
    main()
