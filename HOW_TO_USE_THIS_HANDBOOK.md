# How to Use This Handbook

This handbook should be read progressively, but it is also designed for later reference.

## During initial learning

Work through chapters in order within each part. Later chapters assume the mental models established earlier. Do not rush to memorize commands before understanding the system they operate on.

For each chapter:

1. Read for the central mental model.
2. Connect it to prior chapters.
3. Complete the practice section.
4. Test the idea in real work.
5. Record questions, failures, and better examples for future revisions.

## During daily engineering work

Start with the decision you need to make. Use the linked chapters to find the relevant system boundary, then write down the observation that will tell you whether your next step worked.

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

### Recover a Git change

Start with [the working tree, index, and HEAD](handbook/git/25-the-working-tree-index-and-head.md) to locate the change. [Undoing Changes and Recovering Work](handbook/git/33-undoing-changes-and-recovering-work.md) helps you choose a recovery path based on where the change lives and whether others already depend on it. Verify the resulting diff and branch history before sharing the recovery.

### Find where a request fails

Use the [network troubleshooting workflow](handbook/networking/63-a-complete-network-troubleshooting-workflow.md) to choose where to test name resolution, connection establishment, TLS, or the application response. If you have a trace for the failing request, use [traces and causal context](handbook/observability/122-traces-profiles-and-causal-context.md) to narrow the delay or failure to a specific part of the request. Record the exact probe and where it ran so someone else can reproduce the result.

### Make a manual workflow repeatable

Use [Deciding What to Automate](handbook/automation/64-deciding-what-to-automate.md) to identify the inputs, outputs, and people who own the decision. Use [Idempotency, State, Retries, and Recovery](handbook/automation/74-idempotency-state-retries-and-recovery.md) to design for a rerun after interruption. Test a successful run, a repeated run, and a failure after one step has changed state.

### Evaluate a service design

Start with [requirements and the system model](handbook/system-design/106-from-requirements-to-a-system-model.md). Use [the complete design review](handbook/system-design/117-a-complete-system-design-review.md) to check the proposed interfaces, data ownership, failure behavior, and operating responsibilities. Leave the review with a decision and the evidence that would lead you to revisit it.

## With an AI assistant

Give the assistant a link to the relevant chapter or the [machine-readable chapter index](https://superflyad.github.io/Developer-handbook/llms.txt). Ask for a recap before a deeper explanation, then use the chapter's example or practice section to test your understanding. The Markdown chapter remains the source of truth; an answer produced by an assistant is a reading aid.

For example:

```text
Read this handbook chapter as your source. Summarize its central model in one
paragraph. List when to use it, when to avoid it, and one failure mode. Cite the
chapter sections and any primary references you rely on. Mark claims that may
depend on a product version or current service behavior. Tell me what the
chapter does not establish. Then give me one scenario to reason through.
```

Check the cited passage when an answer affects a production change, security boundary, data recovery plan, or cost decision. Follow the chapter's primary references for behavior that may have changed since publication. If the answer cannot identify supporting text, treat the claim as unverified and report the gap through the chapter's edit link.

## Content workflow

Conversation and experimentation are the drafting environment. GitHub is the publication environment.

```text
Learn → Refine → Publish → Apply → Revisit
```

Raw discussion should not be copied directly into the handbook. A chapter is published only after it is coherent, technically accurate, and useful without the surrounding conversation.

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
