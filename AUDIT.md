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

## Coverage

| Part | Chapters | Audit queue |
| --- | --- | --- |
| Foundations | 1–11 | Chapters 1–3 had initial scoped source work in PRs #17 and #18. Chapters 4–6 received a scoped source pass in PR #21, Chapters 7–9 in PR #22, and Chapters 10–11 in PR #23. A complete claim-by-claim review of Part I remains open. |
| Unix environment | 12–23 | Scoped reviews of Chapters 12–23 have merged under [issue #19](https://github.com/superflyad/Developer-handbook/issues/19). See the evidence table below for verified examples and platform limits. |
| Git | 24–36 | Queued. |
| Operating systems | 37–49 | Queued. |
| Networking | 50–63 | Chapter 55 had initial scoped source work in PR #17. The part remains queued for a complete review. |
| Automation | 64–77 | Queued. |
| Containers | 78–89 | Queued. |
| AWS | 90–105 | Scoped source checks and exercise results are recorded in the [AWS review evidence](#evidence-for-the-aws-review). Chapter 97 also received early source review in PR #17. |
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
