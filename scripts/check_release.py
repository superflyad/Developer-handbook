#!/usr/bin/env python3
"""Verify downloaded handbook release assets against the local Git tag."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from build_book import (
    OUTPUT_STEM,
    ROOT,
    anchor_for,
    canonical_sources,
    git_value,
    sha256,
    verify_artifact,
)


FORMATS = ("md", "html", "epub", "docx", "pdf")
CHECKSUM_LINE = re.compile(r"([a-f0-9]{64}) [ *](.+)")


def read_checksums(path: Path) -> dict[str, str]:
    checksums: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = CHECKSUM_LINE.fullmatch(line)
        if not match:
            raise ValueError(f"{path.name} contains a malformed checksum entry")
        digest, name = match.groups()
        if name in checksums:
            raise ValueError(f"{path.name} lists {name} more than once")
        checksums[name] = digest
    return checksums


def check_release(tag: str, directory: Path) -> None:
    revision = git_value("rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}")
    epoch = int(git_value("show", "-s", "--format=%ct", revision))
    expected_date = datetime.fromtimestamp(epoch, UTC).isoformat()

    manifest_name = f"publication-manifest-{tag}.json"
    artifacts = {
        f"{OUTPUT_STEM}.{extension}": (f"{OUTPUT_STEM}-{tag}.{extension}", extension)
        for extension in FORMATS
    }
    expected_names = {name for name, _ in artifacts.values()} | {manifest_name}

    checksums = read_checksums(directory / "SHA256SUMS.txt")
    if checksums.keys() != expected_names:
        raise ValueError("Checksum list differs from the expected release asset names")
    for name, digest in checksums.items():
        if sha256(directory / name) != digest:
            raise ValueError(f"Checksum mismatch for {name}")

    manifest = json.loads((directory / manifest_name).read_text(encoding="utf-8"))
    if manifest["source_revision"] != revision:
        raise ValueError(
            f"Manifest records {manifest['source_revision']} but {tag} resolves to {revision}"
        )
    if manifest["source_date"] != expected_date:
        raise ValueError(f"Manifest source date differs from the commit tagged {tag}")

    manifest_artifacts = manifest["artifacts"]
    if sorted(entry["path"] for entry in manifest_artifacts) != sorted(artifacts):
        raise ValueError("Manifest does not list the five expected publication formats")

    for entry in manifest_artifacts:
        name, extension = artifacts[entry["path"]]
        asset = directory / name
        if entry["sha256"] != checksums[name] or entry["bytes"] != asset.stat().st_size:
            raise ValueError(f"Manifest artifact metadata differs for {name}")
        verify_artifact(asset, extension)

    sources = manifest["sources"]
    expected_sources = [
        (source.relative_to(ROOT).as_posix(), anchor_for(source))
        for source in canonical_sources(git_value("show", f"{revision}:SUMMARY.md"))
    ]
    if [(entry["path"], entry["anchor"]) for entry in sources] != expected_sources:
        raise ValueError("Manifest sources differ from the tagged publication order or anchors")
    for entry in sources:
        source_path = entry["path"]
        content = subprocess.check_output(
            ["git", "cat-file", "blob", f"{revision}:{source_path}"],
            cwd=ROOT,
        )
        if hashlib.sha256(content).hexdigest() != entry["sha256"]:
            raise ValueError(f"Source checksum mismatch for {source_path} at {tag}")

    print(
        f"Verified {tag} ({revision}), five publication formats, "
        f"and source hashes for {len(sources)} files."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag", help="local tag for the downloaded release")
    parser.add_argument("directory", type=Path, help="directory containing the release assets")
    args = parser.parse_args()
    try:
        check_release(args.tag, args.directory)
    except (KeyError, OSError, RuntimeError, TypeError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Could not verify {args.tag} ({error})") from error


if __name__ == "__main__":
    main()
