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

    image = "docker.io/library/busybox:1.37.0@sha256:aa0fa572d0630601cc88d8f42cd617c4703cef2448bef4a1dbfdcd7c64c39e8a"
    check_network_lab(image)
    check_workload_controls(image)
    check_compose_lab(image)
    check_runtime_limits()


def check_runtime_limits() -> None:
    chapter = ROOT / "handbook/containers/86-resource-limits-health-logs-and-runtime-diagnosis.md"
    sample = chapter.read_text(encoding="utf-8").split("## 29.", 1)[1].split("## 30.", 1)[0]
    lab, = re.findall(r"^\x60{3}bash\n(.*?)\n\x60{3}$", sample, re.MULTILINE | re.DOTALL)
    images = {
        "HANDBOOK_HEALTH_IMAGE": "docker.io/library/busybox:1.37.0@sha256:aa0fa572d0630601cc88d8f42cd617c4703cef2448bef4a1dbfdcd7c64c39e8a",
        "HANDBOOK_OOM_IMAGE": "docker.io/library/python:3.14-slim@sha256:8548aabd3961a19911cca28aabb3791b9301a018a99af27e5105b49db1b15b12",
    }
    for image in images.values():
        subprocess.run(["docker", "pull", "--platform", "linux/amd64", image], check=True, timeout=90)
    with TemporaryDirectory(prefix="handbook-runtime-observation-") as directory:
        script = Path(directory) / "runtime-lab.sh"
        script.write_text(lab, encoding="utf-8")
        result = subprocess.run(
            ["bash", "--noprofile", "--norc", str(script)],
            text=True,
            encoding="utf-8",
            cwd=directory,
            env={**os.environ, **images},
            capture_output=True,
            timeout=55,
        )
    print(result.stdout, end="", flush=True)
    print(result.stderr, end="", flush=True)
    if result.returncode:
        raise SystemExit(f"The exact runtime lab exited with {result.returncode}")
    for expected in (
        r'memory.max=67108864 memory.swap.max=0',
        r'"OOMKilled":true',
        r'"Status":"healthy"',
        r'service-started',
    ):
        if expected not in result.stdout:
            raise SystemExit(f"Missing expected observation: {expected}")
    ids = dict(re.findall(r"(?m)^(service-id|worker-id)=([0-9a-f]{64})$", result.stdout))
    remaining = subprocess.check_output(
        ["docker", "ps", "--all", "--quiet", "--no-trunc"], text=True, encoding="utf-8", timeout=15,
    ).splitlines()
    if len(ids) != 2 or set(ids.values()) & set(remaining):
        raise SystemExit("The lab did not report and then remove both containers")
    print("Verified health, effective cgroup memory and swap limits, runtime OOM status, and cleanup.", flush=True)



def check_network_lab(image: str) -> None:
    chapter = ROOT / "handbook/containers/84-container-networking-ports-and-service-discovery.md"
    sample = chapter.read_text(encoding="utf-8").split("## 23.", 1)[1].split("## 24.", 1)[0]
    lab, = re.findall(r"^\x60{3}bash\n(.*?)\n\x60{3}$", sample, re.MULTILINE | re.DOTALL)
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


def check_compose_lab(image: str) -> None:
    chapter = ROOT / "handbook/containers/85-multi-container-applications-with-compose.md"
    sample = chapter.read_text(encoding="utf-8").split("## 26.", 1)[1].split("## 27.", 1)[0]
    lab, = re.findall(r"^\x60{3}bash\n(.*?)\n\x60{3}$", sample, re.MULTILINE | re.DOTALL)
    print("Checking the Chapter 85 Compose readiness and teardown lab on Linux", flush=True)
    with TemporaryDirectory(prefix="handbook-compose-observation-") as directory:
        workspace = Path(directory)
        scratch = workspace / "scratch"
        scratch.mkdir()
        script = workspace / "compose-lab.sh"
        script.write_text(lab, encoding="utf-8")
        result = subprocess.run(
            ["bash", "--noprofile", "--norc", str(script)],
            text=True,
            encoding="utf-8",
            cwd=directory,
            env={**os.environ, "HANDBOOK_LAB_IMAGE": image, "TMPDIR": str(scratch)},
            capture_output=True,
            timeout=105,
        )
        print(result.stdout, end="", flush=True)
        print(result.stderr, end="", flush=True)
        if result.returncode:
            raise SystemExit(f"The exact Compose lab exited with {result.returncode}")
        if any(scratch.iterdir()):
            raise SystemExit("The lab's temporary Compose file or directory remains")
    project = re.search(r"(?m)^lab-project=([a-z0-9-]+)$", result.stdout)
    volume = re.search(r"(?m)^volume-retained-after-down=(\S+)$", result.stdout)
    if not project or not volume or "peer and host requests returned compose-ready" not in result.stdout:
        raise SystemExit("The Compose lab did not record the expected requests and retained volume")
    initializer_starting = [line for line in result.stderr.splitlines()
                          if line.rstrip().endswith("-initialize-1 Starting")]
    if len(initializer_starting) != 1:
        raise SystemExit("The Compose initializer did not start exactly once")
    project_filter = f"label=com.docker.compose.project={project.group(1)}"
    for arguments in (
        ("ps", "--all", "--quiet"),
        ("network", "ls", "--quiet"),
        ("volume", "ls", "--quiet"),
    ):
        output = subprocess.check_output(
            ["docker", *arguments, "--filter", project_filter],
            text=True, encoding="utf-8", timeout=15,
        )
        if output.strip():
            raise SystemExit("A disposable project resource remained after cleanup")
    print("Verified Compose initialization, both requests, retained volume, and project cleanup.", flush=True)


def check_workload_controls(image: str) -> None:
    chapter = ROOT / "handbook/containers/87-container-security-and-least-privilege.md"
    sample = chapter.read_text(encoding="utf-8").split("## 30.", 1)[1].split("## 31.", 1)[0]
    lab, = re.findall(r"^\x60{3}bash\n(.*?)\n\x60{3}$", sample, re.MULTILINE | re.DOTALL)
    with TemporaryDirectory(prefix="handbook-workload-observation-") as directory:
        script = Path(directory) / "workload-lab.sh"
        script.write_text(lab, encoding="utf-8")
        result = subprocess.run(
            ["bash", "--noprofile", "--norc", str(script)],
            text=True,
            encoding="utf-8",
            cwd=directory,
            env={**os.environ, "HANDBOOK_LAB_IMAGE": image},
            capture_output=True,
            timeout=45,
        )
    print(result.stdout, end="", flush=True)
    print(result.stderr, end="", flush=True)
    if result.returncode:
        raise SystemExit(f"The exact workload controls lab exited with {result.returncode}")
    for expected in (
        "CapEff=0000000000000000 CapBnd=0000000000000000 NoNewPrivs=1 Seccomp=2",
        "read-only-root=yes",
        "temporary-write=ok",
    ):
        if expected not in result.stdout:
            raise SystemExit(f"Missing expected observation: {expected}")
    identity = re.search(r"(?m)^container-id=([0-9a-f]{64})$", result.stdout)
    remaining = subprocess.check_output(
        ["docker", "ps", "--all", "--quiet", "--no-trunc"], text=True, encoding="utf-8", timeout=15,
    ).splitlines()
    if not identity or identity.group(1) in remaining:
        raise SystemExit("The lab did not report and then remove its container")
    print("Verified app identity, process control flags, independent mount checks, and exact cleanup.", flush=True)


if __name__ == "__main__":
    main()
