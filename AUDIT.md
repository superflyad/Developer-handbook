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

| Target | Reader-facing scope | Approximate changes |
| --- | --- | ---: |
| v1.1.0 | Unix foundations, terminal practice, and safer filesystem operations | 31 |
| v1.2.0 | Git workflows and operating-system investigations | 29 |
| v1.3.0 | Network diagnostics and reliable automation | 29 |
| v1.4.0 | Container delivery and AWS operations | 50 |
| v1.5.0 | System design and production observability | 50 |
| v1.6.0 | Learning paths, cross-chapter exercises, and the Engineering Patterns appendix | 35 |
| v1.7.0 | Day-to-day software delivery from an unfamiliar repository through tests, review, migration, rollout, and handoff | 31 |
| v1.8.0 | Cross-platform practice and review coverage, with emphasis on the early fundamentals and transfer across tools | 25 |
| v2.0.0-rc.1 | Integrated second edition for review across web and downloadable formats | 15 |
| v2.0.0 | Final corrections, publication verification, and updated citation metadata | 5 |

The estimates reflect the size of the early release queues and the work needed to reach roughly 300 qualifying changes. Assign a commit when it has a distinct reader-facing outcome. Recount the qualifying changes from the final Git history.

### How readers will use the second edition

- Keep a progressive route through the ten parts. Open each part with the decisions a reader will be able to make and the prerequisites needed to practice them.
- Add entry points for work in progress, such as recovering a Git change, diagnosing a failed request, making a deployment repeatable, or responding to an incident. Link each path to the canonical chapters and show what evidence tells the reader where to go next.
- Build practice around a prediction, a safe setup, a deliberate change or failure, and a checkable result. Include recovery or cleanup where the exercise changes state. Use cross-layer exercises to test whether a model transfers across tools or environments.
- Use the audit to track both accuracy and coverage gaps. Add new material where a reader needs a missing concept, a comparison that changes a decision, or a workflow for combining existing concepts. Give the addition a canonical home and link back to the earlier material it depends on.

Each release is a usable checkpoint. Close its chapter and publication checks before tagging it, then verify the release page, the five downloadable formats, and the manifest and checksums against the tagged source. Record implementation differences and examples that could only be checked by reference. The release candidate adds an end-to-end review of navigation, accessibility, agent-assisted study, and representative exercises.

The main branch uses squash merging. Keep each qualifying change in its own pull request so its substantive commit reaches the release ancestry. Use the [changelog](CHANGELOG.md) for reader-facing changes and this audit for evidence coverage.

### Verify the second edition

Start at `74a4079` and examine the first-parent history between each adjacent pair of release tags. GitHub's squash commits record the pull request number in the subject. Match each review below to one commit in its release range and check that the final tag contains every earlier tag. Supporting audit, roadmap planning, release metadata, and citation maintenance stay outside the count.

| Release | Qualifying review numbers | Count |
| --- | --- | ---: |
| v1.1.0 | #32–#63, excluding the evidence record #56 | 31 |
| v1.2.0 | #64–#92 | 29 |
| v1.3.0 | #93 and #95–#126, excluding #104, #110, and #126 | 30 |
| v1.4.0 | #127–#179, excluding #140, #159, and #171 | 50 |
| v1.5.0 | #180–#231, excluding #187 and #207 | 50 |
| v1.6.0 | #232–#266 | 35 |
| v1.7.0 | #268–#299, excluding #276 | 31 |
| v1.8.0 | #301–#325 | 25 |
| v2.0.0-rc.1 | #327–#341 | 15 |
| v2.0.0 | #343–#347 and #351 | 6 |
| **Expected total** | One separately reviewable change per qualifying squash commit | **302** |

The v2.0.0 changes [orient readers to the edition](https://github.com/superflyad/Developer-handbook/pull/345), [verify packaged assets before publication](https://github.com/superflyad/Developer-handbook/pull/346), [shorten the offline contents and add a keyboard route to the reader guide](https://github.com/superflyad/Developer-handbook/pull/343), [improve book margins on narrow screens](https://github.com/superflyad/Developer-handbook/pull/344), [improve homepage contrast in both themes](https://github.com/superflyad/Developer-handbook/pull/347), and [keep the first printed guide row beside its heading](https://github.com/superflyad/Developer-handbook/pull/351).

The local Chromium review followed the keyboard guide link and its next tab stop, checked 320- and 1,024-pixel reading widths, and measured the primary reading action and cover caption in both themes. The release packaging check accepted a complete disposable package and rejected a sample whose book bytes changed after checksums were written. The local print check kept the first route row beside its heading and kept all 24 fixture rows intact across four printed pages with repeated column headings. These observations cover the named controls, links, print layout, and package behavior. Verify the live revision, tag ancestry, and downloaded package again at publication.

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
| Automation | 64–77 | Scoped source checks and example results are recorded in the [automation review evidence](#automation-review-evidence). |
| Containers | 78–89 | Scoped source checks and exercise results are recorded in the [container review evidence](#evidence-for-the-container-review). |
| AWS | 90–105 | Scoped source checks and exercise results are recorded in the [AWS review evidence](#evidence-for-the-aws-review). Chapter 97 also received early source review in PR #17. |
| System design | 106–117 | Scoped source checks and practice results are recorded in the [system-design review evidence](#evidence-for-the-system-design-review). |
| Observability | 118–129 | Scoped source checks and practice results are recorded in the [observability review evidence](#evidence-for-the-observability-review). |

The audit is complete only when every chapter has a recorded review scope, evidence for consequential claims, verified or explicitly qualified examples, and no unresolved high-impact accuracy issue. The appendix, introduction, roadmap, and cross-chapter consistency also need a final pass. Existing citations alone do not satisfy this criterion.

### Evidence for the networking review

| Chapters | Scope | Verified examples and limits |
| --- | --- | --- |
| 50–52 | [Layered evidence](https://github.com/superflyad/Developer-handbook/pull/93), [link and MTU observations](https://github.com/superflyad/Developer-handbook/pull/95), and [address membership](https://github.com/superflyad/Developer-handbook/pull/96). | Windows reproduced loopback TCP with HTTP 503 and measured interface counters and MTUs. CPython reproduced asymmetric IPv4 prefix membership and both addresses of a point-to-point /31. Fragmentation and IPv6 prefix behavior were checked against RFCs. |
| 53–55 | [Neighbor-cache state](https://github.com/superflyad/Developer-handbook/pull/97), [selected routes](https://github.com/superflyad/Developer-handbook/pull/98), and [DNS lookup paths](https://github.com/superflyad/Developer-handbook/pull/99). | Windows showed the DHCP origin, default gateway, and matching neighbor state. Its route lookup distinguished loopback from a default route to a documentation address. The system resolver returned both address families, while the A lookup reported IPv4 records and TTL. Linux and macOS commands were reviewed by reference where applicable. |
| 56–58 | [Listener process ownership](https://github.com/superflyad/Developer-handbook/pull/100), [UDP message boundaries](https://github.com/superflyad/Developer-handbook/pull/101), and [bounded TCP framing](https://github.com/superflyad/Developer-handbook/pull/102). | Windows reproduced a listener's creation and closure, Winsock's truncated-datagram error followed by a separate message, and TCP short reads with an early end inside a frame. Linux truncation behavior was checked in its manual. |
| 59–61 | [HTTP cache validation](https://github.com/superflyad/Developer-handbook/pull/103), [TLS identity](https://github.com/superflyad/Developer-handbook/pull/105), and [SSH configuration](https://github.com/superflyad/Developer-handbook/pull/106). | A local Python server returned HTTP 200, 304, and 200 around a file update. curl with Windows Schannel validated the public example site, while a separate Python TLS client reported an issuer-path error. Windows OpenSSH evaluated the disposable profiles and changed the effective port when their order changed. |
| 62–63 | [Intermediary response ownership](https://github.com/superflyad/Developer-handbook/pull/107) and [an incident handoff](https://github.com/superflyad/Developer-handbook/pull/108). | The ALB exercise uses illustrative logs checked against AWS field definitions and health behavior. The capstone reproduced HTTP 503 and HTTP 200 over loopback as a controlled comparison. |

The Part V roadmap links the [symptom-based entry points](https://github.com/superflyad/Developer-handbook/pull/109) to the relevant evidence and end-to-end exercise. A claim-by-claim review across all supported platforms remains open.

### Evidence for the Unix environment review

| Chapters | Scope | Verified examples |
| --- | --- | --- |
| 12–13 | Command grammar and path resolution in [PR #24](https://github.com/superflyad/Developer-handbook/pull/24). | POSIX utility conventions, path resolution, and Bash versus Zsh expansion were reviewed against primary sources. |
| 14–16 | [Safe file replacement](https://github.com/superflyad/Developer-handbook/pull/32), [file discovery](https://github.com/superflyad/Developer-handbook/pull/34), and [text search](https://github.com/superflyad/Developer-handbook/pull/35). | Git Bash exercised staged publication and recovery, pruning and pathname handoff, and match, no-match, and input-error statuses. POSIX filesystem and BSD-specific behavior were reviewed by reference. |
| 17–18 | [Text representation and validation](https://github.com/superflyad/Developer-handbook/pull/36) and [shell expansion and redirection](https://github.com/superflyad/Developer-handbook/pull/37). | Git Bash exercised malformed records, argument counts, descriptor routing, and clobber behavior. Python's CSV reader preserved the quoted delimiter in the comparison fixture. |
| 19–21 | [Job identity and status](https://github.com/superflyad/Developer-handbook/pull/38), [directory permissions](https://github.com/superflyad/Developer-handbook/pull/39), and [package provenance](https://github.com/superflyad/Developer-handbook/pull/40). | Git Bash retained child completion and PID-directed signal status. Ubuntu CI reproduced read versus search permissions. WinGet listed the installed package and its candidate update. The native interactive job-control example and package commands for APT, DNF, and Homebrew were reviewed by reference. |
| 22–23 | [Inherited environment and shell startup](https://github.com/superflyad/Developer-handbook/pull/41), and [the Part II capstone](https://github.com/superflyad/Developer-handbook/pull/42). | Git Bash reproduced the separate startup modes, stable `PATH` changes, and report publication. Malformed input, a missing root, and a count mismatch each preserved the prior report. |

### Evidence for the system-design review

| Chapters | Scoped review | Verified examples and limits |
| --- | --- | --- |
| 106–107 | [Commit-to-visibility measurement](https://github.com/superflyad/Developer-handbook/pull/180) and [strong HTTP update preconditions](https://github.com/superflyad/Developer-handbook/pull/181). | Windows CPython 3.14.4 verified deadline boundaries and pending, missing, and duplicate observations. Its loopback HTTP fixture preserved the winning edit through stale, weak, and absent preconditions. The requirement input and request handler are small fixtures. |
| 108–110 | [Tenant-scoped references](https://github.com/superflyad/Developer-handbook/pull/182), [partition load and read fan-out](https://github.com/superflyad/Developer-handbook/pull/184), and [transaction isolation](https://github.com/superflyad/Developer-handbook/pull/185). | SQLite 3.50.4 enforced the compound tenant reference and non-null key fields. The partition model checked the busiest partition and changed read fan-out. A disposable PostgreSQL 18.7 container on hosted Linux reproduced write skew under Repeatable Read and recovered the roster invariant with a Serializable `40001` and a fresh read. |
| 111–114 | [Cache fill and invalidation order](https://github.com/superflyad/Developer-handbook/pull/188), [outbox transaction rollback](https://github.com/superflyad/Developer-handbook/pull/189), [checkpoint fencing](https://github.com/superflyad/Developer-handbook/pull/190), and [cancellation cleanup](https://github.com/superflyad/Developer-handbook/pull/191). | Windows CPython verified the retained revision floor and cooperative timeout boundaries. SQLite verified reopened outbox state and stale-writer rejection at a conditional update. An external broker, coordinator, and dependency connection pool were outside the fixture scope. |
| 115–117 | [Authorization at export execution](https://github.com/superflyad/Developer-handbook/pull/192), [a restore decision with scoped evidence](https://github.com/superflyad/Developer-handbook/pull/194), and [a shadow search cutover](https://github.com/superflyad/Developer-handbook/pull/195). | The export fixture exercised authorized, denied, unavailable, and mismatched scope outcomes before reads. The restore and cutover cases checked decisions and arithmetic against synthetic observations. Real export integration, storage recovery, and production traffic were outside the exercises. |

The [Part IX decision route](https://github.com/superflyad/Developer-handbook/pull/205) links the chapter practices to evidence for a design review. These entries record a scoped pass over consequential mechanisms and the added exercises.

### Evidence for the observability review

| Chapters | Scoped review | Verified examples and limits |
| --- | --- | --- |
| 118–120 | [Workload mix](https://github.com/superflyad/Developer-handbook/pull/197), [failure-specific minimization](https://github.com/superflyad/Developer-handbook/pull/196), and [late log arrival](https://github.com/superflyad/Developer-handbook/pull/186). | Windows CPython preserved the two operation rates across a changed aggregate and verified reweighting exactly. The CSV reducer kept the required header and the triggering row, while the log fixture exercised source-time cutoffs and an unknown source timestamp. |
| 121–123 | [Classic histogram coverage](https://github.com/superflyad/Developer-handbook/pull/183), [batch span links](https://github.com/superflyad/Developer-handbook/pull/193), and [CPU and elapsed profiles](https://github.com/superflyad/Developer-handbook/pull/198). | Prometheus `promtool` 3.17.0 verified both the full and incomplete histogram ratios on synthetic series. OpenTelemetry Python SDK 1.46.2 verified W3C carrier extraction, links to both producers, and the child parentage in memory. Windows CPython profiled the same workload with elapsed and per-thread CPU timers in separate runs. |
| 124–126 | [Traced heap retention](https://github.com/superflyad/Developer-handbook/pull/199), [the tenant search plan](https://github.com/superflyad/Developer-handbook/pull/200), and [load-generator admission](https://github.com/superflyad/Developer-handbook/pull/201). | Windows CPython measured actual allocation and release of buffer ownership. SQLite 3.50.4 changed the sort and search plan while preserving the result and stable tie order. Grafana k6 2.4.0 ran both local load configurations against a disposable loopback server, accounting for each completed request and dropped iteration. These checks do not estimate production memory, query latency, or capacity. |
| 127–129 | [Incident command transfer](https://github.com/superflyad/Developer-handbook/pull/202), [corrective action closeout](https://github.com/superflyad/Developer-handbook/pull/203), and [recovery across cohorts](https://github.com/superflyad/Developer-handbook/pull/204). | The handoff and action-closeout scenarios verify decisions against illustrative operational records. The Python capstone exercised scoped recovery and a missing cohort with synthetic inputs. It states the additional data and isolation evidence needed to resolve an actual incident. |

The [Part X investigation route](https://github.com/superflyad/Developer-handbook/pull/206) connects the evidence gaps to the measured outcomes. A full cross-platform and claim-by-claim review remains open.

### Companion practice evidence for Parts IX and X

| Chapters | Additional review | Verified examples and limits |
| --- | --- | --- |
| 106–107 | [Degraded search requirements](https://github.com/superflyad/Developer-handbook/pull/227) and [deployed client schemas](https://github.com/superflyad/Developer-handbook/pull/212). | A quality-scenario rehearsal split write availability and search freshness. JSON Schema Draft 2020-12 checks with jsonschema 4.26.0 distinguished object-key and enum compatibility on Windows. Actual client behavior requires its own test. |
| 108–109 | [Revision-guarded backfill](https://github.com/superflyad/Developer-handbook/pull/213) and [surviving-zone capacity](https://github.com/superflyad/Developer-handbook/pull/214). | SQLite rejected a stale normalized-title computation, installed a fresh value, and accepted no replay overwrite. The worked zone-loss case checked uneven routing and the remaining per-zone limit. |
| 110–111 | [SQLite WAL snapshots](https://github.com/superflyad/Developer-handbook/pull/208) and [same-key fill coalescing](https://github.com/superflyad/Developer-handbook/pull/209). | A held read retained the old version, direct upgrade raised SQLITE_BUSY_SNAPSHOT, and a new read saw the commit. The one-loop cache fixture made eight callers share one fill while another key progressed. |
| 112–113 | [Inbox and effect rollback](https://github.com/superflyad/Developer-handbook/pull/210) and [etcd compaction recovery](https://github.com/superflyad/Developer-handbook/pull/216). | SQLite committed one receipt and one effect across a failed delivery and replay. Native Windows etcd 3.7.5 canceled the compacted watch and delivered a write made between the replacement snapshot and watch. The fixture exercised a single member on loopback. |
| 114–115 | [Retry-After timing](https://github.com/superflyad/Developer-handbook/pull/215) and [restore deletion reconciliation](https://github.com/superflyad/Developer-handbook/pull/222). | The Python fixtures verified the last valid retry start, scheduling drift, and a restore watermark that becomes stale before publication. HTTP field parsing, physical erasure, and production restore were outside the cases. |
| 116–117 | [Import dependency contract](https://github.com/superflyad/Developer-handbook/pull/221) and [recovery requirements](https://github.com/superflyad/Developer-handbook/pull/224). | Import Linter 2.18 accepted the intended direction and caught direct and indirect violations. The capstone compared restricted verification with data-point, elapsed-time, and accepted-audit evidence in a synthetic rehearsal. |
| 118–119 | [Incomplete trace coverage](https://github.com/superflyad/Developer-handbook/pull/228) and [deterministic thread interleaving](https://github.com/superflyad/Developer-handbook/pull/217). | CPython retained the full failed-request population despite two uncertain paths. A two-worker barrier reproduced one lost increment, and the protected operation preserved both increments. |
| 120–121 | [Bounded failure events](https://github.com/superflyad/Developer-handbook/pull/225) and [paired SLO alert windows](https://github.com/superflyad/Developer-handbook/pull/211). | A real Python log handler emitted typed JSON while excluding the synthetic exception detail. Prometheus 3.17.0 evaluated firing, clearing, service matching, and missing data on precomputed burn-ratio inputs. |
| 122–123 | [Executor context capture](https://github.com/superflyad/Developer-handbook/pull/218) and [worker queue time](https://github.com/superflyad/Developer-handbook/pull/223). | A reused CPython executor preserved each explicit request context. Monotonic submission and start stamps accounted for the held-worker delay separately from the calculation. |
| 124–125 | [Handle lifetimes](https://github.com/superflyad/Developer-handbook/pull/219) and [related-read statement counts](https://github.com/superflyad/Developer-handbook/pull/220). | Windows pipe handles rose from 115 to 148 and fell to 116 after the two owned batches closed. SQLite traced four statements before batching and two after while preserving ordering and the empty board. |
| 126–127 | [Open and closed load models](https://github.com/superflyad/Developer-handbook/pull/226) and [staged removal of incident controls](https://github.com/superflyad/Developer-handbook/pull/229). | k6 2.4.0 completed the four measured loopback comparisons with enough listener backlog and no failed requests. A tabletop checked the decision when signals pass, breach thresholds, or are unavailable during a staged restart. |
| 128–129 | [Logical-operation impact](https://github.com/superflyad/Developer-handbook/pull/230) and [loopback admission and recovery](https://github.com/superflyad/Developer-handbook/pull/231). | The impact model retained an unresolved outcome in its denominator. A real local HTTP server issued a capacity rejection before its SQLite read and then served the expected projection after the slot was released. The capstone labels production recovery evidence still required. |

A [hosted Linux check](https://github.com/superflyad/Developer-handbook/actions/runs/52930034908/job/163870323721) also ran the exact WAL snapshot, deterministic thread race, executor timing, pipe lifecycle, and loopback admission fixtures with CPython 3.14.4 and SQLite 3.46.1. The Linux pipe count rose from 4 to 36 and returned to 4.

These companion exercises extend the scoped evidence recorded above. Conditional results and operating-system-specific observations apply to the stated fixtures.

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

### Evidence for the container review

| Chapters | Scope | Verified examples and limits |
| --- | --- | --- |
| 78–80 | [Runtime isolation](https://github.com/superflyad/Developer-handbook/pull/127), [OCI layer identity](https://github.com/superflyad/Developer-handbook/pull/128), and [locked image dependencies](https://github.com/superflyad/Developer-handbook/pull/129). | Hosted Linux confirmed a read-only root, an empty effective capability set, and a usable bounded tmpfs. An offline fixture checked compressed layer digests and uncompressed DiffIDs separately. Hosted Buildx ran the exact Dockerfile, including network-disabled installation and its tests, and inspection linked the exported platform manifest to its image configuration. A separate [Buildx timestamp exercise](https://github.com/superflyad/Developer-handbook/pull/168) observed different uncompressed layer identities before normalization and matching manifest, config, and layer identities afterwards. |
| 81–83 | [Attestation issuer checks](https://github.com/superflyad/Developer-handbook/pull/130), [process shutdown](https://github.com/superflyad/Developer-handbook/pull/131), and [persistent volume ownership](https://github.com/superflyad/Developer-handbook/pull/132). | Synthetic attestations exercised distinct issuer and builder policy. Hosted Linux observed orderly SIGTERM handling and an intentional nonzero exit. Replacing the volume consumer preserved the managed volume, discarded instance state, and respected a read-only mount. |
| 84–87 | [Network paths](https://github.com/superflyad/Developer-handbook/pull/133), [Compose readiness and cleanup](https://github.com/superflyad/Developer-handbook/pull/134), [memory evidence](https://github.com/superflyad/Developer-handbook/pull/135), and [workload authority](https://github.com/superflyad/Developer-handbook/pull/136). | Hosted Linux observed the peer and published host paths, a single Compose initializer, volume retention and removal, the worker's effective memory cap and zero swap, and a runtime OOM report. Process flags and mount metadata confirmed the configured capability, seccomp, and filesystem controls. |
| 88–89 | [Rollout capacity and readiness](https://github.com/superflyad/Developer-handbook/pull/137) and [release packet consistency](https://github.com/superflyad/Developer-handbook/pull/138). | The offline models reproduced a successful zero-surge update, a capacity stall, delayed availability, and mismatched index, platform, and configuration evidence. Those models use synthetic inputs. A separate [kind readiness exercise](https://github.com/superflyad/Developer-handbook/pull/172) observed EndpointSlice state and Service traffic before and after readiness on Kubernetes v1.37.0, then removed the test namespace and cluster. Registry policy remains outside the local tests. |

The [Part VII roadmap](https://github.com/superflyad/Developer-handbook/pull/139) links the cases to their prerequisites and tells readers which observations to retain. The hosted experiments exercised Linux Docker Engine with pinned fixture images. Alternative runtimes, Windows containers, macOS host behavior, and production deployments remain outside their scope.

### Evidence for the AWS review

| Chapters | Scope | Verified examples and limits |
| --- | --- | --- |
| 90–92 | [Applied quota scope](https://github.com/superflyad/Developer-handbook/pull/141), [Region enablement and authorization](https://github.com/superflyad/Developer-handbook/pull/142), and [IAM request trace](https://github.com/superflyad/Developer-handbook/pull/143). | Local models reject an applied value from the wrong scope, unapproved deployment permissions, and missing identity permission. The access trace supports a narrow policy subset and uses synthetic context. |
| 93–94 | [Zonal and regional NAT](https://github.com/superflyad/Developer-handbook/pull/144), [route state](https://github.com/superflyad/Developer-handbook/pull/145), and [subnet boundary policy](https://github.com/superflyad/Developer-handbook/pull/146). | AWS sources confirmed regional gateway modes, AZ expansion, and pricing structure. Offline tests distinguish literal defaults, narrower blackhole routes, and ACL checks between two subnets that share a policy. |
| 95–96 | [EC2 replacement evidence](https://github.com/superflyad/Developer-handbook/pull/147) and [CloudFront methods and cache fields](https://github.com/superflyad/Developer-handbook/pull/148). | Synthetic inventory distinguishes template ID from version and pending from applied metadata settings. Configuration tests cover CloudFront method sets, representation dimensions, origin identity inputs, and disabled caching for the example's personalized path. |
| 97–100 | [S3 lifecycle windows](https://github.com/superflyad/Developer-handbook/pull/149), [EFS mount coverage and EBS retention](https://github.com/superflyad/Developer-handbook/pull/150), [database recovery objectives](https://github.com/superflyad/Developer-handbook/pull/151), and [DynamoDB global consistency](https://github.com/superflyad/Developer-handbook/pull/152). | Local checks exercise S3 noncurrent aging, mount targets in the wrong AZs, an application restore that misses its required recovery point, and the explicit read mode and unsupported features of MRSC. |
| 101–102 | [SQS duplicate delivery and acknowledgment](https://github.com/superflyad/Developer-handbook/pull/153) and [Lambda partial batch responses](https://github.com/superflyad/Developer-handbook/pull/154). | SQLite preserves a single committed effect after the database is reopened and a new receipt handle arrives. A synthetic Lambda batch returns failed IDs for Standard queues and failed plus unfinished IDs for FIFO queues. |
| 103–105 | [Workload caller identity](https://github.com/superflyad/Developer-handbook/pull/155), [secret rotation evidence](https://github.com/superflyad/Developer-handbook/pull/156), and [Terraform saved plan staleness](https://github.com/superflyad/Developer-handbook/pull/157). | Local models reject a platform role observed inside a workload and a rotation without verified consumer adoption. Terraform 1.4.7 and 1.17.3 both rejected a stale saved plan after a second writer and retained the winning value in disposable Windows local state. |

The follow-up exercises connect multiple observations into an operating decision:

- [Retry budgets](https://github.com/superflyad/Developer-handbook/pull/163), [Step Functions start reconciliation](https://github.com/superflyad/Developer-handbook/pull/164), and [Lambda visibility sizing](https://github.com/superflyad/Developer-handbook/pull/173) cover throttling, unknown outcomes, and retry scope. The [Lambda rate exercise](https://github.com/superflyad/Developer-handbook/pull/161) checks synchronous request-rate and in-flight concurrency limits separately.
- [ALB and DNS failover](https://github.com/superflyad/Developer-handbook/pull/160) and [VPC Flow Logs](https://github.com/superflyad/Developer-handbook/pull/167) associate synthetic observations with the client, listener, target, or network interface that produced them.
- The [S3 recovery read](https://github.com/superflyad/Developer-handbook/pull/166), [EBS initialization](https://github.com/superflyad/Developer-handbook/pull/177), and [database pool overlap](https://github.com/superflyad/Developer-handbook/pull/174) check recovery identity and capacity assumptions locally. [DynamoDB Local 3.3.2](https://github.com/superflyad/Developer-handbook/pull/165) rejected an interleaved stale write and preserved the expected committed item.
- [ECR retention](https://github.com/superflyad/Developer-handbook/pull/169), [EC2 rollback](https://github.com/superflyad/Developer-handbook/pull/178), and [ECS rollback](https://github.com/superflyad/Developer-handbook/pull/179) cover pull-readiness, rollback eligibility, and recovery evidence.
- [AppConfig polls](https://github.com/superflyad/Developer-handbook/pull/175), [CloudWatch missing data](https://github.com/superflyad/Developer-handbook/pull/176), [plan and target identity](https://github.com/superflyad/Developer-handbook/pull/162), and [CloudFormation replacement](https://github.com/superflyad/Developer-handbook/pull/170) rehearse how validation changes when a data point, a state observation, or a resource changes.

The [Part VIII roadmap](https://github.com/superflyad/Developer-handbook/pull/158) links decisions to the relevant chapters and the evidence to collect. The exercises used synthetic data, local tools, and a disposable DynamoDB emulator. AWS service behavior, account-specific costs, and live cloud deployments were reviewed by reference within the listed scope.

## Delivery review after the content audit

Once the source review is complete, evaluate the handbook as both a reading experience and a source for agent-assisted learning:

- A reader should find the right chapter, understand its central model, and see its limits without reading an agent-specific version.
- An assistant should retrieve the canonical chapter, cite the relevant section, preserve qualifications, and distinguish the handbook's guidance from current external documentation.
- The generated [chapter index](https://superflyad.github.io/Developer-handbook/llms.txt) and [agent evaluation set](AGENT_EVALUATION.md) are starting points. Record fresh-session results and holdout scenarios as described in [issue #20](https://github.com/superflyad/Developer-handbook/issues/20) before making a general performance claim.
- Check the live website and downloadable formats against the same source revision, including search, chapter navigation, anchors, code blocks, and accessibility.

## Automation review evidence

| Chapters | Scope | Verified examples and limits |
| --- | --- | --- |
| 64–66 | [Automation economics](https://github.com/superflyad/Developer-handbook/pull/111), [shell output targeting](https://github.com/superflyad/Developer-handbook/pull/112), and [bounded polling](https://github.com/superflyad/Developer-handbook/pull/113). | Recalculated both workload estimates. Git Bash reproduced the old directory-target false success and a wrapped attempt count. The revised scripts verified output placement, cleanup, rejected inputs, and the arriving-file case. Signal behavior was reviewed by reference. |
| 67–69 | [JSON parsing and field checks](https://github.com/superflyad/Developer-handbook/pull/114), [Python stdout encoding](https://github.com/superflyad/Developer-handbook/pull/115), and [file replacement](https://github.com/superflyad/Developer-handbook/pull/116). | Windows CPython exercised duplicate names, nonstandard number literals, usable UTF-8 output with ASCII text streams, and status and import behavior. File tests exercised repeatable output, invalid encoding, rejected aliases, and preserved bytes after failed replacement. |
| 70–72 | [Process and HTTP boundaries](https://github.com/superflyad/Developer-handbook/pull/117), [wheel-only execution](https://github.com/superflyad/Developer-handbook/pull/118), and [configuration evidence](https://github.com/superflyad/Developer-handbook/pull/119). | Tested child status and timeout behavior, loopback HTTP response handling, installation and execution outside the source tree, and configuration precedence and marker containment. Production DNS and TLS remain outside the loopback exercise. The wheel exercise used native Windows PowerShell and a verified local backend wheel. |
| 73–75 | [Test sensitivity](https://github.com/superflyad/Developer-handbook/pull/120), [recovery before checkpoint](https://github.com/superflyad/Developer-handbook/pull/121), and [task graph validation](https://github.com/superflyad/Developer-handbook/pull/122). | Deliberate changes failed the intended tests. Recovery reopened SQLite while keeping the simulated remote service alive. The task runner rejected incomplete graphs before actions, preserved unchanged output, and cleaned only its disposable build directory. |
| 76–77 | [Terminal queue leases](https://github.com/superflyad/Developer-handbook/pull/123) and [environment-bound promotion](https://github.com/superflyad/Developer-handbook/pull/124). | A manual clock reproduced expiry, redelivery, and exhausted attempts. A local simulation rejected the same digest paired with the wrong environment, invalid artifact bytes, and stale rollback state. Distributed queue and deployment-service behavior was checked against the referenced documentation. |

The [Part VI roadmap](https://github.com/superflyad/Developer-handbook/pull/125) was built with the site and checked against the generated chapter links and anchors. These checks cover the listed examples and claims. A full claim-by-claim review across interpreter, shell, and operating-system versions remains open.
