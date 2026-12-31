# Changelog

All notable changes to The Developer Handbook are documented here.

The project uses tagged editions for stable publication artifacts and records continuous corrections through Git history. Version numbers follow [Semantic Versioning](https://semver.org/) as an edition-management convention.

## [Unreleased]

## [1.6.0]: 2026-12-31

This checkpoint covers learning paths, cross-chapter exercises, and the Engineering Patterns appendix. Follow the evidence from a local change through review, deployment, and recovery.

### Added

- Thirty-five reader-facing improvements, including task-based routes, a guided report rehearsal, and a practice for each of the eleven Engineering Patterns.
- Cross-chapter exercises that reproduce a stale staged snapshot, HTTP authority mismatch, interrupted report publication, unfinished queue work, missing wheel data, and a skipped container build test stage.
- Evidence-based checks for import identity, async request context, conditional ownership, Terraform plan results, scoped retries, cohort regressions, and version-sensitive behavior.
- Short practice links from both the repository and website home pages.

### Changed

- Moved the cross-part work routes into the reader guide so they appear in the website and downloadable editions.
- Recorded the scope, limits, and runtime evidence for the local fixtures and learning routes.

## [1.5.0]: 2026-12-31

This checkpoint covers system design and production observability in Parts IX and X. It connects design and recovery decisions to observable evidence.

### Added

- Twenty-four chapter practices, twenty-four companion practices, and task-based routes for design decisions and production investigations.
- Verified experiments for HTTP preconditions, SQL isolation and rollback, concurrent cache fills, deadlines and cleanup, etcd watch recovery, and import-dependency checks.
- Observability exercises for Prometheus alerting and metric coverage, OpenTelemetry context, elapsed and CPU timing, process resources, query plans, and load generation.
- Capstone rehearsals that compare design choices, verify recovery, and trace a loopback failure through admission and data access.

### Changed

- The second-edition roadmap adds checkpoints for day-to-day software delivery and cross-platform practice.
- The audit records the scope and runtime evidence for both parts, including hosted Linux and native Windows checks.

## [1.4.0]: 2026-12-31

This checkpoint covers container delivery and AWS operations in Parts VII and VIII. The exercises trace a proposed change from artifact or configuration through the runtime behavior that users observe.

### Added

- Decision-based routes for building and operating containers and for investigating AWS workloads.
- Hosted Docker and Buildx exercises for isolation, image timestamps, signals, storage, networking, Compose readiness, enforced resource limits, and workload privileges.
- A live Kubernetes Service exercise that compares Pod execution with EndpointSlice readiness and a client request.
- AWS exercises for matching route and policy evidence, checking applied quotas, diagnosing retries and partial batches, reading recoverable versions, and measuring recovery and release capacity.
- Reproduced stale-plan rejection in Terraform and a stale conditional write in DynamoDB Local.

### Changed

- Updated the AWS egress comparison for regional NAT, clarified DynamoDB global consistency, and distinguished archival from a pull-ready ECR rollback image.
- Added scoped audit records for all container and AWS chapters, with runtime or source evidence and the environments covered.

## [1.3.0]: 2026-12-31

This checkpoint covers network diagnostics and reliable automation in Parts V and VI. It connects bounded observations to practical decisions about request paths, command behavior, recovery, and release evidence.

### Added

- Symptom-based networking routes from DNS, route lookup, and neighbor state through transport, TLS, HTTP, and intermediaries to a reproducible incident handoff.
- Verified local exercises for UDP message boundaries, TCP framing, socket ownership, and conditional HTTP requests.
- Exercises for deciding what to automate, testing shell failure paths, validating structured input, verifying UTF-8 process output, and running an installed wheel outside its source tree.
- Tests that distinguish local checkpoints from remote effects, enforce queue attempt budgets on expiry, and verify that deployment evidence and rollback stay bound to the intended environment.
- Review evidence for Chapters 50–77, including the platforms exercised and behavior checked by reference.

### Changed

- Clarified certificate reference identity, SSH host configuration, and load-balancer response ownership.
- Hardened the chapter examples for exact output paths, bounded polling input, symbolic links, configuration evidence, and task graph validation.

## [1.2.0]: 2026-12-31

This checkpoint covers Git workflows and operating-system investigations in Parts III and IV. Each part offers a route from a work symptom to a checkable result, with exercises that tell readers what evidence to collect.

### Added

- Git exercises for comparing working tree, index, and commit state, investigating a regression with bisect, and predicting which content a commit will include.
- Practice for resolving conflicts, reviewing a rebased patch series, recovering local work, and undoing a published change with a revert.
- Worktree and pull-request examples that trace which refs are shared and which revisions were checked, reviewed, and merged.
- Operating-system exercises for file identity, open-file offsets, filesystem backing, named streams, sparse allocation, inherited access, and path failures.
- Diagnostic exercises for process launch, elapsed and CPU time, memory residency, pipe framing, service ownership, and boot timelines.
- A source review record for Chapters 24–49 that links each exercise to its verified platform and identifies untested cases.
- Release verification that checks the complete canonical source list, order, and anchors against the tagged manuscript.

## [1.1.0]: 2026-12-31

This checkpoint updates the Unix foundations and terminal practice in Parts I and II. The exercises teach readers to check command outcomes, diagnose path and permission errors, and publish a validated file or report.

### Added

- Public contribution, support, security, and governance infrastructure.
- Searchable GitHub Pages edition and permanent release automation.
- External-link audit retry, saved reports, and automatic tracking of persistent failures.
- Updated references moved by the AWS Well-Architected Framework.
- Pointed Linux kernel references at the current documentation host.
- Weekly publication health checks with automatic tracking of failed builds.
- A generated agent navigation index, an assisted-reading workflow, and a reusable answer evaluation set.
- Task-based reading paths for recovering Git work, diagnosing a request, automating a workflow, and reviewing a service design.
- A Linux documentation check that runs the directory-permission exercise directly from the chapter.
- Learning routes through the Unix and terminal chapters, with task-based entry points and evidence to collect.
- A first-change workflow for readers joining an unfamiliar repository.
- A source revision marker for the website and an independent verification command for downloaded editions.

### Changed

- Standardized handbook headings and punctuation, removed formulaic chapter closings, and added an editorial check for em dashes.
- Began source-backed chapter reviews with Unix, DNS, and S3 examples.
- Added primary references and neutral examples to the Unix process and filesystem foundations.
- Added practical examples for publishing and recovering a file, preserving pathnames during discovery, distinguishing search failures, and validating text records.
- Clarified shell expansion, redirections, jobs, directory search permissions, and package-source selection.
- Added reproducible shell startup observations and a Part II capstone that validates a replacement report before publishing it.
- Added exercises on file identity, process identity across `exec`, command resolution, stream attachment, and pipeline status.
- Added practice for logical and physical directory paths, options and file operands, and native argument passing in PowerShell.
- Verified the publication manifest's source revision and timestamp against the tagged checkout before uploading release files.

## [1.0.0]: 2026-11-01

### Added

- First complete edition containing Chapters 1–129.
- Ten-part curriculum spanning Unix foundations, terminal workflow, Git, operating systems, networking, automation, containers, AWS, system design, debugging, performance, and observability.
- Engineering Patterns appendix connecting recurring principles across layers.
- Reproducible combined Markdown, standalone HTML, EPUB, DOCX, and PDF publication formats.
- Structural, link, Markdown, executable-example, and cross-book editorial validation.

[Unreleased]: https://github.com/superflyad/Developer-handbook/compare/v1.6.0...HEAD
[1.6.0]: https://github.com/superflyad/Developer-handbook/releases/tag/v1.6.0
[1.5.0]: https://github.com/superflyad/Developer-handbook/releases/tag/v1.5.0
[1.4.0]: https://github.com/superflyad/Developer-handbook/releases/tag/v1.4.0
[1.3.0]: https://github.com/superflyad/Developer-handbook/releases/tag/v1.3.0
[1.2.0]: https://github.com/superflyad/Developer-handbook/releases/tag/v1.2.0
[1.1.0]: https://github.com/superflyad/Developer-handbook/releases/tag/v1.1.0
[1.0.0]: https://github.com/superflyad/Developer-handbook/releases/tag/v1.0.0
