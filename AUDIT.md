# Handbook Audit

The first edition has 129 chapters. This audit checks technical claims, examples, and editorial quality against primary evidence. A chapter's References section makes sources discoverable; it does not certify the whole chapter.

## Review method

For each chapter:

1. Read the complete chapter and identify consequential, platform-dependent, and version-sensitive claims.
2. Check those claims against standards, official manuals, vendor documentation, source code, or a reproducible observation. Link evidence near the claim it supports.
3. Run commands or inspect output in the stated environment when practical. Record the environment and any example that could not be run.
4. Check whether the central model, its limits, and the Engineering Review agree. Remove repetition and unsupported certainty. Apply the [Editorial Guide](EDITORIAL_GUIDE.md), including its prohibition on em dashes.
5. Review the rendered website and publication build for changes that affect navigation, code blocks, tables, or references.
6. In the pull request, list the claims checked, sources used, examples tested, and unresolved questions. Mark the scope of review precisely. A spot check is not a full chapter review.

## Evidence for cross-platform developer practice

The v1.8.0 review uses small fixtures to show what Bash, PowerShell, and Python actually do with the same input. A reader can begin with command selection, path handling, or byte preservation, then apply the observations in a two-shell report check.

| Scope | Reviewed practices | Evidence and limits |
| --- | --- | --- |
| Commands, streams, and arguments | [child environment values](https://github.com/superflyad/Developer-handbook/pull/301), [native output bytes](https://github.com/superflyad/Developer-handbook/pull/302), [native status](https://github.com/superflyad/Developer-handbook/pull/303), [stream attachment](https://github.com/superflyad/Developer-handbook/pull/305), [command resolution](https://github.com/superflyad/Developer-handbook/pull/309), [argument vectors](https://github.com/superflyad/Developer-handbook/pull/310), and [structured records at a native pipe](https://github.com/superflyad/Developer-handbook/pull/314). | Checked the empty argument, empty environment value, stored exit status, resolved implementation, and decoded record. Direct redirection preserved four exact bytes. PowerShell's object pipeline altered those bytes on both runners. The terminal check measures each stream separately. |
| Names, contents, and filesystem state | [path grammar](https://github.com/superflyad/Developer-handbook/pull/304), [bracketed filenames](https://github.com/superflyad/Developer-handbook/pull/306), [CSV header encoding](https://github.com/superflyad/Developer-handbook/pull/307), [search case and no match](https://github.com/superflyad/Developer-handbook/pull/308), [read-only mode](https://github.com/superflyad/Developer-handbook/pull/313), [buffer visibility](https://github.com/superflyad/Developer-handbook/pull/315), [directory ancestry](https://github.com/superflyad/Developer-handbook/pull/316), [hidden entries](https://github.com/superflyad/Developer-handbook/pull/317), [equal metadata and different bytes](https://github.com/superflyad/Developer-handbook/pull/318), and [case behavior](https://github.com/superflyad/Developer-handbook/pull/320). | Used matching and literal names, measured data in temporary directories, and observed the hidden-file selection separately in each shell. The case probe observed one file on the Windows runner and two on Linux. These observations characterize the tested directories. The flush example observes visibility to another read and leaves crash behavior outside its scope. |
| Process state and script setup | [child termination](https://github.com/superflyad/Developer-handbook/pull/311), [shell startup](https://github.com/superflyad/Developer-handbook/pull/312), [interpreter and package scope](https://github.com/superflyad/Developer-handbook/pull/319), [parent and child identity](https://github.com/superflyad/Developer-handbook/pull/323), and [script line endings](https://github.com/superflyad/Developer-handbook/pull/324). | Python observed a positive exit status on Windows and a signal-derived result on Linux. Both virtual environments located their bundled pip below their own prefix. Linux Bash exited 2 on the CRLF fixture, while Git Bash on Windows accepted the same bytes and printed the expected record. |
| Carry the evidence into work | [cross-platform reproduction record](https://github.com/superflyad/Developer-handbook/pull/321), [two-shell report check](https://github.com/superflyad/Developer-handbook/pull/322), and [reader route](https://github.com/superflyad/Developer-handbook/pull/325). | Both shell entry points produced the same expected report bytes in fresh directories on each runner. The route links to the five prerequisite observations and the report exercise. |

The [hosted Linux validation](https://github.com/superflyad/Developer-handbook/actions/runs/52945494898/job/163921951602) ran all 23 executable practices using CPython 3.14.4, GNU Bash 5.3.9, and PowerShell 7.6.11. The Windows run used CPython 3.14.4, Git Bash 5.2.37, and PowerShell 7.7.0. The code-block hashes matched between runs. The terminal fixture uses an empty input pipe so attachment can be compared across platforms. The Windows CRT reported its `NUL` handle as a terminal during an exploratory check. Other filesystem layouts, shells, and macOS remain outside this runtime evidence.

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
