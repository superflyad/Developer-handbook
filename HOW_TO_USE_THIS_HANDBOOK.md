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
