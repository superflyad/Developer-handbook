import hashlib
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

bash = shutil.which("bash")
powershell = shutil.which("pwsh")
assert bash and powershell
print(subprocess.check_output([bash, "--version"], text=True).splitlines()[0])
print(subprocess.check_output([powershell, "--version"], text=True).strip())

CASES = (
    ("native-byte-redirection", "handbook/foundations/08-standard-input-standard-output-and-standard-error.md", "### Practice: preserve native output bytes through redirection"),
    ("native-exit-record", "handbook/terminal/12-command-line-grammar-and-getting-help.md", "### Practice: save the status from the command you are investigating"),
    ("empty-child-environment", "handbook/foundations/10-environment-variables.md", "### Practice: compare child environment values in Bash and PowerShell"),
)

expected = {
    "native-exit-record": (
        ["native exit 7; most recent status 0"],
        ["native exit 7; native success False", "diagnostic success True; last native exit 7"],
    ),
    "empty-child-environment": (
        ["absent", "present ''", "absent", "present 'review'"],
        ["absent", "present ''", "present 'review'"],
    ),
}
for name, path, heading in CASES:
    text = Path(path).read_text(encoding="utf-8")
    marker = "\n" + heading + "\n"
    assert text.count(marker) == 1
    chapter_section = re.split(r"(?m)^#{1,6} ", text.split(marker, 1)[1], maxsplit=1)[0]
    blocks = dict(re.findall(r"(?ms)^\x60{3}(\w+)\n(.*?)^\x60{3}$", chapter_section))
    assert "bash" in blocks and "powershell" in blocks
    for language, code in blocks.items():
        print(name, language, hashlib.sha256(code.encode("utf-8")).hexdigest())
    draft = {"name": name}
    for index, (language, shell) in enumerate((
        ("bash", [str(bash), "--noprofile", "--norc"]),
        ("powershell", [str(powershell), "-NoProfile", "-File"]),
    )):
        with TemporaryDirectory(prefix="handbook-shell-practice-") as directory:
            root = Path(directory)
            if "python" in blocks:
                name = "emit_bytes.py" if draft["name"] == "native-byte-redirection" else "show_mode.py"
                (root / name).write_text(blocks["python"], encoding="utf-8")
            sample = root / ("practice.sh" if index == 0 else "practice.ps1")
            sample.write_text(blocks[language], encoding="utf-8", newline="\n")
            result = subprocess.run([*shell, str(sample)], cwd=root, text=True,
                                    capture_output=True, timeout=20)
            assert result.returncode == 0, result.stderr
            print(draft["name"], language, result.stdout.strip())
            if draft["name"] == "native-byte-redirection":
                assert (root / "direct.bin").read_bytes() == bytes([0, 255, 10, 13])
                assert "fixture diagnostic" in (root / "diagnostic.txt").read_text(
                    encoding="utf-8", errors="replace"
                )
                if index == 1:
                    assert (root / "through-cmdlet.bin").read_bytes() != bytes([0, 255, 10, 13])
            else:
                assert result.stdout.splitlines() == expected[draft["name"]][index], result.stdout

print("Verified three exact Bash and PowerShell manuscript practices.")
