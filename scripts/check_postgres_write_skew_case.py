import re
import subprocess
import time
from pathlib import Path
from queue import Empty, Queue
from threading import Thread

chapter = Path("handbook/system-design/110-consistency-transactions-and-concurrent-change.md").read_text(encoding="utf-8")
section = chapter.split("### Practice: compare write skew", 1)[1].split("\n## 11.", 1)[0]
start, _ = re.findall(r"```bash\n(.*?)```", section, re.S)
setup, begin, change_a, change_b, count = re.findall(r"```sql\n(.*?)```", section, re.S)
reset = re.search(r"Reset the fixture in A with `([^`]+)`", section)[1]
serial = re.search(r"schedule with `([^`]+)` in both terminals", section)[1]
assert all(text.rstrip().endswith(";") for text in (begin, change_a, change_b, count, reset, serial))


def run(args, timeout=20, check=True):
    return subprocess.run(args, text=True, capture_output=True, timeout=timeout, check=check)


class Session:
    def __init__(self, container):
        self.process = subprocess.Popen(
            ["docker", "exec", "-i", container, "stdbuf", "-oL", "-eL",
             "psql", "-X", "-qAt", "-U", "postgres", "-d", "postgres", "-P", "pager=off"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, bufsize=1,
        )
        self.lines = Queue()
        self.reader = Thread(target=self.receive, daemon=True)
        self.reader.start()

    def receive(self):
        with self.process.stdout as output:
            for line in output:
                self.lines.put(line.strip())
        self.lines.put(None)

    def send(self, sql):
        self.process.stdin.write(sql.strip() + "\n\\echo __handbook_done__ :SQLSTATE\n")
        self.process.stdin.flush()
        details = []
        deadline = time.monotonic() + 12
        while time.monotonic() < deadline:
            try:
                line = self.lines.get(timeout=max(0.1, deadline - time.monotonic()))
            except Empty:
                break
            if line is None:
                raise AssertionError(f"psql ended while running {sql!r}: {details}")
            if line.startswith("__handbook_done__ "):
                return line.split()[1], details
            details.append(line)
        raise AssertionError(f"psql timed out while running {sql!r}: {details}")

    def close(self):
        if self.process.poll() is None:
            self.process.stdin.close()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.terminate()
                self.process.wait(timeout=5)
        self.reader.join(timeout=5)


def success(connection, sql, expected=None):
    status, details = connection.send(sql)
    assert status == "00000", (sql, status, details)
    if expected is not None:
        assert details == [str(expected)], (sql, details)


container = run(["bash", "-e", "-c", start], timeout=150).stdout.strip()
assert re.fullmatch("[0-9a-f]{64}", container), container
connections = []
try:
    for attempt in range(45):
        if run(["docker", "exec", container, "pg_isready", "-q", "-h", "127.0.0.1"],
               check=False).returncode == 0:
            break
        time.sleep(1)
    else:
        raise AssertionError(run(["docker", "logs", container], check=False).stderr)
    print(run(["docker", "exec", container, "postgres", "--version"]).stdout.strip(), flush=True)
    a = Session(container)
    connections.append(a)
    b = Session(container)
    connections.append(b)
    for connection in connections:
        success(connection, "\\set VERBOSITY verbose\nSELECT 1;", 1)
    success(a, setup)
    success(a, begin, 2)
    success(b, begin, 2)
    success(a, change_a)
    success(b, change_b)
    success(a, "COMMIT;")
    success(b, "COMMIT;")
    success(a, count, 0)
    print("Repeatable Read: both updates committed, active reviewers=0", flush=True)

    success(a, reset)
    read_serial = serial + "\n" + count
    success(a, read_serial, 2)
    success(b, read_serial, 2)
    success(a, change_a)
    b_status, detail = b.send(change_b)
    assert b_status in {"00000", "40001"}, detail
    success(a, "COMMIT;")
    if b_status == "00000":
        b_status, detail = b.send("COMMIT;")
    else:
        success(b, "ROLLBACK;")
    assert b_status == "40001", (b_status, detail)
    success(a, count, 1)
    success(b, read_serial, 1)
    success(b, "COMMIT;")
    print("Serializable: SQLSTATE 40001, active reviewers=1, retry observed count=1", flush=True)
finally:
    try:
        for connection in connections:
            connection.close()
    finally:
        run(["docker", "stop", container], timeout=35)
    assert run(["docker", "container", "ls", "-aq", "--filter", f"id={container}"]).stdout.strip() == ""
    print("Disposable PostgreSQL container removed", flush=True)
