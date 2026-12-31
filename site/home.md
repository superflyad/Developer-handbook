---
description: A free, systems-first field guide to Unix, Git, networking, cloud architecture, system design, and production debugging. Read 129 connected chapters online.
hide:
  - navigation
  - toc
---

<!-- markdownlint-disable MD033 MD041 -->

<section class="home-hero" aria-labelledby="home-title" markdown="1">

<div class="home-issue-line"><span>The Developer Handbook</span><span>Open field guide / Edition 01</span></div>

<div class="home-cover-grid" markdown="1">

<div class="home-cover-copy" markdown="1">

<p class="home-kicker">Systems thinking for working engineers</p>

# From the shell prompt to the production incident. {#home-title}

A connected guide to the layers beneath everyday software work. Learn what each layer owns, where its boundaries fail, and how to investigate with evidence.

<div class="home-actions" markdown="1">

[Read chapter 1 ↗](../handbook/foundations/01-thinking-like-a-unix-developer.md){ .home-button .home-button--primary }
[View the full map](../SUMMARY.md){ .home-button .home-button--secondary }

</div>

</div>

<div class="home-system-map">
  <div class="home-map-header"><span id="home-map-label">System map</span><span>10 parts / 129 chapters</span></div>
  <ol class="home-map-list" role="list" aria-labelledby="home-map-label">
    <li class="home-map-row"><span aria-hidden="true">01</span><strong>Machine</strong><small>Unix · processes · files</small></li>
    <li class="home-map-row"><span aria-hidden="true">02</span><strong>Workflow</strong><small>Git · automation · delivery</small></li>
    <li class="home-map-row"><span aria-hidden="true">03</span><strong>Network</strong><small>packets · protocols · trust</small></li>
    <li class="home-map-row"><span aria-hidden="true">04</span><strong>Production</strong><small>cloud · design · incidents</small></li>
  </ol>
  <div class="home-map-footer">Study the layers. Trace the failure. <span aria-hidden="true">↗</span></div>
</div>

</div>

<div class="home-colophon"><span>129 chapters across 10 parts</span><span>Free to read / Searchable / Downloadable</span></div>

</section>

<section class="home-index" aria-labelledby="home-index-title" markdown="1">

<div class="home-section-label"><span>01 / Start here</span><span>Choose a layer</span></div>

## Open at the layer you're working on. {#home-index-title}

The handbook has a deliberate sequence. These entry points let you meet it where your current question begins.

<div class="home-route" markdown="1">

<span class="home-route-num">01</span>

### Understand the machine

Files, processes, streams, permissions, and the Unix habit of composition.

[Start with Unix thinking ↗](../handbook/foundations/01-thinking-like-a-unix-developer.md)

</div>

<div class="home-route" markdown="1">

<span class="home-route-num">02</span>

### Own the change

Git's object model, recovery, collaboration, and repeatable automation.

[Enter Git mastery ↗](../handbook/git/24-why-git-works-repositories-objects-and-history.md)

</div>

<div class="home-route" markdown="1">

<span class="home-route-num">03</span>

### Follow the request

Packets, naming, transport, security, and the contracts between layers.

[Follow a packet ↗](../handbook/networking/50-a-packets-journey-through-the-network-stack.md)

</div>

<div class="home-route" markdown="1">

<span class="home-route-num">04</span>

### Investigate production

Logs, traces, performance, incidents, and system design under real constraints.

[Start with debugging ↗](../handbook/observability/118-debugging-as-hypothesis-testing.md)

</div>

</section>

<section class="home-index" aria-labelledby="home-practice-title" markdown="1">

## Try a short practice {#home-practice-title}

- [Test the Git snapshot you will send for review](../handbook/git/36-a-complete-git-change-lifecycle.md#practice-test-the-files-the-reviewer-will-receive).
- [Check what an interrupted report export leaves readers](../handbook/automation/74-idempotency-state-retries-and-recovery.md#practice-publish-only-a-validated-report).
- [Rehearse a report change from compatibility to recovery](../HOW_TO_USE_THIS_HANDBOOK.md#rehearse-a-report-change-across-three-boundaries).

</section>

<section class="home-principle" aria-labelledby="home-principle-title" markdown="1">

<div class="home-principle-meta"><span>02 / The method</span><span>From chapter 1</span></div>

## A handbook for better engineering decisions. {#home-principle-title}

> Do not begin by asking which application can perform a task. Begin by asking how data can move through a sequence of small, reliable tools.

Each chapter asks what problem a concept solves, why it works that way, when to use it, and where its limits are. The goal is a model you can carry into the next unfamiliar system.

[Find a workflow for a task ↗](../HOW_TO_USE_THIS_HANDBOOK.md#during-daily-engineering-work)

</section>

<section class="home-end" aria-labelledby="home-end-title" markdown="1">

<div class="home-section-label"><span>03 / Keep going</span><span>Open source / MIT</span></div>

## Read it, use it, improve it. {#home-end-title}

[Explore the learning roadmap](../LEARNING_ROADMAP.md) · [Download an edition](https://github.com/superflyad/Developer-handbook/releases/latest) · [Contribute a correction](../CONTRIBUTING.md)

</section>
