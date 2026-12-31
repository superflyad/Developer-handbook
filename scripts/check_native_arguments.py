#!/usr/bin/env python3
"""Run the handbook's native-argument practice in both documented shells."""

import json
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
CHAPTER = ROOT / "handbook/terminal/18-quoting-expansion-and-redirection-in-practice.md"
HEADING = "\n### Practice: verify an argument vector in each shell\n"
EXPECTED = ["two words", "", "*.txt", "cost=$5"]


def main() -> None:
    chapter = CHAPTER.read_text(encoding="utf-8")
    if chapter.count(HEADING) != 1:
        raise SystemExit(f"{CHAPTER.name}: expected one native-argument practice")
    content = chapter.split(HEADING, 1)[1]
    section = re.split(r"(?m)^#{1,6} ", content, maxsplit=1)[0]
    blocks = re.findall(r"(?ms)^\x60{3}(\w+)\n(.*?)^\x60{3}$", section)
    scripts = dict(blocks)
    if len(blocks) != 3 or scripts.keys() != {"python", "bash", "powershell"}:
        raise SystemExit(f"{CHAPTER.name}: expected Python, Bash, and PowerShell blocks")

    for executable, language, filename, arguments in (
        ("bash", "bash", "practice.sh", ["--noprofile", "--norc"]),
        ("pwsh", "powershell", "practice.ps1", ["-NoProfile", "-File"]),
    ):
        shell = shutil.which(executable)
        if not shell:
            raise SystemExit(f"Install {executable} to run the native-argument practice")
        with TemporaryDirectory(prefix="handbook-native-arguments-") as directory:
            workspace = Path(directory)
            (workspace / "show_args.py").write_text(scripts["python"], encoding="utf-8")
            sample = workspace / filename
            sample.write_text(scripts[language], encoding="utf-8", newline="\n")
            result = subprocess.check_output(
                [shell, *arguments, str(sample)], cwd=workspace, text=True, timeout=20,
            )
        if json.loads(result) != EXPECTED:
            raise SystemExit(f"{language} passed unexpected native arguments: {result.strip()}")
        print(f"{language}: verified the four handbook arguments")


if __name__ == "__main__":
    main()
