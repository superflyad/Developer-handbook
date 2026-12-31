# Changelog

All notable changes to The Developer Handbook are documented here.

The project uses tagged editions for stable publication artifacts and records continuous corrections through Git history. Version numbers follow [Semantic Versioning](https://semver.org/) as an edition-management convention.

## [Unreleased]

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

[Unreleased]: https://github.com/superflyad/Developer-handbook/compare/v1.2.0...HEAD
[1.2.0]: https://github.com/superflyad/Developer-handbook/releases/tag/v1.2.0
[1.1.0]: https://github.com/superflyad/Developer-handbook/releases/tag/v1.1.0
[1.0.0]: https://github.com/superflyad/Developer-handbook/releases/tag/v1.0.0
