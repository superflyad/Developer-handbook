#!/usr/bin/env python3
"""Run explicitly selected handbook exercises in disposable Bash sessions."""

from __future__ import annotations

import os
import hashlib
import io
import json
import re
import subprocess
import tarfile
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

    check_oci_build_lab()


def check_oci_build_lab() -> None:
    chapter = ROOT / "handbook/containers/80-reproducible-and-efficient-container-builds.md"
    sample = chapter.read_text(encoding="utf-8").split("## 17.", 1)[1].split("## 18.", 1)[0]
    dockerfile, = re.findall(r"^\x60{3}dockerfile\n(.*?)\n\x60{3}$", sample, re.MULTILINE | re.DOTALL)
    wrapper, = re.findall(r"^\x60{3}bash\n(.*?)\n\x60{3}$", sample, re.MULTILINE | re.DOTALL)
    image = "docker.io/library/python:3.14-slim@sha256:8548aabd3961a19911cca28aabb3791b9301a018a99af27e5105b49db1b15b12"
    builder = f"handbook-oci-{os.environ['GITHUB_RUN_ID']}-{os.environ['GITHUB_RUN_ATTEMPT']}"
    print("Checking the Chapter 80 Dockerfile and wrapper on Linux", flush=True)
    with TemporaryDirectory(prefix="handbook-oci-build-") as directory:
        work = Path(directory)
        (work / "Dockerfile").write_text(dockerfile + "\n", encoding="utf-8")
        (work / "requirements.lock").write_text(
            "idna==3.11 --hash=sha256:771a87f49d9defaf64091e6e6fe9c18d4833f140bd19464795bc32d966ca37ea\n",
            encoding="utf-8",
        )
        (work / "src").mkdir()
        application = (
            "import idna\n\n"
            "def report():\n"
            "    return idna.encode('example.test').decode('ascii')\n\n"
            "if __name__ == '__main__':\n"
            "    print(report())\n"
        ).encode("utf-8")
        (work / "src/main.py").write_bytes(application)
        (work / "tests").mkdir()
        (work / "tests/test_main.py").write_text(
            "import unittest\nfrom src.main import report\n\n"
            "class RuntimeTests(unittest.TestCase):\n"
            "    def test_report(self):\n"
            "        self.assertEqual(report(), 'example.test')\n",
            encoding="utf-8",
        )
        subprocess.run(["git", "init", "--quiet"], cwd=work, check=True, timeout=15)
        subprocess.run(["git", "add", "Dockerfile", "requirements.lock", "src", "tests"], cwd=work, check=True, timeout=15)
        subprocess.run(
            ["git", "-c", "user.name=Lab fixture", "-c", "user.email=fixture@example.invalid", "commit", "--quiet", "-m", "Fixture"],
            cwd=work,
            check=True,
            timeout=20,
        )
        subprocess.run(
            ["docker", "buildx", "create", "--name", builder, "--driver", "docker-container"],
            check=True,
            timeout=45,
        )
        try:
            subprocess.run(["docker", "buildx", "inspect", builder, "--bootstrap"], check=True, timeout=90)
            subprocess.run(
                ["bash", "--noprofile", "--norc", "-s"],
                input=wrapper,
                text=True,
                encoding="utf-8",
                cwd=work,
                env={
                    **os.environ,
                    "BUILD_IMAGE": image,
                    "RUNTIME_IMAGE": image,
                    "BUILDX_BUILDER": builder,
                },
                check=True,
                timeout=300,
            )
            verify_oci_archive(work / "dist/application.oci.tar", application)
        finally:
            subprocess.run(["docker", "buildx", "rm", builder], check=True, timeout=60)


def verify_oci_archive(path: Path, application: bytes) -> None:
    with tarfile.open(path, "r") as archive:
        index = json.load(archive.extractfile("index.json"))

        def verified_blob(descriptor: dict) -> bytes:
            digest = descriptor["digest"]
            algorithm, encoded = digest.split(":", 1)
            if algorithm != "sha256" or not re.fullmatch("[0-9a-f]{64}", encoded):
                raise SystemExit("Unexpected OCI descriptor digest")
            content = archive.extractfile(f"blobs/sha256/{encoded}").read()
            if len(content) != descriptor["size"] or hashlib.sha256(content).hexdigest() != encoded:
                raise SystemExit("OCI descriptor differs from exported bytes")
            return content

        def platform_manifests(entries: list[dict]):
            for entry in entries:
                if entry.get("mediaType") in {
                    "application/vnd.oci.image.index.v1+json",
                    "application/vnd.docker.distribution.manifest.list.v2+json",
                }:
                    nested = json.loads(verified_blob(entry))
                    yield from platform_manifests(nested["manifests"])
                else:
                    platform = entry.get("platform", {})
                    if platform.get("os") == "linux" and platform.get("architecture") == "amd64":
                        yield entry

        selected, = platform_manifests(index["manifests"])
        manifest = json.loads(verified_blob(selected))
        config = json.loads(verified_blob(manifest["config"]))["config"]
        if config["User"] != "65532:65532" or config["Entrypoint"] != ["python", "-m", "src.main"]:
            raise SystemExit("The exported runtime does not contain the declared user and entry point")
        with tarfile.open(fileobj=io.BytesIO(verified_blob(manifest["layers"][-1])), mode="r:*") as layer:
            source = next(member for member in layer.getmembers() if member.name.lstrip("./") == "app/src/main.py")
            if layer.extractfile(source).read() != application:
                raise SystemExit("The final layer does not contain the source from the tested stage")
    print(f"Verified live Buildx check, test stage, and OCI runtime export at {selected['digest']}.", flush=True)


if __name__ == "__main__":
    main()
