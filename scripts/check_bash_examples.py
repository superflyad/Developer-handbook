#!/usr/bin/env python3
"""Run explicitly selected handbook exercises in disposable Bash sessions."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import time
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

    check_container_signal_lab()


def check_container_signal_lab() -> None:
    chapter = ROOT / "handbook/containers/82-container-processes-signals-and-lifecycle.md"
    example = chapter.read_text(encoding="utf-8").split("## 20.", 1)[1].split("## 21.", 1)[0]
    service, = re.findall(r"^\x60{3}python\n(.*?)\n\x60{3}$", example, re.MULTILINE | re.DOTALL)
    dockerfile, = re.findall(r"^\x60{3}dockerfile\n(.*?)\n\x60{3}$", example, re.MULTILINE | re.DOTALL)
    base_image = "docker.io/library/python:3.14-slim@sha256:8548aabd3961a19911cca28aabb3791b9301a018a99af27e5105b49db1b15b12"
    print("Checking the Chapter 82 container signal lifecycle on Linux", flush=True)

    def docker(*arguments: str, cwd: Path, timeout: int = 20) -> str:
        return subprocess.check_output(
            ["docker", *arguments], cwd=cwd, text=True, encoding="utf-8",
            stderr=subprocess.STDOUT, timeout=timeout,
        ).strip()

    with TemporaryDirectory(prefix="handbook-signal-lab-") as directory:
        work = Path(directory)
        (work / "test_service_lifecycle.py").write_text(service + "\n", encoding="utf-8")
        (work / "Dockerfile").write_text(dockerfile + "\n", encoding="utf-8")
        subprocess.run([sys.executable, "test_service_lifecycle.py"], cwd=work, check=True, timeout=20)
        print(docker(
            "build", "--iidfile", "lab-image.id", "--build-arg", f"PYTHON_IMAGE={base_image}",
            ".", cwd=work, timeout=150,
        ), flush=True)
        image = (work / "lab-image.id").read_text(encoding="utf-8").strip()
        restrictions = ("--detach", "--network", "none", "--read-only", "--cap-drop", "ALL")
        containers: list[str] = []
        try:
            graceful = docker("run", *restrictions, image, cwd=work)
            containers.append(graceful)
            deadline = time.monotonic() + 10
            while "READY pid=1" not in docker("logs", graceful, cwd=work):
                if time.monotonic() >= deadline:
                    raise SystemExit("The service did not report readiness as container PID 1")
                time.sleep(0.1)

            began = time.monotonic()
            docker("stop", "--timeout", "5", graceful, cwd=work, timeout=12)
            elapsed = time.monotonic() - began
            log = docker("logs", graceful, cwd=work)
            code = docker("inspect", "--format", "{{.State.ExitCode}}", graceful, cwd=work)
            if code != "0" or "STOP_REQUESTED signal=15" not in log or "STOPPED clean=true" not in log:
                raise SystemExit(f"Graceful stop did not produce the expected exit and logs: {code}, {log}")
            print(f"Container PID 1 handled SIGTERM and exited 0 after {elapsed:.2f} seconds.", flush=True)

            failing = docker("run", *restrictions, image, "--fail", cwd=work)
            containers.append(failing)
            fail_code = docker("wait", failing, cwd=work)
            fail_log = docker("logs", failing, cwd=work)
            if fail_code != "7" or "synthetic service failure" not in fail_log:
                raise SystemExit(f"Expected synthetic exit 7: {fail_code}, {fail_log}")
            print("The same image reported synthetic exit 7 under --fail.", flush=True)
        finally:
            for container in containers:
                docker("rm", "--force", container, cwd=work)
    print("Verified the POSIX tests and both final-image lifecycle paths.", flush=True)


if __name__ == "__main__":
    main()
