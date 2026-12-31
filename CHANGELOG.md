# Changelog

All notable changes to The Developer Handbook are documented here.

The project uses tagged editions for stable publication artifacts and records continuous corrections through Git history. Version numbers follow [Semantic Versioning](https://semver.org/) as an edition-management convention.

## [Unreleased]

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

### Changed

- Standardized handbook headings and punctuation, removed formulaic chapter closings, and added an editorial check for em dashes.
- Began source-backed chapter reviews with Unix, DNS, and S3 examples.
- Added primary references and neutral examples to the Unix process and filesystem foundations.
- Added practical examples for publishing and recovering a file, preserving pathnames during discovery, distinguishing search failures, and validating text records.
- Clarified shell expansion, redirections, jobs, directory search permissions, and package-source selection.
- Added reproducible shell startup observations and a Part II capstone that validates a replacement report before publishing it.
- Verify the publication manifest's source revision and timestamp against the tagged checkout before uploading release files.

## [1.0.0]: 2026-11-01

### Added

- First complete edition containing Chapters 1–129.
- Ten-part curriculum spanning Unix foundations, terminal workflow, Git, operating systems, networking, automation, containers, AWS, system design, debugging, performance, and observability.
- Engineering Patterns appendix connecting recurring principles across layers.
- Reproducible combined Markdown, standalone HTML, EPUB, DOCX, and PDF publication formats.
- Structural, link, Markdown, executable-example, and cross-book editorial validation.

[Unreleased]: https://github.com/superflyad/Developer-handbook/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/superflyad/Developer-handbook/releases/tag/v1.0.0
