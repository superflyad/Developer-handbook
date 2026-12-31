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

## Evidence for learning paths and cross-chapter practice

The v1.6.0 changes add routes for working developers, exercises that carry evidence across chapters, and a practice for each of the eleven Engineering Patterns. The local fixtures reproduce the described decisions and observable outcomes. Examples involving a shared production surface still need verification in that surface.

| Scope | Changes reviewed | Evidence |
| --- | --- | --- |
| Reader entry points and transfer | [repeat a practice](https://github.com/superflyad/Developer-handbook/pull/238), [follow a deployment](https://github.com/superflyad/Developer-handbook/pull/239), [hand off an investigation](https://github.com/superflyad/Developer-handbook/pull/240), [choose a cross-part route](https://github.com/superflyad/Developer-handbook/pull/241), [choose a practice environment](https://github.com/superflyad/Developer-handbook/pull/255), [identify the edition](https://github.com/superflyad/Developer-handbook/pull/257), [rehearse a report change](https://github.com/superflyad/Developer-handbook/pull/258), [enter from either home page](https://github.com/superflyad/Developer-handbook/pull/262), and [check a version-sensitive claim](https://github.com/superflyad/Developer-handbook/pull/264). | Checked the chapter and practice destinations in the rendered site. Moved the cross-part route into the downloadable reader guide after inspecting the first publication preview. Verified the SQLite example with the library loaded by the interpreter. |
| Engineering Patterns | [publication review](https://github.com/superflyad/Developer-handbook/pull/232), [consumer compatibility](https://github.com/superflyad/Developer-handbook/pull/237), [dry-run policy](https://github.com/superflyad/Developer-handbook/pull/244), [helper timeout](https://github.com/superflyad/Developer-handbook/pull/245), [default provenance](https://github.com/superflyad/Developer-handbook/pull/246), [read-only connection](https://github.com/superflyad/Developer-handbook/pull/247), [accepted request boundaries](https://github.com/superflyad/Developer-handbook/pull/251), [ownership transfer](https://github.com/superflyad/Developer-handbook/pull/252), [automation payback](https://github.com/superflyad/Developer-handbook/pull/253), [retry scope](https://github.com/superflyad/Developer-handbook/pull/259), [filename records](https://github.com/superflyad/Developer-handbook/pull/265), and [module origin](https://github.com/superflyad/Developer-handbook/pull/266). | Reproduced the local Python, file, subprocess, and SQLite behavior. Walked the publication and acceptance decisions as tabletop exercises. Recomputed the automation cost for both exception rates. |
| Local and network boundaries | [launch directory](https://github.com/superflyad/Developer-handbook/pull/233), [HTTP authority](https://github.com/superflyad/Developer-handbook/pull/234), [staged Git snapshot](https://github.com/superflyad/Developer-handbook/pull/235), [path replacement](https://github.com/superflyad/Developer-handbook/pull/242), and [producer completion](https://github.com/superflyad/Developer-handbook/pull/243). | Verified the resolved configuration input, two outcomes over a single loopback TCP connection, the difference between the working checkout and staged files, the identity of linked paths, and the distinction between parseable data and a successful process. The HTTP fixture omits DNS, TLS, and intermediary routing. |
| Delivery and recovery | [validated report publication](https://github.com/superflyad/Developer-handbook/pull/236), [Terraform plan outcomes](https://github.com/superflyad/Developer-handbook/pull/249), [packaged data](https://github.com/superflyad/Developer-handbook/pull/250), [queue drain](https://github.com/superflyad/Developer-handbook/pull/254), [build-stage test dependency](https://github.com/superflyad/Developer-handbook/pull/256), and [negative test control](https://github.com/superflyad/Developer-handbook/pull/261). | Exercised success and failure paths with temporary files, a local Terraform backend, clean wheel installation, a local queue, and Linux Buildx. The Terraform fixture used the built-in resource without provisioning cloud infrastructure. The subprocess and report exercises observe the described local boundary. |
| Operational evidence | [async request attribution](https://github.com/superflyad/Developer-handbook/pull/248), [event and attempt evidence](https://github.com/superflyad/Developer-handbook/pull/260), and [cohort-level action verification](https://github.com/superflyad/Developer-handbook/pull/263). | Controlled the request schedule to observe shared and task-local state. Verified counts for duplicate and ambiguous delivery records. Checked the table's cohort and aggregate arithmetic and kept acceptance scoped to the observed window. |

The hosted Linux runs record the execution fingerprints for [the first eleven exact Python fixtures](https://github.com/superflyad/Developer-handbook/actions/runs/52932648931/job/163878996283), [six delivery and cross-chapter fixtures](https://github.com/superflyad/Developer-handbook/actions/runs/52933843087/job/163882970574), and [the final six learning fixtures](https://github.com/superflyad/Developer-handbook/actions/runs/52935968734/job/163890102823). Twenty-two fixtures also ran with native Windows CPython 3.14.4. Buildx 0.39.1 ran on the hosted Linux Docker environment. Terraform 1.17.3 ran on Linux and Windows using the matching official distribution checksums. Reading and navigation evidence covers the named examples and publication paths. The chapter-by-chapter audit elsewhere in this file records the scope of broader reviews.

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
