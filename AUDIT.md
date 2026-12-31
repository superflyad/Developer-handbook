# Handbook Audit

The first edition has 129 chapters. This audit checks technical claims, examples, and editorial quality against primary evidence. A chapter's References section makes sources discoverable; it does not certify the whole chapter.

## Evidence for day-to-day software delivery

The v1.7.0 review follows a small retry-limit change from an incoming report through reproduction, review, data compatibility, rollout, and recovery. The related exercises use local, disposable fixtures or explicitly defined review scenarios. Apply their decision rules to a real service only after establishing that service's contract and runtime evidence.

| Scope | Reviewed practices | Evidence and limits |
| --- | --- | --- |
| Find and reproduce the change | [first-change brief](https://github.com/superflyad/Developer-handbook/pull/270), [history search](https://github.com/superflyad/Developer-handbook/pull/279), [compare review rounds](https://github.com/superflyad/Developer-handbook/pull/285), [daily change route](https://github.com/superflyad/Developer-handbook/pull/287), and [sanitize fixture identities](https://github.com/superflyad/Developer-handbook/pull/298). | Disposable Git histories reproduced changed-line and occurrence-count queries and the patch comparison. The synthetic log fixture kept identity relationships through substitution. The reader route links the six steps in the same worked change. |
| Test the behavior and the caller | [failing baseline](https://github.com/superflyad/Developer-handbook/pull/268), [caller review](https://github.com/superflyad/Developer-handbook/pull/269), [repeatable check](https://github.com/superflyad/Developer-handbook/pull/274), [benchmark preconditions](https://github.com/superflyad/Developer-handbook/pull/284), [constraint parity](https://github.com/superflyad/Developer-handbook/pull/288), and [import and command effects](https://github.com/superflyad/Developer-handbook/pull/289). | The intended regression failed before the correction and passed with its neighboring cases afterward. Repeated the check from two directories, compared equivalent data before timing it, enforced a database relationship per connection, and checked that only the command path wrote the file. Synthetic timings characterize the fixture. |
| Change data and contracts | [mixed readers](https://github.com/superflyad/Developer-handbook/pull/272), [migration end condition](https://github.com/superflyad/Developer-handbook/pull/275), [migration failure](https://github.com/superflyad/Developer-handbook/pull/277), [partial update](https://github.com/superflyad/Developer-handbook/pull/278), [additive projection](https://github.com/superflyad/Developer-handbook/pull/280), and [restore evidence](https://github.com/superflyad/Developer-handbook/pull/297). | Tested old and new readers on persisted zero, distinguished omitted, null, and zero settings, and observed both the old projection and rollback after a failed SQLite migration. A structurally valid restore still omitted the fixture's later write. The local tests exercise these schema and recovery mechanisms with synthetic state. |
| Verify delivery and operation | [effective rollout probe](https://github.com/superflyad/Developer-handbook/pull/273), [canary denominators](https://github.com/superflyad/Developer-handbook/pull/281), [skipped job evidence](https://github.com/superflyad/Developer-handbook/pull/282), [verifiable change note](https://github.com/superflyad/Developer-handbook/pull/283), [pending and active work](https://github.com/superflyad/Developer-handbook/pull/290), [startup configuration](https://github.com/superflyad/Developer-handbook/pull/291), [retry hint and deadline](https://github.com/superflyad/Developer-handbook/pull/293), and [latency denominators](https://github.com/superflyad/Developer-handbook/pull/295). | Walked the release and review records, including a missing canary observation. Exercised worker cancellation, startup state, and HTTP retry hints. Compared success-only latency alongside timed-out work. The HTTP listener was local and the delay decisions used a synthetic budget. |
| Backport, revert, and close out | [constrained handoff](https://github.com/superflyad/Developer-handbook/pull/271), [source revert and stored data](https://github.com/superflyad/Developer-handbook/pull/286), [fallback cohorts](https://github.com/superflyad/Developer-handbook/pull/292), [maintenance backport](https://github.com/superflyad/Developer-handbook/pull/294), [review the backport](https://github.com/superflyad/Developer-handbook/pull/296), and [adoption scope](https://github.com/superflyad/Developer-handbook/pull/299). | A real Git revert left external fixture data unchanged. A cherry-pick preserved the maintenance branch's older default. Cohort and rollout exercises distinguished incompatible records, cohorts with no data, and adoption still to be verified. |

The [hosted Linux validation](https://github.com/superflyad/Developer-handbook/actions/runs/52941402840/job/163908279696) recorded execution fingerprints for twenty exact manuscript fixtures. The same twenty ran with Windows CPython 3.14.4, SQLite 3.50.4, and Git 2.53.0.windows.2. The numbered links added to the rollout and handoff exercises use explicit section IDs. The review checked their destinations in the site and Pandoc-generated book formats after the original publication check exposed a renderer difference.

## Review method

For each chapter:

1. Read the complete chapter and identify consequential, platform-dependent, and version-sensitive claims.
2. Check those claims against standards, official manuals, vendor documentation, source code, or a reproducible observation. Link evidence near the claim it supports.
3. Run commands or inspect output in the stated environment when practical. Record the environment and any example that could not be run.
4. Check whether the central model, its limits, and the Engineering Review agree. Remove repetition and unsupported certainty. Apply the [Editorial Guide](EDITORIAL_GUIDE.md), including its prohibition on em dashes.
5. Review the rendered website and publication build for changes that affect navigation, code blocks, tables, or references.
6. In the pull request, list the claims checked, sources used, examples tested, and unresolved questions. Mark the scope of review precisely. A spot check is not a full chapter review.

## Second edition release plan

Start the second edition from handbook revision `74a4079`. Plan for roughly 300 substantive handbook commits across the intermediate releases, with an initial minimum of 50. Count the merged changes in the final tag's ancestry. A qualifying change gives a reader a better explanation, a verified example, a new workflow, or a more usable publication surface. Incidental dependency updates and release bookkeeping stay outside the count.

| Target | Reader-facing scope | Planned changes |
| --- | --- | ---: |
| v1.1.0 | Unix foundations, terminal practice, and safer filesystem operations | 45 |
| v1.2.0 | Git workflows and operating-system investigations | 50 |
| v1.3.0 | Network diagnostics and reliable automation | 50 |
| v1.4.0 | Container delivery and AWS operations | 50 |
| v1.5.0 | System design and production observability | 50 |
| v1.6.0 | Learning paths, cross-chapter exercises, and the Engineering Patterns appendix | 35 |
| v2.0.0-rc.1 | Integrated second edition for review across web and downloadable formats | 15 |
| v2.0.0 | Final corrections, publication verification, and updated citation metadata | 5 |

The counts guide planning. Assign commits once the work has a distinct reader-facing outcome.

### How readers will use the second edition

- Keep a progressive route through the ten parts. Open each part with the decisions a reader will be able to make and the prerequisites needed to practice them.
- Add entry points for work in progress, such as recovering a Git change, diagnosing a failed request, making a deployment repeatable, or responding to an incident. Link each path to the canonical chapters and show what evidence tells the reader where to go next.
- Build practice around a prediction, a safe setup, a deliberate change or failure, and a checkable result. Include recovery or cleanup where the exercise changes state. Use cross-layer exercises to test whether a model transfers across tools or environments.
- Use the audit to track both accuracy and coverage gaps. Add new material where a reader needs a missing concept, a comparison that changes a decision, or a workflow for combining existing concepts. Give the addition a canonical home and link back to the earlier material it depends on.

Each release is a usable checkpoint. Close its chapter and publication checks before tagging it, then verify the release page, the five downloadable formats, and the manifest and checksums against the tagged source. Record implementation differences and examples that could only be checked by reference. The release candidate adds an end-to-end review of navigation, accessibility, agent-assisted study, and representative exercises.

The main branch uses squash merging. Keep each qualifying change in its own pull request so its substantive commit reaches the release ancestry. Use the [changelog](CHANGELOG.md) for reader-facing changes and this audit for evidence coverage.

### Provenance of the first edition

The `v1.0.0` release was built from the tagged commit `2366046`. Its public manifest records `1677460`, the revision from which GitHub Actions was dispatched. These revisions contain the same canonical manuscript files. Future release jobs pass the checked-out tag revision and date directly to the build and verify both values in the manifest before uploading. See the [first edition workflow run](https://github.com/superflyad/Developer-handbook/actions/runs/41322816340).

## Coverage

| Part | Chapters | Audit queue |
| --- | --- | --- |
| Foundations | 1–11 | Chapters 1–3 had initial scoped source work in PRs #17 and #18. Chapters 4–6 received a scoped source pass in PR #21, Chapters 7–9 in PR #22, and Chapters 10–11 in PR #23. A complete claim-by-claim review of Part I remains open. |
| Unix environment | 12–23 | Scoped reviews of Chapters 12–23 have merged under [issue #19](https://github.com/superflyad/Developer-handbook/issues/19). See the evidence table below for verified examples and platform limits. |
| Git | 24–36 | Scoped source checks and exercise results are recorded below. |
| Operating systems | 37–49 | Scoped source checks and exercise results are recorded below, including which operating systems were used. |
| Networking | 50–63 | Chapter 55 had initial scoped source work in PR #17. The part remains queued for a complete review. |
| Automation | 64–77 | Queued. |
| Containers | 78–89 | Queued. |
| AWS | 90–105 | Chapter 97 had initial scoped source work in PR #17. The part remains queued for a complete review. |
| System design | 106–117 | Queued. |
| Observability | 118–129 | Queued. |

The audit is complete only when every chapter has a recorded review scope, evidence for consequential claims, verified or explicitly qualified examples, and no unresolved high-impact accuracy issue. The appendix, introduction, roadmap, and cross-chapter consistency also need a final pass. Existing citations alone do not satisfy this criterion.

### Evidence for the Unix environment review

| Chapters | Scope | Verified examples |
| --- | --- | --- |
| 12–13 | Command grammar and path resolution in [PR #24](https://github.com/superflyad/Developer-handbook/pull/24). | POSIX utility conventions, path resolution, and Bash versus Zsh expansion were reviewed against primary sources. |
| 14–16 | [Safe file replacement](https://github.com/superflyad/Developer-handbook/pull/32), [file discovery](https://github.com/superflyad/Developer-handbook/pull/34), and [text search](https://github.com/superflyad/Developer-handbook/pull/35). | Git Bash exercised staged publication and recovery, pruning and pathname handoff, and match, no-match, and input-error statuses. POSIX filesystem and BSD-specific behavior were reviewed by reference. |
| 17–18 | [Text representation and validation](https://github.com/superflyad/Developer-handbook/pull/36) and [shell expansion and redirection](https://github.com/superflyad/Developer-handbook/pull/37). | Git Bash exercised malformed records, argument counts, descriptor routing, and clobber behavior. Python's CSV reader preserved the quoted delimiter in the comparison fixture. |
| 19–21 | [Job identity and status](https://github.com/superflyad/Developer-handbook/pull/38), [directory permissions](https://github.com/superflyad/Developer-handbook/pull/39), and [package provenance](https://github.com/superflyad/Developer-handbook/pull/40). | Git Bash retained child completion and PID-directed signal status. Ubuntu CI reproduced read versus search permissions. WinGet listed the installed package and its candidate update. The native interactive job-control example and package commands for APT, DNF, and Homebrew were reviewed by reference. |
| 22–23 | [Inherited environment and shell startup](https://github.com/superflyad/Developer-handbook/pull/41), and [the Part II capstone](https://github.com/superflyad/Developer-handbook/pull/42). | Git Bash reproduced the separate startup modes, stable `PATH` changes, and report publication. Malformed input, a missing root, and a count mismatch each preserved the prior report. |

### Evidence for the Git and operating-systems review

| Chapters | Scope | Verified examples and limits |
| --- | --- | --- |
| 24–28 | [Object identity](https://github.com/superflyad/Developer-handbook/pull/64), local comparisons, path-selected commits, bisection, and [normalization](https://github.com/superflyad/Developer-handbook/pull/68). | Git Bash on Windows reproduced shared blob identity, the different staged and unstaged comparisons, path-selected commits, bisection and reset to the starting checkout, and LF normalization in the index. |
| 29–33 | [Named refs](https://github.com/superflyad/Developer-handbook/pull/69), remote tracking, merge stages, replay, and [recovery](https://github.com/superflyad/Developer-handbook/pull/74). | Disposable Git Bash repositories showed a detached commit retained by a ref, fetch without a working-tree change, conflict stages including a missing stage, new commit IDs after rebase, and separate ancestry after reset and revert. |
| 34–36 | [Hosted review evidence](https://github.com/superflyad/Developer-handbook/pull/75), linked worktrees, and [the Git capstone](https://github.com/superflyad/Developer-handbook/pull/77). | GitHub CLI and the downloaded website preview identified three distinct revisions for a PR's head, checked preview, and squash commit. Git Bash verified per-worktree indexes and shared refs, then compared the capstone's candidate, published tree, and revert. |
| 37–40 | [Open file offsets](https://github.com/superflyad/Developer-handbook/pull/78), path-to-storage mapping, link replacement, and [metadata preservation](https://github.com/superflyad/Developer-handbook/pull/81). | Windows CPython and PowerShell reproduced shared descriptor offsets, a path's NTFS volume and backing disk, native link replacement, and a copy that preserved primary bytes but omitted a named stream. Linux and macOS command behavior was reviewed by reference. |
| 41–44 | [Sparse allocation](https://github.com/superflyad/Developer-handbook/pull/82), launch context, CPU timing, and [process memory](https://github.com/superflyad/Developer-handbook/pull/87). | Ubuntu CI and Windows reproduced a 1 MiB logical file with smaller allocated ranges. Windows also reproduced a failed launch versus nonzero child exit, elapsed versus CPU time, and separate virtual-size and working-set changes for one process. Linux memory-counter behavior was reviewed by reference. |
| 45–49 | [Pipe framing and EOF](https://github.com/superflyad/Developer-handbook/pull/88), service state, boot records, inherited ACLs, and [the investigation capstone](https://github.com/superflyad/Developer-handbook/pull/92). | Windows verified EOF after the last writer closed, looked up a service's host process, correlated boot records, inspected inherited ACL entries, and reproduced a path error by varying only the child's working directory. The observed service process's start time was unavailable. Linux and macOS service and boot guidance was reviewed by reference. |

The [Git roadmap](https://github.com/superflyad/Developer-handbook/pull/71) and [operating-systems roadmap](https://github.com/superflyad/Developer-handbook/pull/85) were rebuilt as website pages and their exercise links checked against the generated chapters.

## Delivery review after the content audit

Once the source review is complete, evaluate the handbook as both a reading experience and a source for agent-assisted learning:

- A reader should find the right chapter, understand its central model, and see its limits without reading an agent-specific version.
- An assistant should retrieve the canonical chapter, cite the relevant section, preserve qualifications, and distinguish the handbook's guidance from current external documentation.
- The generated [chapter index](https://superflyad.github.io/Developer-handbook/llms.txt) and [agent evaluation set](AGENT_EVALUATION.md) are starting points. Record fresh-session results and holdout scenarios as described in [issue #20](https://github.com/superflyad/Developer-handbook/issues/20) before making a general performance claim.
- Check the live website and downloadable formats against the same source revision, including search, chapter navigation, anchors, code blocks, and accessibility.
