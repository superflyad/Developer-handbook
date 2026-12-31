#!/usr/bin/env python3
"""Run explicitly selected handbook exercises in disposable Bash sessions."""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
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


    check_kubernetes_readiness()


def check_kubernetes_readiness() -> None:
    chapter = ROOT / "handbook/containers/88-orchestration-foundations-and-kubernetes-mental-models.md"
    section = chapter.read_text(encoding="utf-8").split("### Practice: observe a running Pod", 1)[1]
    section = section.split("\n## 31.", 1)[0]
    sample, = re.findall(r"^\x60{3}bash\n(.*?)\n\x60{3}$", section, re.MULTILINE | re.DOTALL)
    with TemporaryDirectory(prefix="handbook-kind-") as directory:
        sandbox = Path(directory)
        kind = sandbox / "kind"
        kubectl = sandbox / "kubectl"
        kind_url = "https://github.com/kubernetes-sigs/kind/releases/download/v0.33.0/kind-linux-amd64"
        client_url = "https://dl.k8s.io/release/v1.37.0/bin/linux/amd64/kubectl"
        with urlopen(client_url + ".sha256", timeout=30) as response:
            client_hash = response.read().decode("ascii").strip()
        for path, url, expected in (
            (kind, kind_url, "aee6151561422756b764a4ae28e7f44cda5af5a9eead3cc9985112b1de8d8e0d"),
            (kubectl, client_url, client_hash),
        ):
            with urlopen(url, timeout=60) as response:
                binary = response.read(160_000_001)
            if len(binary) > 160_000_000 or hashlib.sha256(binary).hexdigest() != expected:
                raise SystemExit(f"Release checksum mismatch for {path.name}")
            path.write_bytes(binary)
            path.chmod(0o755)

        cluster = f"handbook-ready-{uuid4().hex[:8]}"
        kubeconfig = sandbox / "kubeconfig"
        node = "kindest/node:v1.37.0@sha256:a1ed56cfb0e7b93589bdf97c8cd566405a265939e3620fc4f5de89adff580ae5"
        fixture = "docker.io/library/busybox:1.37.0@sha256:aa0fa572d0630601cc88d8f42cd617c4703cef2448bef4a1dbfdcd7c64c39e8a"
        script = sandbox / "exercise.sh"
        script.write_text(sample, encoding="utf-8")
        env = {
            **os.environ,
            "PATH": str(sandbox) + os.pathsep + os.environ["PATH"],
            "HANDBOOK_KUBECONFIG": str(kubeconfig),
            "HANDBOOK_KIND_CONTEXT": f"kind-{cluster}",
            "HANDBOOK_LAB_IMAGE": fixture,
        }
        try:
            subprocess.run([str(kind), "create", "cluster", "--name", cluster, "--image", node,
                            "--kubeconfig", str(kubeconfig), "--wait", "90s"],
                           check=True, timeout=245)
            result = subprocess.run(["bash", str(script)], env=env, cwd=directory, text=True,
                                    capture_output=True, timeout=175)
            print(result.stdout, end="", flush=True)
            print(result.stderr, end="", flush=True)
            if result.returncode:
                raise SystemExit(f"Exact Kubernetes lab failed with {result.returncode}")
            for line in ("endpoint-ready=false", "http-before-ready=unavailable",
                         "endpoint-ready=true", "http-after-ready=slice-ready"):
                if line not in result.stdout.splitlines():
                    raise SystemExit(f"Missing Kubernetes observation: {line}")
            namespace, = re.findall(r"(?m)^namespace=(handbook-readiness-[a-z0-9]+)$", result.stdout)
            remaining = subprocess.check_output(
                [str(kubectl), "--kubeconfig", str(kubeconfig), "get", "namespace",
                 namespace, "--ignore-not-found", "-o", "name"], text=True, timeout=20,
            )
            if remaining.strip():
                raise SystemExit("The lab namespace remained after cleanup")
            print("Verified ready-state transition, live Service response, and namespace cleanup.", flush=True)
        finally:
            subprocess.run([str(kind), "delete", "cluster", "--name", cluster,
                            "--kubeconfig", str(kubeconfig)], check=True, timeout=45)


if __name__ == "__main__":
    main()
