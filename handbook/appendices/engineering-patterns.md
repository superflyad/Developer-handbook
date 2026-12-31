# Engineering Patterns

Technologies change faster than the reasoning structures beneath them. A shell pipeline, Git workflow, network protocol, container platform, cloud architecture, distributed system, and incident response can look unrelated while depending on the same ideas: boundaries, identity, explicit state, bounded failure, and stable contracts.

This appendix names eleven patterns that recur throughout the handbook. They are not laws or architecture brands. Each is a reusable question set for understanding an unfamiliar system, reviewing a design, diagnosing a failure, or deciding what to automate.

Use the entries in either direction:

- when a chapter introduces a tool, ask which pattern explains its useful shape;
- when a new technology appears, use the patterns to locate its identities, interfaces, state, ownership, and failure boundaries;
- when a design feels complicated, identify which pattern is missing or being over-applied;
- when an incident recurs, ask whether the local fix left a cross-cutting pattern unresolved.

Patterns interact. Least privilege depends on identity before authority. Composition depends on stable interfaces. Automation depends on explicit state and ownership. Failure containment depends on separation of concerns and bounded interfaces. Convention reduces configuration only when the default remains visible and changeable.

## Pattern map

| Pattern | Primary question | Typical failure when absent |
| --- | --- | --- |
| [Layered Systems](#layered-systems) | Which boundary owns this behavior? | symptoms are blamed on the wrong layer |
| [Separation of Concerns](#separation-of-concerns) | Which concerns must change independently? | one change silently alters unrelated policy or lifecycle |
| [Composition over Complexity](#composition-over-complexity) | Can bounded parts express the larger behavior? | one opaque component owns too many reasons to change |
| [Stable Interfaces](#stable-interfaces) | What contract protects consumers from internal change? | implementation change becomes ecosystem breakage |
| [Least Privilege](#least-privilege) | What is the minimum authority for this operation? | compromise or error has an unnecessary blast radius |
| [Identity Before Authority](#identity-before-authority) | Which principal, artifact, object, or state is this exactly? | permission is reasoned about for the wrong identity |
| [Small Tools, Loosely Coupled](#small-tools-loosely-coupled) | Can focused capabilities connect through explicit data? | reuse requires adopting an entire coupled system |
| [Automate Repetitive Work](#automate-repetitive-work) | Is the manual contract understood and stable enough? | automation reproduces confusion faster and at scale |
| [Explicit State and Ownership](#explicit-state-and-ownership) | What is true now, what should be true, and who reconciles it? | drift, duplicate work, and abandoned cleanup |
| [Failure Containment](#failure-containment) | Where are time, work, resources, and blast radius bounded? | one fault amplifies across the system |
| [Convention over Unnecessary Configuration](#convention-over-unnecessary-configuration) | Is a documented default sufficient for the common case? | every user must rediscover and maintain the same choice |

## Layered Systems

### Intent

Organize a system as abstraction boundaries in which each layer offers a contract upward and relies on a contract below. Diagnose behavior at the narrowest layer that can own it without losing the end-to-end journey.

### Forces

Engineers need to reason about complex systems without loading every implementation detail at once. Layers make local reasoning possible, but real requests cross them and failures can surface far from their source. Encapsulation competes with the need for cross-layer evidence.

### Apply the pattern

1. Draw the journey from user intent to the final state or effect.
2. Name each boundary, its inputs, outputs, owner, and guarantees.
3. Distinguish a layer's service from its implementation.
4. Locate the first layer where observed behavior diverges from the contract.
5. Test that boundary while checking assumptions immediately above and below it.
6. Preserve a correlation identity across layers when one operation spans them.

A web timeout may involve DNS, TCP, TLS, a load balancer, application admission, a connection pool, a query, storage, and response delivery. “The network is slow” skips the layered model. A trace and latency budget identify which boundary accumulated time.

### Warning signs

- a symptom is assigned to a layer before the request path is drawn;
- the same responsibility exists at several layers with unclear precedence;
- an abstraction hides the evidence needed to verify its contract;
- local success is treated as end-to-end success;
- responders collect every layer's metrics without a discriminating hypothesis.

Layering becomes harmful when it creates pass-through tiers, hides necessary control, or forces a change through every layer. Remove boundaries that own no distinct contract.

### Handbook examples

- [Programs, Processes, and the Kernel](../foundations/04-programs-processes-and-the-kernel.md) separates program, process, and kernel responsibility.
- [A Packet's Journey Through the Network Stack](../networking/50-a-packets-journey-through-the-network-stack.md) follows data across protocol layers.
- [Why Containers Work](../containers/78-why-containers-work-isolation-not-tiny-virtual-machines.md) distinguishes process isolation from virtual machines.
- [A Complete Cross-Layer Engineering Investigation](../observability/129-a-complete-cross-layer-engineering-investigation.md) reconnects the layers through one user-visible failure.

### Related patterns

[Separation of Concerns](#separation-of-concerns), [Stable Interfaces](#stable-interfaces), and [Failure Containment](#failure-containment).

### Practice: find the incomplete step after acceptance

A customer receives HTTP 202 for a report request, then says the report never appeared. The receipt includes job ID `r17`. [HTTP 202 describes accepted processing that has yet to finish](https://www.rfc-editor.org/rfc/rfc9110.html#name-202-accepted). Start with the receipt and ask which subsequent transition you can prove for that exact job.

| Evidence for `r17` | Next check |
| --- | --- |
| Receipt exists, job lookup is missing | Check where the acceptance path should have persisted the job and which store the lookup uses |
| Job is running, no worker completion is recorded | Check the worker's active attempt and deadline |
| Worker completed, publication pointer still names the earlier report | Inspect the promotion attempt, its validation result, and its owner |
| Pointer names the new report, reader still sees the earlier one | Compare the customer's resolved route and observed report identity with the publisher's evidence |

Write a handoff with the job identifier, the last verified transition, and the next test. If the worker shows completion and the pointer still names the earlier report, give the publication owner both observations. Then use [work queue state](../automation/76-scheduling-concurrency-and-work-queues.md) and the [cross-layer investigation](../observability/129-a-complete-cross-layer-engineering-investigation.md) to check what each component can establish.

## Separation of Concerns

### Intent

Keep responsibilities that change for different reasons independently understandable and testable. Separate policy from mechanism, identity from authority, data from presentation, build from runtime, declaration from execution, and mitigation from durable repair.

### Forces

Combining concerns can make the first implementation shorter. Over time, different owners, risk levels, lifecycles, and rates of change turn that convenience into coupling. Excessive separation creates coordination overhead and pass-through abstractions.

### Apply the pattern

For each concern, ask:

- What decision or mechanism does it own?
- What information does it require?
- Who may change it and how often?
- What security and failure boundary applies?
- Can it be tested without unrelated behavior?
- What explicit contract connects it to the rest?

Separate when the answers materially differ. Keep together when the behavior is one cohesive invariant and splitting it would create a distributed transaction or duplicated state.

An authorization policy can be evaluated separately from HTTP routing, but enforcement must remain close to the protected operation. A pipeline can build an artifact separately from deployment, while immutable identity connects the two.

### Warning signs

- changing presentation changes durable data or authority;
- a retry policy is buried inside business logic and cannot be bounded centrally;
- build-time secrets leak into runtime artifacts;
- incident analysis cannot distinguish mitigation from repair;
- a microservice boundary separates code but not data ownership or failure.

### Handbook examples

- [Identity, Authentication, Authorization, and Permissions](../foundations/07-identity-authentication-authorization-and-permissions.md) separates related security decisions.
- [Configuration, Secrets, Logging, and Observability](../automation/72-configuration-secrets-logging-and-observability.md) separates operational concerns from program logic.
- [Interfaces, Contracts, and Evolution](../system-design/107-interfaces-contracts-and-evolution.md) makes connection contracts explicit.
- [Incident Response and Operational Coordination](../observability/127-incident-response-and-operational-coordination.md) separates command, operations, communication, and learning.

### Related patterns

[Layered Systems](#layered-systems), [Identity Before Authority](#identity-before-authority), and [Explicit State and Ownership](#explicit-state-and-ownership).

### Practice: change the delivery mode without changing policy

A reporting tool gains a dry-run mode. Its acceptance rule still rejects oversized batches. Check the decision and the publication call independently. Run the fixture in Python 3.11 or later.

```python
from unittest.mock import Mock


def decide(record_count):
    return "accepted" if 1 <= record_count <= 100 else "rejected"


def process(report_id, record_count, *, apply, publish):
    decision = decide(record_count)
    if apply and decision == "accepted":
        publish(report_id)
    return decision


for record_count, expected in ((20, "accepted"), (101, "rejected")):
    writer = Mock()
    preview = process("r17", record_count, apply=False, publish=writer)
    writer.assert_not_called()

    result = process("r17", record_count, apply=True, publish=writer)
    assert result == preview == expected
    if expected == "accepted":
        writer.assert_called_once_with("r17")
    else:
        writer.assert_not_called()

    print(record_count, result, "writer calls", writer.call_count)
```

[Python's mock assertions](https://docs.python.org/3.14/library/unittest.mock.html#unittest.mock.Mock.assert_not_called) let the test observe the attempted effect without calling a real publisher. The review has separate questions about the decision and the effect. Carry the decision fixtures forward when the product rule changes. Carry the call assertions forward when the delivery mechanism changes. Use the [automation testing chapter](../automation/73-testing-linting-and-type-checking-automation.md) to add a separate integration check for the actual publisher.

## Composition over Complexity

### Intent

Build larger behavior by combining bounded components with inspectable contracts instead of enlarging one component until its behavior becomes implicit and inseparable.

### Forces

Composition enables reuse, replacement, testing, and parallel understanding. Every seam also adds a contract, failure mode, and coordination cost. The goal is not the maximum number of pieces; it is the smallest set of cohesive parts that makes the system's behavior legible.

### Apply the pattern

- Give each component one coherent responsibility.
- Connect components through typed or well-defined inputs, outputs, and errors.
- Make ordering, buffering, cancellation, and partial failure explicit.
- Keep intermediate state observable when it affects correctness.
- Test components locally and the composed journey end to end.
- Prefer deterministic composition before adding orchestration or distributed coordination.

Unix pipelines compose processes through byte streams. Automation composes functions and commands through structured data. A distributed workflow composes services through APIs and messages, but it must also define retries, idempotency, ordering, and ownership.

### Warning signs

- a “reusable” component requires global mutable state;
- the caller must know internal steps to use the abstraction safely;
- dozens of tiny remote services turn one local call into a fragile network graph;
- errors are flattened until the failing component cannot be identified;
- replacing one part requires changing every consumer.

Composition is not automatically simpler. A monolith with clear modules may be more composable than a fleet of tightly coupled services.

### Handbook examples

- [Pipes: Composing Small Tools](../foundations/09-pipes-composing-small-tools.md) introduces data-flow composition.
- [Shell Control Flow, Functions, and Error Handling](../automation/66-shell-control-flow-functions-and-error-handling.md) adds explicit program structure.
- [Multi-Container Applications with Compose](../containers/85-multi-container-applications-with-compose.md) composes runtime services while exposing dependencies.
- [Messaging, Events, and Asynchronous Workflows](../system-design/112-messaging-events-and-asynchronous-workflows.md) covers composition across time and failure.

### Related patterns

[Small Tools, Loosely Coupled](#small-tools-loosely-coupled), [Stable Interfaces](#stable-interfaces), and [Failure Containment](#failure-containment).

### Practice: locate the retry boundary

A workflow sends a report and then records its delivery. The report service accepted the first send, but the audit writer failed. Compare retrying the whole workflow with retrying the failing step. The fixture represents acceptance as an append to a list and retries once.

```python
def rehearse(retry_whole_workflow):
    deliveries = []
    audit = []
    attempts = 0

    def record(report):
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise OSError("audit store unavailable")
        audit.append(report)

    def send_and_record(report):
        deliveries.append(report)
        record(report)

    try:
        send_and_record("r17")
    except OSError:
        if retry_whole_workflow:
            send_and_record("r17")
        else:
            record("r17")

    return len(deliveries), audit


whole = rehearse(True)
step = rehearse(False)
assert whole == (2, ["r17"])
assert step == (1, ["r17"])
print("whole workflow", whole)
print("failed step", step)
```

A successful final audit row leaves the duplicate send invisible unless the test observes deliveries. The narrow retry relies on knowing the first send was accepted. When the response is ambiguous or the process can restart between steps, apply [state and retries](../automation/74-idempotency-state-retries-and-recovery.md) to choose a durable checkpoint, provider lookup, or stable idempotency key before repeating the effect.

## Stable Interfaces

### Intent

Protect consumers from unnecessary internal change through a deliberate contract, while providing an explicit path for compatible evolution, deprecation, and removal.

### Forces

Consumers need predictability; providers need freedom to improve internals. Frozen interfaces accumulate obsolete decisions, while casual changes externalize migration cost and break trust. Stability concerns semantics, not merely syntax.

### Apply the pattern

Define:

- operation names and resource identity;
- input and output schemas, defaults, and validation;
- error, timeout, retry, cancellation, and idempotency behavior;
- ordering, consistency, and durability guarantees;
- authentication and authorization context;
- compatibility policy and supported versions;
- observability and retirement signals;
- migration, deprecation, and removal sequence.

Prefer additive evolution when semantics remain compatible. Test consumers against the contract, not undocumented implementation detail. Version only when two meanings cannot safely share one contract; a version number does not excuse an undefined migration.

### Warning signs

- optional fields change from absent to a surprising default;
- error or retry semantics change without a schema change;
- consumers scrape human output or depend on ordering the provider never promised;
- “internal” identifiers escape and become permanent external keys;
- old behavior can never be removed because usage is unobservable.

### Handbook examples

- [Standard Input, Standard Output, and Standard Error](../foundations/08-standard-input-standard-output-and-standard-error.md) presents durable process interfaces.
- [HTTP Semantics and API Behavior](../networking/59-http-semantics-and-api-behavior.md) distinguishes protocol meaning from endpoint implementation.
- [Structured Inputs, Outputs, and Data Formats](../automation/67-structured-inputs-outputs-and-data-formats.md) makes machine contracts explicit.
- [Interfaces, Contracts, and Evolution](../system-design/107-interfaces-contracts-and-evolution.md) develops the system-design form of the pattern.

### Related patterns

[Composition over Complexity](#composition-over-complexity), [Convention over Unnecessary Configuration](#convention-over-unnecessary-configuration), and [Explicit State and Ownership](#explicit-state-and-ownership).

### Practice: check compatibility from the reader's side

A report producer proposes adding an optional field to a CSV export. Before approving it, check existing consumers against the proposed output. One consumer unpacks two fields in order. The other requests two named columns. Run Python 3.11 or later to compare both contracts.

```python
import csv
import io

current = "task_id,status\nr17,ready\n"
expanded = "task_id,status,owner\nr17,ready,team-a\n"
renamed = "run_id,status,owner\nr17,ready,team-a\n"


def positional(report):
    rows = csv.reader(io.StringIO(report))
    next(rows)
    task_id, status = next(rows)
    return task_id, status


def by_name(report):
    row = next(csv.DictReader(io.StringIO(report)))
    return row["task_id"], row["status"]


for name, report in (("current", current), ("expanded", expanded), ("renamed", renamed)):
    for reader in (positional, by_name):
        try:
            print(name, reader.__name__, reader(report))
        except (ValueError, KeyError) as error:
            print(name, reader.__name__, type(error).__name__)
```

Both consumers read the current report. Adding a column breaks the positional consumer, and the named consumer still returns `("r17", "ready")`. Renaming `task_id` breaks the named consumer too. [Python's CSV documentation](https://docs.python.org/3.14/library/csv.html#csv.DictReader) describes how `DictReader` uses the initial row for field names when none are supplied.

Use [Interfaces, Contracts, and Evolution](../system-design/107-interfaces-contracts-and-evolution.md) to state the compatibility promise. If the positional reader is supported, keep the old output available or coordinate its upgrade before releasing the added field. Keep both fixtures in the producer's checks and record which consumers each fixture represents.

## Least Privilege

### Intent

Grant only the operations, resources, scope, conditions, and duration required for the current responsibility, then remove the grant when that responsibility ends.

### Forces

Broad permanent authority is convenient during setup and expensive during compromise, error, or automation failure. Fine-grained authority reduces blast radius but increases policy design, testing, and operational recovery work.

### Apply the pattern

1. Identify the principal and the exact operation.
2. Name resources with the narrowest stable scope.
3. Add necessary conditions such as tenant, environment, network, or artifact identity.
4. Prefer short-lived, delegated credentials over copied long-lived secrets.
5. separate human, workload, deployment, and break-glass roles.
6. make denial the default and test both permitted and prohibited paths.
7. log decisions safely and review unused authority.
8. revoke temporary grants and rotate exposed credentials.

Design recovery before tightening access. A policy that prevents authorized rollback or evidence collection will be bypassed during an incident.

### Warning signs

- one shared administrator identity serves people and automation;
- a wildcard was added to fix one denial and never revisited;
- development, CI, and production use the same credentials;
- a container runs privileged because one capability was needed;
- authorization is enforced only in presentation or routing code;
- emergency access has no expiry, audit, or review.

### Handbook examples

- [Identity, Permissions, ACLs, and Privilege Boundaries](../operating-systems/48-identity-permissions-acls-and-privilege-boundaries.md) grounds local authority.
- [IAM: Principals, Policies, Roles, and Temporary Credentials](../aws/92-iam-principals-policies-roles-and-temporary-credentials.md) applies the pattern in cloud governance.
- [Container Security and Least Privilege](../containers/87-container-security-and-least-privilege.md) limits runtime authority.
- [Security, Privacy, and Multi-Tenant Boundaries](../system-design/115-security-privacy-and-multi-tenant-boundaries.md) connects authority to service and tenant invariants.

### Related patterns

[Identity Before Authority](#identity-before-authority), [Failure Containment](#failure-containment), and [Explicit State and Ownership](#explicit-state-and-ownership).

### Practice: verify a read-only connection

A report consumer needs to read a database. Verify both sides of the grant by reading the intended record and attempting a write with the same connection. This Python 3.11+ fixture creates its own SQLite database in a temporary directory.

```python
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    database = Path(directory) / "report state.db"
    with closing(sqlite3.connect(database)) as writer:
        writer.execute("CREATE TABLE reports (report_id TEXT, state TEXT)")
        writer.execute("INSERT INTO reports VALUES (?, ?)", ("r17", "ready"))
        writer.commit()

    uri = database.resolve().as_uri() + "?mode=ro"
    query = "SELECT state FROM reports WHERE report_id = ?"
    with closing(sqlite3.connect(uri, uri=True)) as reporter:
        assert reporter.execute(query, ("r17",)).fetchone() == ("ready",)
        try:
            reporter.execute("UPDATE reports SET state = ?", ("archived",))
        except sqlite3.OperationalError as error:
            assert error.sqlite_errorcode == sqlite3.SQLITE_READONLY, error
            print(error.sqlite_errorname)
        else:
            raise AssertionError("the reporting connection allowed a write")

    with closing(sqlite3.connect(uri, uri=True)) as verifier:
        assert verifier.execute(query, ("r17",)).fetchone() == ("ready",)
```

[SQLite documents the `mode=ro` URI option](https://sqlite.org/uri.html) for the database opened by that connection. The positive and negative checks exercise the same principal or connection choice in a least-privilege review. Here the restriction belongs to this connection. If the reporting process needs to lack filesystem write access or a database server's write privileges, test those controls independently using the identity it will actually run as. See [Identity, Authentication, Authorization, and Permissions](../foundations/07-identity-authentication-authorization-and-permissions.md) for the boundary to name in that test.

## Identity Before Authority

### Intent

Establish exactly which principal, object, artifact, endpoint, revision, or state is involved before reasoning about what it may do or what happened to it.

### Forces

Names are convenient but ambiguous. Usernames, tags, branches, hostnames, paths, ports, and display names can move, collide, or refer through indirection. Authority and evidence attach to a concrete identity, not a label interpreted differently by each layer.

### Apply the pattern

Ask:

- Is this a human, workload, service, session, or delegated principal?
- Which authentication event and credential established it?
- Which immutable artifact digest, source revision, policy revision, or object ID is running?
- Which namespace gives the name meaning?
- Can the identifier be reused, renamed, or reassigned?
- Which tenant, account, region, environment, and time window qualify it?
- Does the enforcement point receive the verified identity or a caller-supplied claim?

Resolve indirection before changing authority. A file path may name a symbolic link; a container tag may name a different digest tomorrow; an IP address may host several identities; a project ID may repeat across tenants.

### Warning signs

- permission is discussed before the acting principal is known;
- a mutable tag is treated as provenance;
- logs contain a display name but no stable subject or tenant identifier;
- cache keys omit identity dimensions that change a decision;
- a hostname or port is mistaken for an authenticated peer;
- rollback names a release label but not an immutable artifact.

### Handbook examples

- [File Identity, Hard Links, and Symbolic Links](../operating-systems/39-file-identity-hard-links-and-symbolic-links.md) separates names from filesystem objects.
- [Sockets, Ports, and Endpoint Ownership](../networking/56-sockets-ports-and-endpoint-ownership.md) separates endpoint coordinates from process and peer identity.
- [Registries, Tags, Digests, and Image Provenance](../containers/81-registries-tags-digests-and-image-provenance.md) establishes artifact identity.
- [A Complete Cross-Layer Engineering Investigation](../observability/129-a-complete-cross-layer-engineering-investigation.md) shows an authorization cache failure caused by incomplete decision identity.

### Related patterns

[Least Privilege](#least-privilege), [Stable Interfaces](#stable-interfaces), and [Explicit State and Ownership](#explicit-state-and-ownership).

### Practice: match an import to its actual source file

Two invocations print the same module version and return different behavior. Identify the actual module before changing the dependency. This Python 3.11+ fixture creates a temporary virtual environment and two synthetic modules with one version label.

```python
import json
import os
import subprocess
import venv
from pathlib import Path
from tempfile import TemporaryDirectory

PROBE = """
import json
import report_rules

print(json.dumps([report_rules.__version__, report_rules.__file__, report_rules.limit()]))
"""


def run(command, cwd):
    return subprocess.check_output(command, cwd=cwd, text=True, timeout=15).strip()


def fixture(path, limit):
    path.write_text(
        f'__version__ = "1.0"\ndef limit():\n    return {limit}\n',
        encoding="utf-8",
    )


with TemporaryDirectory() as directory:
    root = Path(directory)
    sandbox = root / "environment"
    checkout = root / "checkout"
    checkout.mkdir()
    venv.EnvBuilder(with_pip=False).create(sandbox)
    python = sandbox / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

    library = Path(run(
        [str(python), "-I", "-c", 'import sysconfig; print(sysconfig.get_path("purelib"))'],
        root,
    ))
    environment_module = library / "report_rules.py"
    checkout_module = checkout / "report_rules.py"
    fixture(environment_module, 100)
    fixture(checkout_module, 10)

    ordinary = json.loads(run([str(python), "-E", "-c", PROBE], checkout))
    isolated = json.loads(run([str(python), "-I", "-c", PROBE], checkout))
    assert ordinary[0] == isolated[0] == "1.0"
    assert Path(ordinary[1]).resolve() == checkout_module.resolve() and ordinary[2] == 10
    assert Path(isolated[1]).resolve() == environment_module.resolve() and isolated[2] == 100
    print("ordinary launch", ordinary[0], ordinary[2])
    print("isolated launch", isolated[0], isolated[2])
```

[Python documents the startup path differences between `-E` and `-I`](https://docs.python.org/3.14/using/cmdline.html#cmdoption-I). The isolated launch still uses the temporary environment this fixture created. In a real diagnosis, capture the interpreter and module path from the failing launch before changing its mode. Use [Python environments and packaging](../automation/71-python-environments-dependencies-and-packaging.md) to check the installed artifact separately.

## Small Tools, Loosely Coupled

### Intent

Prefer focused capabilities that connect through explicit, replaceable data and failure boundaries. Keep coupling low enough that a tool can be understood, tested, and reused without importing an entire environment.

### Forces

Small tools reduce local cognitive load and encourage reuse. A useful workflow still needs coordination, error propagation, shared formats, and performance. Too many subprocesses, services, or adapters can move complexity into glue and operations.

### Apply the pattern

- Give a tool one coherent job and a clear name.
- Accept inputs explicitly; avoid hidden global state.
- emit stable machine-readable output separately from diagnostics.
- use exit status or typed errors consistently.
- make partial output and retry behavior clear.
- keep policy at the composition boundary when several tools share it.
- measure whether process or network boundaries are justified.

The pattern is about coupling, not line count. A substantial library with a narrow contract can be a small tool in architectural terms. A ten-line script that assumes a particular directory, shell state, credential, and unversioned output is tightly coupled.

### Warning signs

- output intended for humans is scraped as an API;
- every tool parses and reimplements the same policy;
- one failure is swallowed and the pipeline continues with incomplete data;
- a helper mutates global state without declaring ownership;
- a distributed service exists only because a local module felt insufficiently fashionable.

### Handbook examples

- [The Unix Way: Composability in Practice](../foundations/11-the-unix-way-composability-in-practice.md) establishes the tool philosophy.
- [Reading and Transforming Text](../terminal/17-reading-and-transforming-text.md) composes focused command-line transformations.
- [Subprocesses, HTTP Clients, and External Boundaries](../automation/70-subprocesses-http-clients-and-external-boundaries.md) makes integration failure explicit.
- [From Requirements to a System Model](../system-design/106-from-requirements-to-a-system-model.md) prevents premature service decomposition.

### Related patterns

[Composition over Complexity](#composition-over-complexity), [Stable Interfaces](#stable-interfaces), and [Separation of Concerns](#separation-of-concerns).

### Practice: keep filenames intact between tools

A listing tool sends three filenames to a second tool that counts their bytes. Predict which names survive whitespace splitting. Then replace the text convention with a structured payload that keeps record boundaries. Run this in Python 3.11 or later.

```python
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

PRODUCER = """
import json
import sys

print(json.dumps(sys.argv[1:]))
"""
CONSUMER = """
import json
import sys
from pathlib import Path

paths = json.load(sys.stdin)
print(json.dumps({path: len(Path(path).read_bytes()) for path in paths}))
"""

with TemporaryDirectory() as directory:
    root = Path(directory)
    files = {"report Q2.txt": b"one", "-held.txt": b"four", "caf\u00e9.txt": b"five!"}
    for name, content in files.items():
        (root / name).write_bytes(content)

    assert " ".join(files).split() != list(files)
    payload = subprocess.check_output(
        [sys.executable, "-c", PRODUCER, *files], cwd=root,
        encoding="utf-8", timeout=5,
    )
    assert json.loads(payload) == list(files)
    counted = subprocess.run(
        [sys.executable, "-c", CONSUMER], cwd=root,
        input=payload, capture_output=True, encoding="utf-8", check=True, timeout=5,
    )
    result = json.loads(counted.stdout)
    assert result == {name: len(content) for name, content in files.items()}
    print(f"counted {len(result)} intact filename records")
```

[The JSON standard defines the representation of strings](https://www.rfc-editor.org/rfc/rfc8259.html#section-7). This fixture passes captured output between two invocations and uses only synthetic filenames it created. Keep that data contract when replacing either tool. If a caller instead invokes a command with option parsing, use [argument vectors and explicit operand boundaries](../terminal/12-command-line-grammar-and-getting-help.md) appropriate to that command.

## Automate Repetitive Work

### Intent

Observe, simplify, define, and test a repeated manual process, then automate it so the same inputs produce controlled, reviewable, recoverable outcomes.

### Forces

Automation reduces toil, variation, and delay while increasing execution speed and reach. It can also scale an incorrect assumption, destructive default, or hidden credential. The more authority automation has, the stronger its identity, validation, observability, and recovery contract must be.

### Apply the pattern

1. Perform and observe the manual workflow.
2. remove unnecessary steps and decisions.
3. define inputs, preconditions, outputs, side effects, and ownership.
4. make repeated execution idempotent or explicitly state otherwise.
5. validate and plan before mutation.
6. use least privilege and isolate untrusted inputs.
7. test success, partial failure, interruption, retry, and cleanup.
8. emit structured evidence and a useful exit status.
9. provide pause, abort, rollback, and safe resumption where risk requires them.
10. measure whether the automation still saves effort and preserves its assumptions.

Automate a decision only when the decision rule is stable and observable. Keep human judgment where context remains material; automate evidence collection and reversible preparation around it.

### Warning signs

- the manual process is not understood but is called toil;
- success means the script exited zero rather than the user outcome being verified;
- retries duplicate side effects;
- a scheduled task has no owner or expiry;
- failures require editing state manually before rerun;
- generated output becomes an unreviewed independent source of truth.

### Handbook examples

- [Deciding What to Automate](../automation/64-deciding-what-to-automate.md) defines the selection boundary.
- [Idempotency, State, Retries, and Recovery](../automation/74-idempotency-state-retries-and-recovery.md) handles repeated and interrupted execution.
- [A Complete CI/CD Automation Lifecycle](../automation/77-a-complete-ci-cd-automation-lifecycle.md) automates a trusted delivery chain.
- [Infrastructure as Code and a Complete AWS Delivery Lifecycle](../aws/105-infrastructure-as-code-and-a-complete-aws-delivery-lifecycle.md) reconciles cloud state through reviewed automation.

### Related patterns

[Explicit State and Ownership](#explicit-state-and-ownership), [Least Privilege](#least-privilege), and [Failure Containment](#failure-containment).

### Practice: estimate recurring savings after exceptions

A team spends five minutes per report on 20 reports each week. It proposes a job that leaves one minute of review per report and takes 25 minutes of weekly maintenance. Each exception adds 12 minutes for investigation and completion. The initial build takes 90 minutes.

| Observed exception rate | Weekly automated work | Weekly difference from 100 minutes of manual work |
| --- | ---: | ---: |
| 2 exceptions | 20 + 25 + 24 = 69 minutes | 31 minutes saved |
| 6 exceptions | 20 + 25 + 72 = 117 minutes | 17 minutes added |

At two exceptions per week the initial build costs about three weeks of savings. At five exceptions the job takes 105 minutes. Before making it the default, define who completes exceptions and what qualifies as one. Trial it on the same mix of inputs as the manual work. Track end-to-end minutes and the exception count by cause.

Use [Deciding What to Automate](../automation/64-deciding-what-to-automate.md) to identify a narrower part of the task to keep automated if exceptions dominate. Use the [post-incident learning chapter](../observability/128-post-incident-learning-and-continuous-improvement.md) to assign the decision and a date to recheck the evidence.

## Explicit State and Ownership

### Intent

Make current state, desired state, transition, authority, and cleanup responsibility visible. Ensure every durable resource, queue, incident action, temporary grant, and configuration deviation has an owner and lifecycle.

### Forces

Implicit state makes simple interfaces convenient but produces drift, race conditions, and abandoned resources. Fully explicit state requires more modeling and records. Distributed systems add partial observation and concurrent actors, so ownership must include who may reconcile conflict.

### Apply the pattern

Represent:

- observed state and its time or revision;
- desired state and who declared it;
- transition status, generation, and last result;
- exclusive or shared ownership rules;
- concurrency and conflict behavior;
- terminal, failed, paused, and unknown states;
- cleanup, expiry, and transfer of ownership;
- evidence that the intended outcome exists.

Use state machines when transitions matter. Use immutable events when history matters, but define how current state is derived. A queue needs ownership of in-flight messages; an incident needs one active commander; infrastructure code needs an authoritative reconciler.

### Warning signs

- two controllers believe they own the same field or resource;
- “running” does not distinguish starting, ready, draining, failed, or stale;
- temporary resources have no expiry or cost owner;
- a handoff transfers responsibility without current state;
- cleanup depends on the person who remembers creating something;
- dashboards show desired replicas but not ready or serving capacity.

### Handbook examples

- [The Working Tree, Index, and `HEAD`](../git/25-the-working-tree-index-and-head.md) names distinct repository states.
- [Process Creation, Execution, and Lifecycle](../operating-systems/42-process-creation-execution-and-lifecycle.md) follows operating-system state transitions.
- [Orchestration Foundations and Kubernetes Mental Models](../containers/88-orchestration-foundations-and-kubernetes-mental-models.md) introduces reconciliation and ownership.
- [Incident Response and Operational Coordination](../observability/127-incident-response-and-operational-coordination.md) applies explicit state under time pressure.

### Related patterns

[Identity Before Authority](#identity-before-authority), [Automate Repetitive Work](#automate-repetitive-work), and [Stable Interfaces](#stable-interfaces).

### Practice: reject completion from a former owner

A scheduler reassigns a job to a new worker. The first worker can still send a late completion. Model the ownership generation in the job record, then check both workers against the same completion rule. This Python 3.11+ fixture uses one in-memory SQLite database to make the event order explicit.

```python
import sqlite3
from contextlib import closing


def complete(database, job_id, worker, generation):
    return database.execute(
        """UPDATE jobs SET state = 'done'
           WHERE job_id = ? AND owner = ? AND generation = ? AND state = 'running'""",
        (job_id, worker, generation),
    ).rowcount


with closing(sqlite3.connect(":memory:")) as database:
    database.execute(
        "CREATE TABLE jobs (job_id TEXT PRIMARY KEY, owner TEXT, generation INTEGER, state TEXT)"
    )
    database.execute("INSERT INTO jobs VALUES (?, ?, ?, ?)", ("r17", "worker-a", 1, "running"))
    database.commit()

    moved = database.execute(
        """UPDATE jobs SET owner = ?, generation = generation + 1
           WHERE job_id = ? AND owner = ? AND generation = ? AND state = 'running'""",
        ("worker-b", "r17", "worker-a", 1),
    )
    assert moved.rowcount == 1
    database.commit()

    late = complete(database, "r17", "worker-a", 1)
    still_active = database.execute("SELECT state FROM jobs WHERE job_id = 'r17'").fetchone()
    on_time = complete(database, "r17", "worker-b", 2)
    database.commit()
    final = database.execute("SELECT owner, generation, state FROM jobs").fetchone()
    assert late == 0 and still_active == ("running",)
    assert on_time == 1 and final == ("worker-b", 2, "done")
    print(late, on_time, final)
```

Read the [Python SQLite modification count](https://docs.python.org/3.14/library/sqlite3.html#sqlite3.Cursor.rowcount) as evidence for the conditional write. The fixture checks ownership at the state transition. A design that also writes to a remote system must independently specify how that system recognizes or rejects stale effects. Use [work queue recovery](../automation/76-scheduling-concurrency-and-work-queues.md) to identify which state needs the guard and which actor can reconcile a late result.

## Failure Containment

### Intent

Bound the time, work, resources, dependency reach, retry amplification, data exposure, and operational blast radius of a fault so the system degrades predictably and can recover.

### Forces

Distributed and concurrent systems experience partial failure. Retries, queues, caches, replicas, and autoscaling improve normal operation but can amplify overload or extend stale state. Hard bounds may reject legitimate work; missing bounds turn one slow dependency into system-wide collapse.

### Apply the pattern

- set end-to-end deadlines and allocate bounded child timeouts;
- cancel abandoned downstream work;
- bound retries by attempts, time, budget, and idempotency;
- cap queue length and age, concurrency, payload, batch, and memory;
- isolate tenants, priorities, workloads, and failure domains;
- shed work before resources become unrecoverable;
- use circuit breaking only with measurable recovery behavior;
- preserve redundancy and headroom for credible loss;
- make degraded modes explicit and correctness-safe;
- inject bounded failures and verify recovery, not only survival.

Containment includes security: tenant scope, least privilege, network boundaries, and evidence access limit the impact of compromise or error.

### Warning signs

- every caller retries independently with no shared budget;
- queues are “temporary” but unbounded;
- timeouts exceed the caller's remaining deadline;
- autoscaling callers overload a fixed downstream service;
- one tenant or bulk job consumes all shared capacity;
- a failure test has no abort threshold or recovery objective;
- graceful degradation silently weakens correctness or authorization.

### Handbook examples

- [TCP Reliability, Flow Control, and Connection State](../networking/58-tcp-reliability-flow-control-and-connection-state.md) shows bounded flow and recovery at transport.
- [Scheduling, Concurrency, and Work Queues](../automation/76-scheduling-concurrency-and-work-queues.md) bounds automated work.
- [Resilience, Timeouts, Retries, and Failure Containment](../system-design/114-resilience-timeouts-retries-and-failure-containment.md) develops the system-design pattern.
- [Load Testing, Capacity Planning, and Failure Injection](../observability/126-load-testing-capacity-planning-and-failure-injection.md) validates limits before real failure.

### Related patterns

[Least Privilege](#least-privilege), [Explicit State and Ownership](#explicit-state-and-ownership), and [Layered Systems](#layered-systems).

### Practice: bound a local helper call

A report command calls a helper. Give the helper a short completion budget and treat a timeout as a failed attempt before publication. This Python 3.11+ exercise uses a direct Python child and a temporary report.

```python
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HELPER = """
import sys
import time

if sys.argv[1] == "stalled":
    time.sleep(20)
print("report r18")
"""


def refresh(report, mode):
    try:
        completed = subprocess.run(
            [sys.executable, "-c", HELPER, mode],
            capture_output=True, text=True, check=True, timeout=2,
        )
    except subprocess.TimeoutExpired:
        return "timed out"

    report.write_text(completed.stdout, encoding="utf-8")
    return "published"


with TemporaryDirectory() as directory:
    report = Path(directory) / "report.txt"
    report.write_text("report r17\n", encoding="utf-8")
    stalled = refresh(report, "stalled")
    assert stalled == "timed out" and report.read_text(encoding="utf-8") == "report r17\n"
    print(stalled, report.read_text(encoding="utf-8").strip())

    recovered = refresh(report, "normal")
    assert recovered == "published" and report.read_text(encoding="utf-8") == "report r18\n"
    print(recovered, report.read_text(encoding="utf-8").strip())
```

[Python documents the `subprocess.run` timeout](https://docs.python.org/3.14/library/subprocess.html#subprocess.run) and the wait for the terminated direct child. Process creation may add time before the timeout can be applied. This fixture observes one subprocess and reads the report after each call. If a real helper starts descendants, determine their lifecycle separately. If readers open the report during publication, add the [interrupted publication test](#using-the-patterns-together) for the writer. Use [resilience and timeout budgets](../system-design/114-resilience-timeouts-retries-and-failure-containment.md) to choose where this call fits in the caller's wider deadline.

## Convention over Unnecessary Configuration

### Intent

Provide a documented, safe, unsurprising default for the common case so users configure only meaningful differences. Keep the default observable and offer an intentional escape path when requirements differ.

### Forces

Configuration supports diverse environments but transfers design work to every user and multiplies states to test. Convention reduces decisions and improves consistency but can hide assumptions, exclude uncommon needs, or become accidental policy.

### Apply the pattern

- choose the simplest default that is safe for the intended context;
- document its semantics, scope, security posture, and lifecycle;
- make the effective value inspectable at runtime;
- validate overrides and reject contradictory combinations;
- distinguish omission from an explicit zero, false, empty, or inherit value;
- keep secrets and environment-specific identity out of source defaults;
- deprecate old options with usage evidence and migration paths;
- add configuration only when a real requirement cannot be expressed by composition or a stable convention.

Security-sensitive defaults should fail closed. Performance defaults should be conservative and bounded. A convention must not silently infer tenant, environment, or authority from an ambiguous name.

### Warning signs

- every deployment copies the same large configuration file;
- an option exists because one historical caller once needed it;
- the runtime cannot report which default became effective;
- changing a library default silently changes security or durability;
- boolean flags interact into an undocumented state machine;
- users must override an unsafe default before first use.

Convention also has a stopping condition: when contexts have genuinely different requirements, one universal default becomes hidden coupling. Split profiles or require an explicit decision.

### Handbook examples

- [Shell Startup, Configuration, and `PATH`](../terminal/22-shell-startup-configuration-and-path.md) makes inherited convention and override order visible.
- [Python Environments, Dependencies, and Packaging](../automation/71-python-environments-dependencies-and-packaging.md) uses ecosystem conventions while preserving reproducibility.
- [Configuration, Secrets, Logging, and Observability](../automation/72-configuration-secrets-logging-and-observability.md) separates defaults from environment state and secrets.
- [Architecture Decisions, Tradeoffs, and Evolution](../system-design/116-architecture-decisions-tradeoffs-and-evolution.md) records when requirements justify a departure from convention.

### Related patterns

[Stable Interfaces](#stable-interfaces), [Separation of Concerns](#separation-of-concerns), and [Explicit State and Ownership](#explicit-state-and-ownership).

### Practice: make an effective default observable

A local preview server needs a default port and a way to override it. Record which source supplied the effective port. Also decide what an explicitly empty override should do. In Python 3.11 or later, exercise the resolver with synthetic settings. The fixture only resolves configuration values.

```python
import argparse


def preview_port(arguments, environment):
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", default=argparse.SUPPRESS)
    options = vars(parser.parse_args(arguments))

    if "port" in options:
        value, source = options["port"], "command line"
    elif "REPORT_PORT" in environment:
        value, source = environment["REPORT_PORT"], "environment"
    else:
        value, source = "8080", "default"

    if not (value.isascii() and value.isdecimal() and len(value) <= 5):
        raise ValueError(f"invalid port from {source}")
    port = int(value)
    if not 1 <= port <= 65535:
        raise ValueError(f"invalid port from {source}")
    return port, source


cases = (
    ([], {}, (8080, "default")),
    ([], {"REPORT_PORT": "8081"}, (8081, "environment")),
    (["--port", "8082"], {"REPORT_PORT": "8081"}, (8082, "command line")),
)
for arguments, environment, expected in cases:
    resolved = preview_port(arguments, environment)
    assert resolved == expected
    print(resolved)

try:
    preview_port([], {"REPORT_PORT": ""})
except ValueError as error:
    assert str(error) == "invalid port from environment"
    print(error)
else:
    raise AssertionError("expected an explicit empty override to fail")
```

[Python's `argparse` documentation](https://docs.python.org/3.14/library/argparse.html#default) describes suppressing the attribute when the flag is absent. That lets the application tell omission from an explicit value. The observed provenance makes it easier to explain why the same launcher starts differently in two environments. In a real application, record source labels for sensitive settings and follow the [configuration and secrets chapter](../automation/72-configuration-secrets-logging-and-observability.md) when deciding which values may be logged.

## Using the patterns together

A useful review sequence is:

1. **Identity before authority:** establish the exact user, workload, artifact, object, revision, and environment.
2. **Layered systems:** draw the journey and locate each responsibility and failure boundary.
3. **Separation of concerns:** distinguish policy, mechanism, data, presentation, and lifecycle.
4. **Stable interfaces:** state the contracts and compatibility obligations at each boundary.
5. **Composition over complexity:** assemble cohesive parts without hiding ordering or failure.
6. **Small tools, loosely coupled:** minimize assumptions between parts.
7. **Convention over unnecessary configuration:** make the safe common path easy and visible.
8. **Least privilege:** narrow every principal's authority to the required operation and duration.
9. **Explicit state and ownership:** show what exists, what should exist, and who reconciles it.
10. **Failure containment:** bound time, work, resources, dependencies, and blast radius.
11. **Automate repetitive work:** encode the stable, reviewed process with evidence and recovery.

The sequence is not mandatory. It reveals dependencies between patterns. Automating before state and ownership are explicit scales ambiguity. Granting privilege before identity is established authorizes the wrong subject. Composing components before interfaces are stable spreads implementation detail. Adding configuration before a convention is tested distributes the design burden to every user.

When a pattern conflicts with another, make the tradeoff explicit. A stable interface may preserve a poor convention temporarily while a migration proceeds. Failure containment may require rejecting work that composition could technically accept. Least privilege may add operational steps that automation must safely carry. The goal is not pattern purity; it is a system whose choices, boundaries, and consequences can be understood and defended.

### Practice: review a proposed publication change

A team wants to replace a manual report export with a scheduled job. Readers open the report through a stable link. The proposal updates that link as soon as the job creates a candidate file, then validates the report. The reporting team requires the last valid report to remain available when an export fails.

Use [Stable Interfaces](#stable-interfaces) to state what a reader can rely on. Use [Explicit State and Ownership](#explicit-state-and-ownership) to identify who can publish and which candidate belongs to which run. Use [Failure Containment](#failure-containment) to decide what readers should see when generation stops partway through.

For a tabletop review, start with published report `r17`. Have the fixture for `r18` expect two data rows, then pause after it writes the first. Try one run that continues to success and another that ends with the partial candidate. Follow the link as a reader at each step.

| Evidence to collect | What would support approval |
| --- | --- |
| The exporter revision, visible report identifier, and validation result from a successful run | The stable link opens the validated two-row `r18` |
| A read through the stable link while generation is paused | The prior validated `r17` still opens |
| A failed validation followed by another run with the same invalid inputs | Both attempts record failure and leave the stable link on `r17` |
| Reads through the stable link during the actual publication step | Each read opens a complete `r17` or a complete `r18` |

Write one review decision using the requirement, the observed behavior, and the condition for approval. A decision for the proposal as written could require holding the candidate outside the reader path and changing the link after validation. The team still needs to test reads during that change using its publication mechanism.

Use [Idempotency, State, Retries, and Recovery](../automation/74-idempotency-state-retries-and-recovery.md) to specify the repeat run. Use [Reproducing Failures and Building Minimal Cases](../observability/119-reproducing-failures-and-building-minimal-cases.md) to capture the smallest fixture that distinguishes a partially written candidate from a complete report. Include the publication owner and the exact observations in the review so another developer can repeat it.

## Appendix review checklist

- Can each important object and principal be identified without an ambiguous mutable label?
- Can one user journey be followed across named layers and correlation boundaries?
- Are policy, mechanism, data, presentation, and lifecycle separated where they change differently?
- Do components have cohesive responsibilities and explicit error contracts?
- Can interfaces evolve without surprising consumers?
- Is authority minimal, temporary where possible, and denied by default?
- Are tools reusable without hidden global state or human-output scraping?
- Was automation built from a stable, observable, recoverable manual contract?
- Are current state, desired state, controller, owner, and cleanup visible?
- Are time, retries, queues, concurrency, resources, tenants, and blast radius bounded?
- Does the common case use a documented safe default with inspectable overrides?
- Are exceptions and tradeoffs recorded with the evidence that justified them?

The patterns are successful when they improve questions and decisions, not when every design document repeats their names.
