# Chapter 42: Process Creation, Execution, and Lifecycle

A program file is passive content. A process is a running execution context containing an address space, threads, credentials, open resources, environment, and lifecycle state. Starting a command constructs that context; ending it requires the operating system and its parent or manager to collect the result.

The central idea is:

> Process creation is context construction, and process exit is a protocol, not merely a program disappearing.

## 1. Program, process, and thread are different

A **program** is executable code and associated data stored somewhere. A **process** is an operating-system resource container and security context for an executing program. A **thread** is a schedulable execution path within a process. One program can have many process instances; one process can contain multiple threads.

A process commonly owns or references:

- a virtual address space;
- one or more threads;
- identity and authorization state;
- open file descriptors or handles;
- a current directory and root or namespace view;
- arguments and environment;
- signal, exception, and exit state;
- resource accounting and limits.

The exact structure is platform-specific, but the separation prevents a common mistake: an executable path alone does not describe how the running instance behaves.

## 2. Unix commonly separates creation from program replacement

The classic Unix model uses `fork` to create a child process derived from the caller, then an `exec` family operation to replace that process's program image. The process ID survives a successful `exec`, while memory mappings and many other details are replaced. Selected descriptors, credentials, environment, and signal properties follow documented inheritance rules.

Modern software may use `posix_spawn` or platform libraries rather than calling `fork` directly, especially in multithreaded or constrained environments. The conceptual sequence remains useful:

```text
parent context
→ child process created
→ child context adjusted
→ program image executed
→ parent and child run independently
```

An `exec` failure leaves the calling process running the old image and returns an error; success does not return to the old program.

## 3. Windows creates a process and initial thread together

Windows `CreateProcess` creates a process object and its primary thread, using an executable, command line, environment block, current directory, security attributes, and creation flags. It returns process and thread handles plus numeric identifiers. The handles remain valid until closed, even after execution terminates; the PID can later be reused after the process ends.

Windows does not generally expose the same fork-then-exec application model. Cross-platform libraries translate a higher-level “spawn process” request into different operating-system primitives. Avoid writing lifecycle logic that depends accidentally on Unix-only inheritance behavior.

## 4. Child context is supplied and inherited deliberately

A new process may receive:

- argument strings;
- environment variables;
- current working directory;
- standard input, output, and error endpoints;
- selected open descriptors or handles;
- user, group, token, or capability state;
- resource limits and containment policy.

Inheritance is both convenience and attack surface. An accidentally inherited privileged handle can grant authority the child should not have. A secret placed in an environment variable may be exposed through diagnostics, crash reports, child inheritance, or process inspection. Pass the minimum context required and mark unrelated descriptors or handles non-inheritable.

Arguments are structured differently from a shell command string. On POSIX, `execve` receives an argument vector. Windows applications receive a command-line string that the runtime may parse into arguments using its own rules. Invoking a shell adds another parsing layer and injection risk; call the executable directly when shell syntax is unnecessary.

## 5. The working directory is process state

Relative paths resolve from a process's current working directory, which can differ between an interactive shell, IDE, scheduled task, and service. A child normally inherits or is assigned a working directory at launch. That directory does not have to be the executable's directory.

Production programs should resolve required resources from explicit configuration or a documented application root rather than assuming `.` means the install location. Log the working directory when diagnosing path-dependent startup failures.

On Unix-like systems, a process's current directory can keep a mounted filesystem busy even if the path was renamed. This connects process context back to filesystem lifetime.

## 6. Exit status is a communication channel

A process terminates normally by returning or calling an exit operation, or abnormally because of a signal, exception, or forced termination. The parent or process manager can wait for completion and collect status.

POSIX wait APIs distinguish normal exit from termination by a signal. Shells and libraries present that information in their own forms. For example, Bash commonly reports signal termination as 128 plus the signal number, while Python's `subprocess` returns the negative signal number on POSIX. Zero conventionally means success, and programs define their own nonzero exit codes. On Windows, process APIs expose a 32-bit exit code, which launchers may display differently.

Do not log only “command failed.” Preserve the executable, argument boundaries with secrets redacted, working directory, start failure versus runtime failure, exit or termination cause, and relevant standard error.

## 7. Zombies, orphans, and retained process objects

On Unix-like systems, an exited child whose status still needs to be collected is a **zombie**. It occupies a process-table entry until a wait or another configured reaping policy removes it. Its former address space has been released. If the parent exits, another process adopts or manages the orphan according to platform rules. A persistent zombie leak points to a problem in child-reaping logic.

Windows process objects remain while references such as handles exist. Closing every process and thread handle is resource cleanup, even though the process already terminated. In both models, exit and final object reclamation are distinct events.

Long-lived background work should normally be supervised by the platform's service manager rather than orphaned from an interactive process. Chapter 46 develops that boundary.

## 8. Observe the context before intervening

Read-only process views include:

| Question | Linux/macOS examples | Windows PowerShell examples |
| --- | --- | --- |
| What is running? | `ps -ef` or `ps aux` | `Get-Process` |
| Who is its parent? | `ps -o pid,ppid,stat,command -p PID` | CIM `Win32_Process` parent ID |
| What opened it? | platform-specific descriptor tools | process-handle inspection tools |
| How did it end? | parent wait status or service logs | exit code from launcher or service logs |

Process lists are snapshots. PIDs can be reused, so combine PID with start time, executable identity, and service ownership before sending a signal or terminating anything.

## Common Misconceptions

- “A process is the executable file.” It is a live context executing a program image.
- “Child means exact copy forever.” Creation is followed by context changes and independent execution.
- “The executable directory is the working directory.” Launchers assign or inherit working directory separately.
- “After exit, all process resources are automatically gone.” Status records or handles can retain kernel objects.

## Core Computer Science Concept

Process creation is **controlled state inheritance**. The child begins with selected context from a parent or launcher, then diverges. Correct design treats every inherited resource as an explicit capability and every exit as a result that must be observed.

## Engineering Connections

- CI runners need explicit environment and working directories for reproducibility.
- Web servers must reap helper processes and bound their lifetime.
- Sandboxes reduce inherited namespace, handle, and credential authority.
- Service managers turn process exit into restart, logging, and dependency policy.

## From the Field

A tool works in a developer shell but fails as a scheduled task because it expects relative configuration and an interactive `PATH`. Adding random directories to the system path masks the model error. The fix launches the executable by an explicit path, assigns a working directory, supplies a minimal environment, and logs the child exit result.

## Engineering Review

### What problem does this solve?

It explains what the operating system constructs when starting a program and what remains to be collected when execution ends.

### Why was it designed this way?

Processes isolate resources and authority while inheritance makes controlled composition of programs efficient.

### When should I use it?

Use the model for subprocess APIs, services, build tools, scheduled work, test harnesses, and process-leak diagnosis.

### When should I avoid it?

Avoid assuming shell parsing, fork semantics, argument rules, or status encoding are identical across platforms.

### How does this make me a better engineer?

It makes launch context, authority, lifetime, and cleanup explicit parts of program design.

### How does this reduce waste?

It prevents environment-dependent failures, leaked resources, and retries that discard the real child-process evidence.

## Handbook Principle #42

> Launch a process with explicit context, observe its exact result, and close or reap every lifecycle resource you own.

## Practical Observation

Run this Python 3 exercise to compare an executable that starts and reports failure with an executable that cannot start. The wrapper supplies a working directory and the environment required by the practice child.

```python
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

worker = """
import os
from pathlib import Path
import sys

print("child PID:", os.getpid())
print("mode:", os.environ["HANDBOOK_MODE"])
print("relative file:", Path("settings.txt").read_text(encoding="utf-8"))
print("practice worker reported a failure", file=sys.stderr)
sys.exit(7)
"""

environment = {"HANDBOOK_MODE": "practice"}
if os.name == "nt":
    environment["SystemRoot"] = os.environ["SystemRoot"]
    environment["SystemDrive"] = os.environ["SystemDrive"]

with TemporaryDirectory() as folder:
    work = Path(folder)
    (work / "settings.txt").write_text("sample settings", encoding="utf-8")
    completed = subprocess.run(
        [sys.executable, "-I", "-c", worker],
        cwd=work,
        env=environment,
        capture_output=True,
        encoding="utf-8",
        timeout=10,
    )
    print(completed.stdout, end="")
    print("stderr:", completed.stderr.strip())
    print("child exit code:", completed.returncode)

    try:
        subprocess.run([str(work / "absent-program")], cwd=work, timeout=10)
    except FileNotFoundError:
        print("launch failed: executable absent")
```

The first launch reads the relative file from the supplied directory and reports the supplied mode. Its result contains both the diagnostic and exit code 7. The second launch raises an exception before an executable starts, so there is no child exit code to interpret. Use separate log fields for these outcomes when debugging a launcher.

## Looking Ahead

Once processes and threads are runnable, the scheduler decides when they receive CPU time. Chapter 43 separates CPU contention from waiting and explains safe priority reasoning.

### Practice: separate stored settings from a process's startup state

The configuration file now contains a retry limit of zero. A running worker still retries. Before deciding the change failed to reach the host, check when the process reads the setting. This Python 3.11+ fixture gives a child process an explicit startup and finish boundary.

```python
import subprocess
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

WORKER = """
import time
from pathlib import Path

limit = Path("retry-limit.txt").read_text(encoding="utf-8").strip()
Path("ready").touch()
end = time.monotonic() + 15
while not Path("finish").exists():
    if time.monotonic() >= end:
        raise TimeoutError("parent did not release fixture")
    time.sleep(0.02)
print(limit)
"""

with TemporaryDirectory() as directory:
    root = Path(directory)
    config = root / "retry-limit.txt"
    config.write_text("3", encoding="utf-8")
    command = [sys.executable, "-u", "-c", WORKER]
    child = subprocess.Popen(command, cwd=root, stdout=subprocess.PIPE, text=True)
    try:
        deadline = time.monotonic() + 5
        while not (root / "ready").exists():
            if child.poll() is not None or time.monotonic() >= deadline:
                raise RuntimeError("worker did not reach its startup check")
            time.sleep(0.02)
        config.write_text("0", encoding="utf-8")
        (root / "finish").touch()
        old, _ = child.communicate(timeout=5)
        assert child.returncode == 0 and old.strip() == "3"
    finally:
        if child.poll() is None:
            child.terminate()
            child.communicate(timeout=5)

    new = subprocess.check_output(command, cwd=root, text=True, timeout=5)
    assert new.strip() == "0"
    print("same file path: existing worker kept 3, new worker read 0")
```

The first process saved a snapshot of the file contents in its own memory. The second process read the file after the change. In a service review, name the documented reload or restart mechanism and verify the effective setting for the serving process after that action. Use [configuration provenance](../automation/72-configuration-secrets-logging-and-observability.md) to decide what version or source label can be reported safely.

## References

- [Linux `fork(2)`](https://man7.org/linux/man-pages/man2/fork.2.html)
- [Linux `execve(2)`](https://man7.org/linux/man-pages/man2/execve.2.html)
- [Linux `wait(2)`](https://man7.org/linux/man-pages/man2/wait.2.html)
- [GNU Bash: Exit Status](https://www.gnu.org/software/bash/manual/html_node/Exit-Status.html)
- [Microsoft: Process Handles and Identifiers](https://learn.microsoft.com/en-us/windows/win32/procthread/process-handles-and-identifiers)
- [Microsoft: Inheritance](https://learn.microsoft.com/en-us/windows/win32/procthread/inheritance)
- [Python: Subprocess management](https://docs.python.org/3/library/subprocess.html)
