# How to Use This Handbook

This handbook should be read progressively, but it is also designed for later reference.

## Choose a route across parts

Follow a route when one task crosses the boundaries covered by different parts. Start with the first uncertain step and carry the evidence into the next chapter.

| Work in progress | Establish the starting evidence | Carry it into the next decision | Bring back |
| --- | --- | --- | --- |
| A local change works on one machine | [Inspect the operating-system context](handbook/operating-systems/49-a-cross-platform-operating-system-investigation.md) | [Verify the proposed Git change](handbook/git/36-a-complete-git-change-lifecycle.md) | A failing and passing invocation, plus the revision and environment for each |
| A local build needs to become a deployment | [Trace the CI delivery lifecycle](handbook/automation/77-a-complete-ci-cd-automation-lifecycle.md) | [Verify the container delivery handoff](handbook/containers/89-a-complete-container-delivery-workflow.md) | The tested source revision, produced image identity, and runtime observation |
| A request fails through several services | [Locate the first unproven network boundary](handbook/networking/63-a-complete-network-troubleshooting-workflow.md) | [Follow the investigation across application layers](handbook/observability/129-a-complete-cross-layer-engineering-investigation.md) | One correlated request and an explicit observation or open question at each boundary |
| A proposed design needs a recovery plan | [Name the recovery requirement and affected users](handbook/system-design/117-a-complete-system-design-review.md) | [Trace the infrastructure change and rollback conditions](handbook/aws/105-infrastructure-as-code-and-a-complete-aws-delivery-lifecycle.md) | A named owner, known-good configuration, and a test that distinguishes recovery from a successful deployment |

Use the part introductions below for sequential study. For a task you can practice without infrastructure, use a local exercise in the linked chapter to make the first observation and record which later checks need a shared environment.

## During initial learning

Work through chapters in order within each part. Later chapters assume the mental models established earlier. Do not rush to memorize commands before understanding the system they operate on.

For each chapter:

1. Read for the central mental model.
2. Connect it to prior chapters.
3. Complete the practice section.
4. Test the idea in real work.
5. Record questions, failures, and better examples for future revisions.

### Repeat a practice with one assumption changed

After a practice works once, change one assumption. Write what you expect to observe and run the smallest safe check that could show you were wrong.

1. Name the boundary the example tests. Identify the tool, the input it received, and where you can read the result.
2. Save a baseline command and result from a disposable workspace.
3. Change one input, state, or environment setting. Predict which observation should change and which should stay stable.
4. Compare the result with your prediction. Write the first check you would run if the same symptom appeared in a different tool.

For example, start with [Git's working tree and index](handbook/git/25-the-working-tree-index-and-head.md). Edit a tracked file in a practice repository, then stage that edit. Before staging, predict what `git diff` and `git diff --staged` will show. After staging, identify which comparison moved. The transferable check is to name both sides of a comparison before interpreting its output. Apply the same check to an environment diff when reading [a container delivery result](handbook/containers/89-a-complete-container-delivery-workflow.md).

## During daily engineering work

Start with the decision you need to make. Use the linked chapters to find the relevant system boundary, then write down the observation that will tell you whether your next step worked.

### Rehearse a report change across three boundaries

A report producer will add an optional column and move publication into a job. Rehearse the change using the linked disposable fixtures. Each step answers a different question about the proposed release.

1. [Check the existing consumer contracts](handbook/appendices/engineering-patterns.md#practice-check-compatibility-from-the-readers-side). Run both readers on the original and expanded CSV. Record the supported consumer that would fail and the compatibility condition that has to hold before the rollout.
2. [Verify the proposed snapshot](handbook/git/36-a-complete-git-change-lifecycle.md#practice-test-the-files-the-reviewer-will-receive). Compare the failing staged candidate and passing working files before staging the repair. Record the candidate tree identity with its check result.
3. [Rehearse an interrupted publication](handbook/automation/74-idempotency-state-retries-and-recovery.md#practice-publish-only-a-validated-report). Record the report readers can open after interruption and after a successful retry. If a service drains a queue before a rollout, use the [drain fixture](handbook/automation/76-scheduling-concurrency-and-work-queues.md#practice-verify-that-shutdown-drained-admitted-work) to check which job can still change the report.

Finish with a review note that names the compatibility condition, the tested source state, and the last report readers can still access after failure. If the named-column reader passes while a supported positional reader fails, record how the positional reader will remain supported or be upgraded before approval.

### Make a first change in an unfamiliar repository

Start in a checkout you are authorized to work on. Identify the project and the state you received before running setup or changing a file.

```bash
git rev-parse --show-toplevel
git status --short --branch
git log -1 --oneline
```

1. Read the repository's setup and contribution instructions. Find the runtime version, dependency setup, and local check used for the area you will touch. Compare the command with the relevant CI job if the documentation and build configuration disagree.
2. Run the smallest documented check for that area before editing. Record the revision, the command, and its result. If the baseline fails, keep its diagnostic so you can distinguish a pre-existing problem from a regression.
3. Locate the behavior from a caller, test, or user-visible output. Use [text search](handbook/terminal/16-searching-text-and-working-with-regular-expressions.md) to find where the behavior is defined and tested. For a bug, use [minimal reproduction](handbook/observability/119-reproducing-failures-and-building-minimal-cases.md) to choose one case that exposes it.
4. Make the smallest change that produces the expected result. Run the focused check again and verify a nearby behavior that should still work. Use [staging and coherent commits](handbook/git/26-staging-and-making-coherent-commits.md) to inspect the actual diff before sharing it.

A reviewer should be able to read the expected behavior, reproduce it on that revision, and see which command verified the change. For an end-to-end practice repository, use [A Complete Git Change Lifecycle](handbook/git/36-a-complete-git-change-lifecycle.md).

### Write the first-change brief

Before editing an unfamiliar repository, write down the result you need to change and what would show the change is safe. Save the note in your working record or the draft review.

| Record | Example |
| --- | --- |
| Behavior someone observed | A job with an explicit retry limit of zero retries anyway |
| Expected contract | Zero disables retries. An omitted limit uses the default |
| Baseline check | Reproduce zero with one fixture and check the omitted and positive-limit cases on the same revision |
| Narrow change | Correct limit selection and add the zero-case regression test |
| Finish condition | The zero-case check passes, the omitted and positive cases still pass, and the proposed diff covers the selected behavior |

Name the observable outcome before deciding which module owns it. If reproducing the behavior reveals that existing callers depend on the current result, verify their contract and revisit the proposed scope. Keep a minimal fixture and its setup alongside the change so the reviewer can reproduce the claim. For a shared change, carry that baseline into [the review-ready handoff](handbook/git/34-pull-requests-review-and-merge-policy.md).

### Recover a Git change

Start with [the working tree, index, and HEAD](handbook/git/25-the-working-tree-index-and-head.md) to locate the change. [Undoing Changes and Recovering Work](handbook/git/33-undoing-changes-and-recovering-work.md) helps you choose a recovery path based on where the change lives and whether others already depend on it. Verify the resulting diff and branch history before sharing the recovery.

### Follow one behavior change from report to rollout

Use the retry-limit change as a small worked example of a normal delivery cycle. Carry the same behavior claim into each step. In this case, an explicit zero allows the initial attempt and disables retries.

1. [Find what changed in history](handbook/git/27-reading-history-and-investigating-changes.md#practice-trace-the-revision-that-changed-a-default). Identify the behavior to reproduce and save its starting revision.
2. [Capture the failing case and passing controls](handbook/automation/73-testing-linting-and-type-checking-automation.md#practice-establish-the-failing-case-before-editing). Make a narrow correction and rerun the same focused check.
3. [Review the effect at the caller](handbook/git/34-pull-requests-review-and-merge-policy.md#practice-carry-one-behavior-from-the-diff-to-a-caller). Record the checked candidate revision and prove how zero changes the observed number of attempts.
4. [Review old and new readers](handbook/system-design/107-interfaces-contracts-and-evolution.md#practice-test-a-persisted-setting-against-old-and-new-readers). Decide when the new value may be persisted and which fallback can still process it.
5. [Verify the first cohort](handbook/automation/77-a-complete-ci-cd-automation-lifecycle.md#practice-distinguish-a-deployed-setting-from-its-effect). Check the serving revision and the relevant caller outcome before expanding.

At the end, hand off the affected cohort, observable success condition, and proven fallback. Use the [rollout handoff rehearsal](handbook/observability/127-incident-response-and-operational-coordination.md#practice-hand-off-a-paused-rollout-with-a-constrained-rollback) when someone else needs to take the next action.

### Find where a request fails

Use the [network troubleshooting workflow](handbook/networking/63-a-complete-network-troubleshooting-workflow.md) to choose where to test name resolution, connection establishment, TLS, or the application response. If you have a trace for the failing request, use [traces and causal context](handbook/observability/122-traces-profiles-and-causal-context.md) to narrow the delay or failure to a specific part of the request. Record the exact probe and where it ran so someone else can reproduce the result.

### Write a change note that someone can verify

When you hand off a behavior change, write what a recipient can observe and when they should expect to observe it. Start with the users or operators affected. Include the verification record that someone else can repeat.

| Include | Example for a retry-limit fix |
| --- | --- |
| What the user can observe | An explicit zero allows the initial attempt and disables retries. An omitted value still uses the default |
| When the behavior applies | Only the enabled cohort has upgraded readers and a compatible fallback |
| How to verify it | Use the recorded candidate and a failure probe. Observe zero additional attempts for the explicit-zero case and the default for the omitted case |
| When to stop or escalate | An eligible old reader still handles work, the zero probe has no matching observation, or the fallback cannot read the new configuration |

Write the user-facing behavior before implementation details. Put the tested revision, environment, and evidence next to the deployment record. Follow [the incident handoff chapter](handbook/observability/127-incident-response-and-operational-coordination.md) if the change is paused and another responder needs to take ownership.

### Make a manual workflow repeatable

Use [Deciding What to Automate](handbook/automation/64-deciding-what-to-automate.md) to identify the inputs, outputs, and people who own the decision. Use [Idempotency, State, Retries, and Recovery](handbook/automation/74-idempotency-state-retries-and-recovery.md) to design for a rerun after interruption. Test a successful run, a repeated run, and a failure after one step has changed state.

### Follow a change from commit to deployment

Use this route when a change passed locally and the next question is whether the shared environment received the tested result.

1. [Identify the reviewed snapshot](handbook/git/36-a-complete-git-change-lifecycle.md). Save the revision and the focused check that covers the behavior.
2. [Read the build and release record](handbook/automation/77-a-complete-ci-cd-automation-lifecycle.md). Find the artifact identity and the check that tested that artifact. Record the target environment and any approval that applies to it.
3. [Inspect the deployed workload](handbook/containers/89-a-complete-container-delivery-workflow.md). Match the expected artifact to what is running, then verify the user-visible behavior. Record the expected rollback target before interpreting a partial rollout.

If any identities disagree, stop at the first mismatch. Record the expected value, observed value, where you found each one, and the team that owns the transition. That gives a reviewer a specific place to start.

### Evaluate a service design

Start with [requirements and the system model](handbook/system-design/106-from-requirements-to-a-system-model.md). Use [the complete design review](handbook/system-design/117-a-complete-system-design-review.md) to check the proposed interfaces, data ownership, failure behavior, and operating responsibilities. Leave the review with a decision and the evidence that would lead you to revisit it.

### Hand off an ongoing investigation

Use the [incident response chapter](handbook/observability/127-incident-response-and-operational-coordination.md) to transfer response ownership and the [cross-layer investigation](handbook/observability/129-a-complete-cross-layer-engineering-investigation.md) to preserve the evidence. Give the incoming responder one record they can act on.

- Name the affected operation and cohort, the time window in UTC, and the latest user-visible signal.
- State what was changed, who owns any action still running, and the condition for the next mitigation or rollback.
- Record the strongest observation, where it was made, and the hypothesis it supports.
- Identify the largest remaining uncertainty and a check that would change the response. Ask the incoming owner to confirm that they have the next action.

For example, if a rollback check passed for existing sessions and failures continue in new sessions, record the two cohorts separately. Include the observed revision and probe for the successful check. Assign a new-session check with an owner and a time for the result. Continue diagnosis from that open observation.

## With an AI assistant

Give the assistant a link to the relevant chapter or the [machine-readable chapter index](https://superflyad.github.io/Developer-handbook/llms.txt). Ask for a recap before a deeper explanation, then use the chapter's example or practice section to test your understanding. The Markdown chapter remains the source of truth; an answer produced by an assistant is a reading aid.

### Ask for a counterexample you can run

Write down what you expect a command to receive or produce. Give the assistant the chapter section you used and ask for one changed input that could make your prediction fail. Keep the rest of the setup fixed.

1. Ask for the exact passage behind the proposed change and the output that would distinguish the two explanations.
2. Run the original fixture first. Check that you observed its expected result on your own tool version.
3. Change the single input, repeat the same observation, and record the outcome with the runtime and manuscript revision.
4. Check which rule the result supports. If the outcome is still ambiguous, decide what to measure before asking for an explanation.

For [the bracketed filename practice](handbook/terminal/14-safe-file-and-directory-operations.md#practice-observe-how-a-bracketed-filename-is-selected), predict which record the literal filename should return. Use the fixture's paired names to test how interpretation changes when the same characters are used as a pattern. Compare the selected file and its contents. The assistant can help articulate the prediction, and the two distinct records give you evidence for checking it.

When you need a recap before making the prediction, start here.

```text
Read this handbook chapter as your source. Summarize its central model in one
paragraph. List when to use it, when to avoid it, and one failure mode. Cite the
chapter sections and any primary references you rely on. Mark claims that may
depend on a product version or current service behavior. Tell me what the
chapter does not establish. Then give me one scenario to reason through.
```

### Check a version-sensitive claim against the running program

When a recap says an example requires a particular feature, identify the implementation version that supplies it. An application and the library it loads can have separate versions. Compare a primary reference with the actual running program.

For example, [SQLite documents `RETURNING` and the version that introduced it](https://sqlite.org/lang_returning.html). [Python exposes the running SQLite library version](https://docs.python.org/3.14/library/sqlite3.html#sqlite3.sqlite_version). Save and run this fixture with the interpreter that will run the example.

```python
import sqlite3
import sys
from contextlib import closing

print("Python", sys.version.split()[0], "SQLite", sqlite3.sqlite_version)
with closing(sqlite3.connect(":memory:")) as database:
    database.execute("CREATE TABLE reports (id TEXT PRIMARY KEY)")
    row = database.execute(
        "INSERT INTO reports VALUES (?) RETURNING id", ("r17",),
    ).fetchone()
    assert row == ("r17",)
    print("RETURNING produced", row)
```

Record the source's version condition, the version you observed, and the minimal result. The fixture verifies a local statement with an inserted row. Keep transaction timing, driver behavior, and production configuration as separate claims when they matter to the example.

Check the cited passage when an answer affects a production change, security boundary, data recovery plan, or cost decision. Follow the chapter's primary references for behavior that may have changed since publication. If the answer cannot identify supporting text, treat the claim as unverified and report the gap through the chapter's edit link.

## Choose an environment for the observation

Before running a practice, pick the smallest environment that can show the behavior you need. Write the expected observation, then check the chapter's platform, tool, and access requirements.

- **Local fixture.** Use temporary files, local processes, or synthetic data to check an input, output, state transition, or recovery decision. For example, use [minimal reproductions](handbook/observability/119-reproducing-failures-and-building-minimal-cases.md) to make a failed report validation repeatable.
- **Disposable runtime.** Use an isolated container or test cluster when the runtime supplies the behavior you need to observe. For a report worker, verify readiness and what survives a restart using [the container delivery workflow](handbook/containers/89-a-complete-container-delivery-workflow.md).
- **Managed environment.** Use an authorized sandbox when evidence depends on service configuration, identity, quotas, or failover. Check the execution target first and follow [the infrastructure delivery workflow](handbook/aws/105-infrastructure-as-code-and-a-complete-aws-delivery-lifecycle.md) to capture execution and cleanup evidence.

If the required environment is unavailable, keep the local result and state the remaining proof in concrete terms. For example, a local fixture can show how a worker handles a repeated report request. To check queue delivery in a managed environment, identify the queue and consumer configuration, then record what the actual worker receives after a timed-out attempt.

## Content workflow

Conversation and experimentation are the drafting environment. GitHub is the publication environment.

```text
Learn → Refine → Publish → Apply → Revisit
```

Raw discussion should not be copied directly into the handbook. A chapter is published only after it is coherent, technically accurate, and useful without the surrounding conversation.

## Record the edition used for a practice

Record the chapter title, practice heading, manuscript revision, and runtime or tool version when you share a result. That gives another reader the instructions you followed and the environment where you ran them.

- For a downloadable book, open the matching release in the [release list](https://github.com/superflyad/Developer-handbook/releases) and find the accompanying publication manifest. Record its `source_revision` and the release tag.
- For the web edition, record the chapter URL and the `source_revision` from the [site build metadata](https://superflyad.github.io/Developer-handbook/site-build.json). The website follows new publication runs, so record the revision when you run the practice.
- For a checkout, use `git rev-parse HEAD`. If you modified the example, keep the diff or describe the changed input alongside the revision.

When a result differs between editions, compare the practice text at those revisions first. Then compare the tool version and configuration that affect the observed behavior. Include enough of the setup and output for someone else to distinguish a manuscript change from a runtime change.

## Source of truth

Markdown in this repository is canonical. Generated PDFs, Word documents, ebooks, or websites are distribution formats and should not be edited independently.

## Take a practice to another shell

When a command differs between Bash and PowerShell, hold the intended result fixed and compare the boundary that matters. Keep the tool and shell versions with the record.

| What you need to check | Practice to run | Observation to retain |
| --- | --- | --- |
| Which program runs | [Resolve a familiar command name](handbook/foundations/05-the-shell.md#practice-identify-which-implementation-a-name-resolves-to) | The resolved type and the selected executable |
| Which path reaches the tool | [Compare a literal filename and a pattern](handbook/terminal/14-safe-file-and-directory-operations.md#practice-observe-how-a-bracketed-filename-is-selected) | The exact selected name and the returned record |
| What the program receives | [Inspect a native argument vector](handbook/terminal/18-quoting-expansion-and-redirection-in-practice.md#practice-verify-an-argument-vector-in-each-shell) | The number and contents of operands, including empty values |
| Which setting reaches the child | [Compare child environment values](handbook/foundations/10-environment-variables.md#practice-compare-child-environment-values-in-bash-and-powershell) | Whether the setting is absent, empty, or populated |
| Whether stdout preserved the record | [Check native output bytes](handbook/foundations/08-standard-input-standard-output-and-standard-error.md#practice-preserve-native-output-bytes-through-redirection) | The recorded bytes and the shell or cmdlet that wrote them |

Use the [two-shell report practice](handbook/terminal/23-building-an-efficient-command-line-workflow.md#practice-check-the-same-report-from-two-shell-entry-points) to apply the observations to a small workflow. Change one boundary at a time when moving the practice to a new runner.
