# Chapter 23: Building an Efficient Command-Line Workflow

Part II has introduced commands as interfaces, path-aware filesystem work, discovery, search, text transformation, shell evaluation, process control, permissions, package management, and configuration. This chapter combines them into one operating discipline.

The central idea is:

> Efficient command-line work minimizes uncertainty: establish context, narrow scope, make intermediate results visible, separate observation from mutation, verify outcomes, and preserve valuable repetition.

## 1. Speed is not keystroke count

A short command can create hours of recovery. A longer sequence can finish sooner because it makes errors cheap to detect.

```text
fast typing + hidden assumptions = fragile speed
small verified steps            = engineering efficiency
```

The goal is a short feedback loop, not a clever final line.

## 2. Begin with an explicit outcome

Before choosing tools, state:

- the question or state change,
- the input boundary,
- the expected output representation,
- the required correctness level,
- acceptable side effects,
- and how completion will be verified.

“Find errors” is vague. “Count `ERROR` records per service in current non-archived pipe-delimited logs, then publish a validated report” is operationally useful.

## 3. Orient before exploring

Start with cheap context:

```bash
pwd
git rev-parse --show-toplevel 2>/dev/null
type -a rg 2>/dev/null
id
```

Not every command belongs in every workflow. Select the observations that prove relevant assumptions:

```text
Where am I?
Which project or machine is this?
Which identity and authority are active?
Which implementation will run?
What data boundary is in scope?
```

A prompt can remind you; only direct inspection supplies evidence.

## 4. Use completion to preserve exact names

Shell completion reduces retyping and helps preserve spaces, punctuation, and long pathnames. It also exposes current candidates without a separate listing.

Completion is an input aid, not a validation layer. Before a destructive action, still print or list the exact target.

Use quoting and an option terminator even when completion inserted the name:

```bash
ls -ld -- "draft reports"
```

## 5. Retrieve commands instead of reconstructing them

In Bash with Readline's default Emacs key bindings, `Ctrl-R` begins reverse incremental history search. Type a distinctive fragment, press `Ctrl-R` again for older matches, then review and edit the selected command before running it. See [Readline history commands](https://www.gnu.org/software/bash/manual/html_node/Commands-For-History.html).

Other useful interfaces include:

```bash
history
history | tail -n 20
fc -l -10
```

History reduces repetitive typing, but stale context is dangerous. A command that was safe in a disposable directory yesterday may be unsafe in today's directory.

Retrieve the method, then revalidate every environmental assumption.

## 6. Keep secrets out of reusable command history

History is persistent on many systems. Avoid placing tokens, passwords, private keys, or sensitive payloads directly in command arguments.

Prefer:

- a credential manager,
- a tool's secure prompt,
- a protected file descriptor or file where documented,
- short-lived identity mechanisms,
- or an environment-specific secret interface designed for the application.

If a secret reaches history or a process listing, deleting one local line does not prove containment. Rotate the credential and investigate other exposure paths.

## 7. Create a scratch boundary for experiments

A disposable workspace turns mistakes into cheap feedback:

```bash
scratch=$(mktemp -d) || exit 1
printf 'scratch=%q\n' "$scratch"
cd -- "$scratch" || exit 1
```

Copy representative, non-sensitive fixtures into the new directory. Record enough context to reproduce the observation. `mktemp -d` creates the directory and prints its path. Stop if creating or entering the directory fails. See [GNU Coreutils mktemp](https://www.gnu.org/software/coreutils/manual/html_node/mktemp-invocation.html).

Temporary does not mean automatically deleted, private, or backed up. Inspect permissions and define cleanup when the data matters.

## 8. Reduce the input set early

Efficient workflows avoid reading irrelevant data:

```text
choose root
→ exclude irrelevant subtrees
→ filter object type and name
→ read content
→ select records
→ transform
```

This improves performance and reasoning. A perfect regex over the wrong directory is still the wrong search.

Begin by printing candidates:

```bash
find logs -path 'logs/archive' -prune -o \
  -type f -name '*.log' -print
```

## 9. Develop one stage at a time

Suppose logs use the documented record shape:

```text
timestamp|service|level|latency_ms
```

First inspect a sample of raw records.

```bash
find logs -path 'logs/archive' -prune -o \
  -type f -name '*.log' -exec cat -- {} + | head
```

This sample can close the pipe before the producer finishes. Use a separate full traversal when you need to validate completion.

Then select error records:

```bash
find logs -path 'logs/archive' -prune -o \
  -type f -name '*.log' -exec cat -- {} + |
  awk -F'|' '$3 == "ERROR"'
```

Then project service names:

```bash
find logs -path 'logs/archive' -prune -o \
  -type f -name '*.log' -exec cat -- {} + |
  awk -F'|' '$3 == "ERROR" { print $2 }'
```

Only after each representation is correct should grouping be added.

## 10. Preserve intermediate evidence while debugging

Materialize stages when a pipeline is uncertain:

```bash
find logs -path 'logs/archive' -prune -o \
  -type f -name '*.log' -exec cat -- {} + > raw-records.txt

awk -F'|' '$3 == "ERROR" { print $2 }' raw-records.txt \
  > error-services.txt

sort error-services.txt | uniq -c > unsorted-counts.txt
sort -nr unsorted-counts.txt > report.tmp
```

This costs storage but makes failures and assumptions observable. Once the workflow is understood, streaming stages may be restored where their status and representation remain safe.

Delete diagnostic artifacts only after they are no longer needed and their exact boundary is known.

## 11. Separate read-only work from mutation

Use two phases:

```text
observation phase
  inspect → select → transform → validate candidate

mutation phase
  publish or apply → verify external state
```

For a report, write to a candidate path first:

```bash
sort -nr unsorted-counts.txt > report.tmp
```

Validate before replacement:

```bash
test -s report.tmp || {
  printf '%s\n' 'candidate report is empty' >&2
  exit 1
}
```

An empty report may be valid in another contract. Validation must reflect the real requirement, not a generic rule.

## 12. Publish with an appropriate state transition

After validation:

```bash
mv -- report.tmp report.txt
```

A same-filesystem rename can publish a validated file at one pathname. Save the previous version separately when you need a recovery point. [Chapter 14](14-safe-file-and-directory-operations.md) distinguishes rename visibility from broader storage guarantees.

If readers require stronger guarantees, define ownership, permissions, durability, concurrency, versioning, and rollback explicitly.

## 13. Verify semantics, not only existence

`test -f report.txt` proves only that a regular file exists. A useful verification may also check:

- required services are present,
- counts are numeric and nonnegative,
- totals reconcile with selected input,
- no malformed records were silently discarded,
- excluded directories contributed nothing,
- permissions match the intended audience,
- and the producing pipeline completed successfully.

Validation is an independent consumer of the result. Avoid merely repeating the same transformation and calling agreement proof.

## 14. Preserve pipeline failure information

In interactive Bash, a subshell can constrain `pipefail` to one workflow:

```bash
(
  set -o pipefail
  find logs -path 'logs/archive' -prune -o \
    -type f -name '*.log' -exec cat -- {} + |
    awk -F'|' '$3 == "ERROR" { print $2 }' |
    sort |
    uniq -c |
    sort -nr > report.tmp
)
```

Check the status before publication. With `pipefail`, Bash returns the status of the rightmost failing stage, or zero if all stages succeeded. Check the candidate's content separately. See [Bash pipelines](https://www.gnu.org/software/bash/manual/html_node/Pipelines.html).

Status, structure, and domain invariants are complementary checks.

## 15. Make dangerous scope visible twice

For any filesystem mutation:

1. print the exact candidates through the same selection logic,
2. inspect their resolved boundary and count,
3. then perform a separately reviewed action.

Do not mechanically transform a printed `find` into deletion and assume the only change is the final verb. Actions can influence expression truth, traversal, race windows, and failure handling.

Prefer recoverable moves or versioned changes when possible.

## 16. Capture reusable knowledge at the right level

Repetition can be preserved progressively:

```text
history entry
→ documented command with assumptions
→ shell function for small interactive behavior
→ versioned script with interface and tests
→ scheduled or supervised automation
→ maintained service or system
```

Promote when the workflow:

- is repeated,
- affects important state,
- has several inputs or branches,
- needs review or sharing,
- requires reliable error handling,
- or must run without the original author.

Part VI teaches the implementation of that automation. The skill here is recognizing the boundary.

## 17. Document assumptions alongside commands

A reusable command note should record:

- expected shell and platform,
- required working directory,
- input format and ownership,
- tool dependencies and versions where relevant,
- side effects,
- expected statuses,
- validation steps,
- rollback or recovery,
- and an example using disposable data.

The command is often the shortest part of the runbook. The surrounding contract makes it reusable.

## 18. Optimize after correctness is observable

Once a workflow is correct:

- eliminate redundant reads,
- filter earlier,
- stream data that does not need global state,
- avoid spawning one process per record,
- use native bulk interfaces such as `find -exec ... {} +`,
- and measure on representative inputs.

Do not compress the workflow until no one can audit it. Readability is an operational performance feature because engineers are part of the system.

## 19. The capstone fixture

Start a Bash session on Linux or macOS. Create a disposable directory and add controlled logs.

```bash
workspace=$(mktemp -d) || exit 1
printf 'practice=%s\n' "$workspace"
cd -- "$workspace" || exit 1
mkdir -p logs/archive

cat > logs/api.log <<'EOF'
2026-09-14T10:00:00Z|api|INFO|34
2026-09-14T10:01:00Z|api|ERROR|1200
2026-09-14T10:02:00Z|api|ERROR|950
EOF

cat > logs/worker.log <<'EOF'
2026-09-14T10:00:30Z|worker|WARN|410
2026-09-14T10:01:30Z|worker|ERROR|800
EOF

cat > logs/archive/old.log <<'EOF'
2025-01-01T00:00:00Z|legacy|ERROR|9999
EOF
```

Exclude `logs/archive`. Each active record must have four pipe-delimited fields. The timestamp must be present, service identifiers use ASCII letters, digits, underscores, or hyphens, severity is `INFO`, `WARN`, or `ERROR`, and latency is a nonnegative integer. The report counts error records per service. The fixture supplies independent expected output for the publication check.

## 20. The capstone workflow

First check that the active logs are in scope.

```bash
find logs -path 'logs/archive' -prune -o \
  -type f -name '*.log' -print
```

You should see `logs/api.log` and `logs/worker.log` in either order. Write down the expected counts from the fixture before running the report.

```bash
printf '%s\n' '2 api' '1 worker' > expected-report.txt

build_report() (
  set -o pipefail
  export LC_ALL=C
  find logs -path 'logs/archive' -prune -o \
    -type f -name '*.log' -exec awk -F'|' '
      NF != 4 || $1 == "" || $2 !~ /^[a-zA-Z0-9_-]+$/ ||
          $3 !~ /^(INFO|WARN|ERROR)$/ || $4 !~ /^[0-9]+$/ {
        printf "%s:%d: malformed log record\n", FILENAME, FNR > "/dev/stderr"
        invalid = 1
        next
      }
      $3 == "ERROR" { print $2 }
      END { if (invalid) exit 2 }
    ' {} + |
    awk '{ count[$0]++ } END { for (service in count) print count[service], service }' |
    sort -k1,1nr -k2,2
)

publish_fixture_report() (
  candidate=$(mktemp .report.XXXXXX) || exit 1
  trap 'rm -f -- "$candidate"' EXIT

  build_report > "$candidate" || exit
  cmp -- expected-report.txt "$candidate" || exit
  mv -- "$candidate" report.txt || exit
  cmp -- expected-report.txt report.txt
)

publish_fixture_report && cat -- report.txt
```

Each `awk` batch parses files as separate inputs, so a record at the end of one file stays separate from the first record of the next. The second `awk` aggregates service names across all batches. The last stage sorts by descending count and then by service name. See [POSIX find](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/find.html) and [POSIX awk](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/awk.html).

The publisher moves the candidate into place only after both the pipeline and the expected-output comparison succeed. Its temporary file is in the destination directory, and its exit handler removes an unpublished candidate. For an operational report, replace the fixture comparison with independent checks that reflect the actual report contract. A valid report with no errors may legitimately be empty.

## 21. Common misconceptions

### “Efficiency means putting everything in one pipeline”

Intermediate files can be the fastest route to understanding and correctness.

### “History makes a command reproducible”

History preserves text, not working directory, inputs, environment, permissions, or tool versions.

### “Completion proves the target is safe”

It supplies candidates from current state; it does not validate intent.

### “`pipefail` makes a pipeline correct”

It exposes more nonzero statuses. Semantic errors can still return success.

### “If a command deserves reuse, it must remain a shell one-liner”

Important repetition deserves the interface, tests, and language appropriate to its guarantees.

## 22. Platform comparison

| Workflow need | Unix shell | PowerShell | Larger automation |
| --- | --- | --- | --- |
| Retrieve interaction | Readline history/search | PSReadLine history/search | versioned runbook or source |
| Preserve values | quoted arguments and arrays | objects and arrays | typed data structures |
| Compose stages | byte/text pipelines | object pipelines | APIs, queues, workflow engines |
| Publish state | filesystem commands | provider and .NET operations | transactional or deployment systems |
| Schedule and supervise | external manager | scheduled jobs/services | CI/CD or orchestration |

The method has six steps: orient, constrain, observe, validate, mutate, and verify. It transfers even when syntax and data types change.

## Core Computer Science Concept

An efficient workflow is a **feedback-controlled system**:

```text
observe state → choose bounded action → measure result → correct course
```

Short feedback loops reduce the cost of incorrect assumptions. Automation becomes safe only when its observations, actions, and failure responses are explicit.

## Engineering Connections

- Database migrations separate planning, application, and verification.
- CI pipelines preserve artifacts and statuses between stages.
- Deployment systems use staged rollout and health checks.
- Incident response relies on read-only evidence before remediation.
- Observability closes the loop between system action and measured outcome.

## From the Field

An engineer turns an exploratory cleanup pipeline directly into a nightly scheduled job. Months later, an input format changes and every stage still returns zero while the job deletes the wrong derived files.

The missing promotion work was not more shell syntax. It was a declared input contract, malformed-record policy, tests, dry-run boundary, controlled mutation, and monitoring.

## Engineering Review

### What problem does this solve?

It integrates command-line mechanisms into a repeatable method for investigation, transformation, and controlled change.

### Why was it designed this way?

Small tools are flexible, but the operator must supply boundaries, contracts, validation, and lifecycle ownership.

### When should I use it?

Use it for interactive engineering work, incident exploration, data inspection, repository maintenance, and prototyping repeatable operations.

### When should I avoid it?

Avoid keeping a consequential, branching, shared, or unattended workflow as informal terminal history. Promote it into maintained automation.

### How does this make me a better engineer?

It teaches feedback loops, explicit assumptions, staged state changes, semantic validation, and appropriate abstraction escalation.

### How does this reduce waste?

Visible intermediate state and reusable contracts prevent repeated investigation, fragile heroics, accidental damage, and premature automation.

## Handbook Principle #23

> Move quickly by reducing uncertainty: orient, constrain, observe, validate, change, verify, and promote repetition only with the guarantees it deserves.

## Part II Review

Part II turned the foundations into practice:

```text
read command interfaces instead of memorizing strings
resolve paths from verified context
change filesystem state with recovery and postconditions
discover objects with bounded predicates
search text with explicit pattern and status semantics
transform only representations whose contracts are understood
preserve code, data, arguments, and streams as separate boundaries
control process groups gracefully and retain completion responsibility
diagnose authorization before broadening privilege
manage software as a trusted lifecycle
keep shell configuration traceable and recoverable
integrate every mechanism through short feedback loops
```

## Practical Observation

After the capstone succeeds, save its report and try a malformed record.

```bash
cp -- report.txt last-good-report.txt
cp -- logs/api.log valid-api.log
printf '%s\n' 'bad|api|ERROR' >> logs/api.log

if publish_fixture_report; then
  printf '%s\n' 'unexpected publication of malformed input' >&2
else
  printf '%s\n' 'candidate rejected'
fi

cmp -- last-good-report.txt report.txt
mv -- valid-api.log logs/api.log
```

The parser should name `logs/api.log` and the malformed line. The report should remain byte-for-byte equal to the saved copy. Restore the fixture between experiments. Try a missing `logs` directory next, then change one well-formed record so the resulting count disagrees with the expected report. Identify whether each case fails during traversal, parsing, or semantic validation.

### Practice: reproduce a change in launch directory

A terminal and a runner can launch the same program with the same arguments and start it in different directories. Use Python 3.11 or later to isolate that difference. The two temporary directories each contain a valid file with the same name, so either launch can succeed while reading different data. Predict which profile the program will print before running it.

```python
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

PROBE = """
import sys
from pathlib import Path

path = Path(sys.argv[1]).resolve()
print(Path.cwd().name, path.parent.name, path.read_text(encoding="utf-8").strip())
"""


def launch(directory, config):
    result = subprocess.run(
        [sys.executable, "-c", PROBE, str(config)],
        cwd=directory, capture_output=True, text=True, check=True, timeout=5,
    )
    return result.stdout.strip()


with TemporaryDirectory() as work:
    project = Path(work) / "project"
    runner = Path(work) / "runner"
    for directory, value in ((project, "intended"), (runner, "alternate")):
        directory.mkdir()
        (directory / "profile.txt").write_text(value, encoding="utf-8")

    observations = (
        launch(project, "profile.txt"),
        launch(runner, "profile.txt"),
        launch(runner, project / "profile.txt"),
    )
    for observation in observations:
        print(observation)
    assert observations == (
        "project project intended",
        "runner runner alternate",
        "runner project intended",
    )
```

[Python's subprocess documentation](https://docs.python.org/3.14/library/subprocess.html#subprocess.Popen) specifies the child working directory through `cwd`. The first two lines identify the difference at the file input even though both runs succeed. The third holds the runner's directory fixed and changes how the input is specified. Apply [configuration provenance](../automation/72-configuration-secrets-logging-and-observability.md) to record the resolved non-secret path and its source. In a real handoff, record the launcher, starting directory, selected configuration source, and the smallest change that restores the expected result.

## References

- [Readline history commands](https://www.gnu.org/software/bash/manual/html_node/Commands-For-History.html)
- [Bash pipelines](https://www.gnu.org/software/bash/manual/html_node/Pipelines.html)
- [GNU Coreutils mktemp](https://www.gnu.org/software/coreutils/manual/html_node/mktemp-invocation.html)
- [POSIX find](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/find.html)
- [POSIX awk](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/awk.html)

### Practice: check the same report from two shell entry points

A report command reads a literal filename and writes JSON to stdout. The workflow needs to work in Bash and PowerShell with the same recorded result. Use Python 3 and an empty, disposable directory. Create `retry[0].txt` with the value `0` and `retry0.txt` with the value `3`. Save this program as `emit_report.py`.

```python
import json
import sys
from pathlib import Path

source = Path(sys.argv[1])
limit = int(source.read_text(encoding="utf-8").strip())
report = {"name": source.name, "limit": limit}
sys.stdout.buffer.write((json.dumps(report, separators=(",", ":")) + "\n").encode("utf-8"))
```

In Bash, capture the native output from the literal operand, then validate the captured bytes.

```bash
python emit_report.py 'retry[0].txt' > candidate.json &&
  python -c 'from pathlib import Path; assert Path("candidate.json").read_bytes() == b"{\"name\":\"retry[0].txt\",\"limit\":0}\n"; print("report verified")'
```

In PowerShell 7.4 or later, capture direct native stdout and preserve the exit code before validating the output.

```powershell
python emit_report.py 'retry[0].txt' > candidate.json
$status = $LASTEXITCODE
if ($status -ne 0) { throw "report exited with $status" }
python -c 'from pathlib import Path; import json; expected = json.dumps(dict(name="retry[0].txt", limit=0), separators=(",", ":")).encode() + bytes([10]); assert Path("candidate.json").read_bytes() == expected; print("report verified")'
if ($LASTEXITCODE -ne 0) { throw 'report validation failed' }
```

Each entry point must report the literal filename and the zero limit. Inspect `candidate.json` when changing a shell, launcher, or output path. A process can exit successfully with a report from the wrong file. Use the [literal-path exercise](14-safe-file-and-directory-operations.md#practice-observe-how-a-bracketed-filename-is-selected) and the [native-byte exercise](../foundations/08-standard-input-standard-output-and-standard-error.md#practice-preserve-native-output-bytes-through-redirection) to isolate which boundary changed.

## Looking Ahead

Part III turns to Git. The same habits now apply to version control: identify state, understand the object model, separate observation from mutation, preserve recovery paths, and verify the repository after every history-changing operation.
