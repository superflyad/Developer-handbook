import re
import sqlite3
import subprocess
import sys
from pathlib import Path

cases = {
    "handbook/system-design/110-consistency-transactions-and-concurrent-change.md": "distinguish an old read snapshot",
    "handbook/observability/119-reproducing-failures-and-building-minimal-cases.md": "reproduce a lost update",
    "handbook/observability/123-cpu-profiling-and-concurrency-bottlenecks.md": "time the work before the worker starts",
    "handbook/observability/124-memory-allocation-and-resource-leak-diagnosis.md": "measure a handle or descriptor through cleanup",
    "handbook/observability/129-a-complete-cross-layer-engineering-investigation.md": "trace one rejected search",
}
print(f"Python {sys.version.split()[0]}, SQLite {sqlite3.sqlite_version}, {sys.platform}",flush=True)
fence=chr(96)*3
for path, marker in cases.items():
    text=Path(path).read_text(encoding="utf-8")
    section=text.split("### Practice: "+marker,1)[1]
    sample,=re.findall(fence+r"python\n(.*?)"+fence, section.split("\n## ",1)[0], re.S)
    print(f"Checking {path}",flush=True)
    subprocess.run([sys.executable,"-"],input=sample,text=True,check=True,timeout=20)
print("Five manuscript fixtures passed on hosted Linux",flush=True)
