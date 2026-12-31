import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

bash = shutil.which("bash") if os.name != "nt" else "C:/Program Files/Git/bin/bash.exe"
powershell = sys.argv[1] if len(sys.argv) > 1 else shutil.which("pwsh")
assert bash and powershell
print(sys.version.splitlines()[0])
print(subprocess.check_output([bash, "--version"], text=True).splitlines()[0])
print(subprocess.check_output([powershell, "--version"], text=True).strip())

commands = {
    "bash": ([bash, "--noprofile", "--norc"], "practice.sh"),
    "powershell": ([powershell, "-NoProfile", "-File"], "practice.ps1"),
}
python_fixtures = {
    "native-byte-redirection": "emit_bytes.py",
    "empty-child-environment": "show_mode.py",
    "native-argument-vector": "show_args.py",
    "project-structured-pipe-data": "read_record.py",
    "cross-shell-file-publish": "emit_report.py",
}
file_fixtures = {
    "literal-bracket-path": {"report[1].txt": b"literal record\n", "report1.txt": b"pattern record\n"},
    "text-search-case": {"status.txt": b"READY r17\nready r18\n"},
    "project-structured-pipe-data": {"report.txt": b"abc"},
    "cross-shell-file-publish": {"retry[0].txt": b"0", "retry0.txt": b"3"},
}
expectations = {
    "native-exit-record": (
        ["native exit 7; most recent status 0"],
        ["native exit 7; native success False", "diagnostic success True; last native exit 7"],
    ),
    "empty-child-environment": (
        ["absent", "present ''", "absent", "present 'review'"],
        ["absent", "present ''", "present 'review'"],
    ),
    "literal-bracket-path": (["pattern record", "literal record"],) * 2,
    "native-argument-vector": (['["two words", "", "*.txt", "cost=$5"]'],) * 2,
    "text-search-case": (["ready r18", "no-match exit 1"], ["counts 2 1 0"]),
    "resolve-shadowed-command": (
        ["function", "fixture function", "native executable"],
        ["Function", "fixture function", "native executable"],
    ),
    "startup-inherited-value": (["parent", "startup-file"], ["parent"]),
    "hidden-listing-selection": (
        ["default: <visible.txt>", "dotglob: <.note.txt>", "dotglob: <visible.txt>"], None,
    ),
    "project-structured-pipe-data": (["received Name and Length"],) * 2,
}


def run_shell(name, language, code, all_snippets):
    command, filename = commands[language]
    with TemporaryDirectory(prefix="handbook-v18-shell-") as directory:
        root = Path(directory)
        if name in python_fixtures:
            (root / python_fixtures[name]).write_text(all_snippets["python"], encoding="utf-8")
        for path, contents in file_fixtures.get(name, {}).items():
            (root / path).write_bytes(contents)
        script = root / filename
        script.write_text(code, encoding="utf-8", newline="\n")
        result = subprocess.run([*command, str(script)], cwd=root, capture_output=True, text=True, timeout=30)
        assert result.returncode == 0, (name, language, result.stdout, result.stderr)
        rows = result.stdout.splitlines()
        if name in expectations:
            expected = expectations[name][language == "powershell"]
            if expected is not None:
                assert rows == expected, (name, language, rows)
        if name == "native-byte-redirection":
            expected_bytes = bytes([0, 255, 10, 13])
            assert (root / "direct.bin").read_bytes() == expected_bytes
            assert "fixture diagnostic" in (root / "diagnostic.txt").read_text(encoding="utf-8", errors="replace")
            if language == "powershell":
                assert (root / "through-cmdlet.bin").read_bytes() != expected_bytes
        if name == "cross-shell-file-publish":
            assert "report verified" in result.stdout
            assert (root / "candidate.json").read_bytes() == b'{"name":"retry[0].txt","limit":0}\n'
        print("result", name, language, " | ".join(rows))


def run_python(name, code):
    with TemporaryDirectory(prefix="handbook-v18-python-") as directory:
        root = Path(directory)
        script = root / "practice.py"
        script.write_text(code, encoding="utf-8", newline="\n")
        args = [bash] if name == "shell-script-line-endings" else []
        result = subprocess.run(
            [sys.executable, str(script), *args], cwd=root, capture_output=True, text=True, timeout=70,
        )
        assert result.returncode == 0, (name, result.stdout, result.stderr)
        print("result", name, "python", " | ".join(result.stdout.splitlines()))


cases_path = Path(__file__).with_name("v18-runtime-cases.json")
cases = json.loads(cases_path.read_text(encoding="utf-8"))
assert len(cases) == len({name for name, _, _ in cases}) == 23
for name, path, heading in cases:
    marker = "\n" + heading + "\n"
    chapter = Path(path).read_text(encoding="utf-8")
    assert chapter.count(marker) == 1, (path, heading)
    section = re.split(r"(?m)^#{1,6} ", chapter.split(marker, 1)[1], maxsplit=1)[0]
    blocks = re.findall(r"(?ms)^\x60{3}(\w+)\n(.*?)^\x60{3}$", section)
    snippets = dict(blocks)
    assert snippets and len(snippets) == len(blocks), (name, list(snippets))
    for language, code in snippets.items():
        print("snippet", name, language, hashlib.sha256(code.encode("utf-8")).hexdigest())
    if snippets.keys() == {"python"}:
        run_python(name, snippets["python"])
    else:
        assert {"bash", "powershell"} <= snippets.keys() <= {"python", "bash", "powershell"}, (name, snippets.keys())
        for language in commands:
            run_shell(name, language, snippets[language], snippets)

print("Verified 23 executable v1.8.0 manuscript practices.")
