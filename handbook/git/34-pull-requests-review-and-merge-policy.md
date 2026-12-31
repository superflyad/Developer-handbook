# Chapter 34: Pull Requests, Review, and Merge Policy

Git can exchange commits without a hosting service. A pull request (PR) adds a collaboration layer: it proposes integrating one branch into another, exposes a diff for review, and often gates the integration on checks and approvals. The branch and commits are Git; the PR, discussion, and policy are hosting-platform features.

The central idea is:

> A pull request is a decision record around a proposed change, not a certificate that the code is correct.

## 1. The review unit is a coherent change

A reviewable branch has one purpose, a clear base, and enough context for another engineer to evaluate the result. A small PR is not automatically good: splitting a behavior change from its necessary tests may make both harder to judge. Conversely, combining unrelated refactoring, a new feature, and a dependency upgrade makes risk hard to isolate.

Prepare a PR by inspecting the same comparisons a reviewer will see:

```bash
git status --short
git fetch origin
git log --oneline origin/main..HEAD
git diff --stat origin/main...HEAD
git diff origin/main...HEAD
```

These commands assume `origin/main` exists. Fetch updates your local remote-tracking ref; it does not merge it into your branch. The three-dot diff shows changes from the merge base to your branch tip. If the base branch has advanced, the final integration result may differ, so test against an up-to-date base according to team policy.

Before opening review, state the problem, design decision, test evidence, user-visible effects, and any known limitations. A draft PR communicates that the change is visible but not yet ready to merge. Do not place secrets or private data in a draft; publication to a hosted service is still publication.

## 2. Review is a conversation with evidence

Reviewers should ask whether the change solves the stated problem, preserves invariants, handles failure cases, and fits the system. They can inspect code, tests, docs, and the commit graph. Authors should answer substantive comments with reasoning or a change, not merely mark them resolved. When updating the branch, re-read the final diff: feedback fixes can create new interactions.

Automation is complementary evidence. A green CI check means the configured checks passed for a particular commit or merge candidate; it does not prove the requirements were right, the tests were sufficient, or the eventual merged tree is identical. A red check needs investigation, not a reflexive rerun. If a required check was run against an old SHA, verify that it covers the current candidate before merging.

## 3. Branch protection makes policy executable

Hosting services can restrict direct pushes and require reviews, status checks, or other conditions before integration. Exact settings vary by repository and administrator. Protection reduces accidental bypasses; it does not replace engineering judgment or incident procedures. The team should know who can approve, whether authors may self-merge, how stale approvals are handled, and what to do when an urgent fix cannot wait.

A local branch can still be created and committed without any PR. Git does not enforce a hosted branch's review policy in your personal clone; the remote host enforces it when accepting or integrating changes. Never infer that “I could commit locally” means “I may push to protected `main`.”

## 4. Merge policy changes the graph

The three common GitHub PR integration methods leave different histories:

| Method | Result on base branch | Useful when |
| --- | --- | --- |
| Merge commit | Individual branch commits plus a two-parent integration commit | Branch ancestry and separate commits matter |
| Squash merge | One new commit representing the PR's combined change | The PR is one logical unit with intermediate fixups |
| Rebase merge | Replayed commits in a linear sequence | Individual commits are meaningful and linear history is desired |

Hosting implementations and repository settings determine the exact buttons and allowed methods. A squash or rebase merge ordinarily creates new commit IDs on the base. The topic branch's old commits may remain visible in the PR but are not the same objects as the integrated commits. A merge commit preserves the branch commits and records the integration point. None of these methods replaces tests on the integrated state.

Choose intentionally. If each commit is bisectable and tells a meaningful story, preserving them can help future investigation. If most are review fixups, one squash commit often makes the base history clearer. A merge commit is valuable when the branch line itself explains the project history. Do not impose a universal “clean history” rule without considering traceability and rollback.

## 5. This handbook's publication workflow

The repository's [architecture](../../ARCHITECTURE.md) describes its normal path as:

```text
Discuss → Approve → Branch → Commit → Draft PR → Review → Squash merge
```

Use the branch and commit conventions in the architecture guide. The [documentation workflow](../../.github/workflows/docs.yml) validates the Markdown and builds both the searchable website and the downloads for PRs and pushes to `main`. On GitHub, the `pull_request` event lets the default checkout test a temporary merge of the PR head and base. The squash commit that lands on `main` has its own ID, and the push starts a new run for that commit.

The hosted `main` rules require a squash merge, resolved review conversations, an up-to-date branch, and passing Markdown, website, and publication checks. Check the active rules when you work on the repository because administrators can change them independently of the workflow files.

## 6. A review-ready handoff

A concise PR description can answer:

1. What problem and scope does this change address?
2. What changed, and what did not?
3. Which tests or checks ran, and at which revision?
4. Which risks, migrations, or compatibility concerns remain?
5. What should a reviewer focus on?

After approval, check for new base-branch movement and rerun relevant checks as policy requires. Merge using the selected method, verify the resulting base commit and checks, then retire the topic branch only when no one still depends on it. A merged PR is the start of operational observation, not the end of responsibility.

## Common Misconceptions

- “A PR is a Git object.” It is hosting metadata around Git branches and commits.
- “Green checks mean the change is safe.” They mean specified automation passed for a particular candidate.
- “Squash merge preserves my branch commit IDs.” It creates a new combined commit on the base.
- “Branch protection prevents all mistakes.” It enforces selected gates, not product correctness.

## Core Computer Science Concept

Review and CI are **independent validation signals** around a state transition. Each checks a limited predicate; integration is safe only relative to the assumptions those predicates cover. The reviewed diff, checked SHA, and merged tree must be related explicitly rather than treated as interchangeable.

## Engineering Connections

- Release notes and incident analysis need a traceable reason for a change, not only a patch.
- Required checks encode a minimum quality bar and expose reproducibility failures.
- Security review should consider who can approve and who can bypass branch rules.
- Small, coherent changes reduce the blast radius of rollback.

## From the Field

A PR passes all checks, then the base branch receives a database migration. The PR is merged without retesting the combined tree and fails at startup. Neither the original reviewer nor CI necessarily saw that exact integration state. The remedy is a policy that validates the current merge candidate and keeps the final diff visible.

## Engineering Review

### What problem does this solve?

It creates a visible, reviewable path from a branch's proposed change to an integrated base-branch state.

### Why was it designed this way?

Git records and exchanges history; hosting services add human discussion and enforceable integration gates around that history.

### When should I use it?

Use a PR for shared repository changes that need review, checks, or an auditable integration decision.

### When should I avoid it?

Do not treat PR approval as proof of correctness or use a giant PR to hide unrelated changes under one approval.

### How does this make me a better engineer?

It improves change framing, risk communication, evidence-based review, and awareness of what was actually tested.

### How does this reduce waste?

Coherent review units find issues before integration and make later investigation and rollback faster.

## Handbook Principle #34

> Review the proposed state, verify the checked state, and know which state your merge actually publishes.

## Practical Observation

Use an authenticated GitHub CLI to inspect [the handbook's filesystem lab PR](https://github.com/superflyad/Developer-handbook/pull/49) and the active rules. These queries only read repository data.

```bash
gh ruleset check main -R superflyad/Developer-handbook
gh pr view 49 -R superflyad/Developer-handbook --json baseRefName,headRefOid,mergeCommit,url
gh pr checks 49 -R superflyad/Developer-handbook --required
```

The PR's `headRefOid` and `mergeCommit.oid` differ. The first identifies the last topic-branch tip and the second identifies the squash commit on `main`. Follow a check link to identify the workflow that validated the PR, then find the run for the squash commit in the repository's Actions history. Identify which run was connected to the proposed change and which was connected to the published branch state.

While the PR's website preview is available, inspect the `source_revision` in its `site-build.json`. It identifies the temporary merge commit actually checked out by the PR job. Keep that revision with the check result when you need to compare what CI built with what eventually landed.

### Practice: carry one behavior from the diff to a caller

A pull request changes how a configuration helper selects a retry limit. The new fixture shows zero remaining zero and a missing value using the default. Before approving the caller's behavior, trace where the returned limit controls retries.

| Question | Evidence to inspect |
| --- | --- |
| Which value changed? | The failing zero case before the fix and the same test passing for the exact reviewed snapshot |
| What does that value control? | A caller that attempts the operation once, then permits up to the selected number of additional attempts |
| What else could change? | Omitted and positive limits, validation of the supported input types, and any caller that treats zero as an unset sentinel |
| How can another reviewer repeat it? | The fixture, runtime, revision, and focused check command in the review record |

The helper's test can pass while a caller still interprets zero as unset. Rehearse the failing downstream case by giving the caller an operation that fails on its initial attempt. A review comment can ask for the check directly. “The helper fixture preserves zero. Please show that this caller attempts the operation once and records no retries with an explicit zero limit.”

Follow [automation testing](../automation/73-testing-linting-and-type-checking-automation.md) to choose the smallest caller-level check for that behavior. If other callers depend on the old interpretation, describe their compatibility needs before deciding how widely to apply the change.

## Looking Ahead

Review often overlaps with another task. Chapter 35 shows how to keep parallel working states separate without turning a stash into a long-term storage system.

### Practice: review the supported branch on its own terms

A retry-limit fix passed on main. Someone asks whether it is safe to backport. The supported branch has a default of two, while main defaults to three. Carry the original defect into the backport and identify which branch-specific behavior must remain.

| Review question | Evidence for this change |
| --- | --- |
| Does it contain the intended correction? | The original and backported revisions, plus a diff that shows explicit zero remains zero |
| Does the maintained contract survive? | A focused check on the backport that also verifies the default of two |
| Did conflict resolution add scope? | A walkthrough of any manual changes, with behavior checked against that branch's dependencies and files |
| What can the release owner expect? | A note identifying the supported release, its expected behavior, and a fallback that preserves the same configuration |

Run the [backport fixture](32-rebasing-cherry-picking-and-history-rewriting.md#practice-verify-the-backported-behavior-on-its-own-branch). Preserve the main review evidence for context and attach a fresh result for the revision that will ship from the maintained branch.

## References

- [GitHub: Pull request merges](https://docs.github.com/en/pull-requests/reference/pull-request-merges)
- [GitHub: About pull request reviews](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews)
- [GitHub: About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
- [GitHub Actions: How the merge branch affects your workflow](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#how-the-merge-branch-affects-your-workflow)
- [GitHub CLI: Inspect active rules](https://cli.github.com/manual/gh_ruleset_check)
