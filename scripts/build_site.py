#!/usr/bin/env python3
"""Build the searchable Developer Handbook website with MkDocs Material."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

import yaml


ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "SUMMARY.md"
BUILD = ROOT / "build"
STAGING = BUILD / "site-src"
OUTPUT = BUILD / "site"
CONFIG = BUILD / "mkdocs.generated.yml"
PROJECT_URL = "https://github.com/superflyad/Developer-handbook"
SITE_URL = "https://superflyad.github.io/Developer-handbook/"
RAW_SOURCE_URL = "https://raw.githubusercontent.com/superflyad/Developer-handbook"

SECTION = re.compile(r"^## (?P<title>.+?)\s*$")
LINK = re.compile(r"^\s*(?:[-*]|\d+\.)\s+\[(?P<title>[^]]+)]\((?P<target>[^)]+)\)")
INLINE_LINK = re.compile(
    r"(?<!!)"
    r"(?P<prefix>\[[^]]+]\()"
    r"(?P<destination>[^)]+)"
    r"(?P<suffix>\))"
)

COMMUNITY_PAGES = [
    ("Contributing", "CONTRIBUTING.md"),
    ("Agent Answer Evaluation", "AGENT_EVALUATION.md"),
    ("Governance", "GOVERNANCE.md"),
    ("Support", "SUPPORT.md"),
    ("Security", "SECURITY.md"),
    ("Code of Conduct", "CODE_OF_CONDUCT.md"),
    ("Changelog", "CHANGELOG.md"),
    ("Authors and Contributors", "AUTHORS.md"),
]


def local_path(destination: str) -> Path | None:
    """Resolve a local Markdown destination from SUMMARY.md."""
    destination = destination.strip()
    parsed = urlsplit(unquote(destination))
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    candidate = (ROOT / parsed.path).resolve()
    try:
        candidate.relative_to(ROOT)
    except ValueError:
        return None
    return candidate


def summary_navigation() -> tuple[list[dict[str, object]], list[Path]]:
    """Return MkDocs navigation and every source referenced by SUMMARY.md."""
    sections: list[tuple[str, list[dict[str, str]]]] = []
    sources: list[Path] = []
    current: tuple[str, list[dict[str, str]]] | None = None

    for line in SUMMARY.read_text(encoding="utf-8").splitlines():
        if match := SECTION.match(line):
            current = (match.group("title"), [])
            sections.append(current)
            continue
        if not current or not (match := LINK.match(line)):
            continue
        source = local_path(match.group("target"))
        if source is None or source.suffix.lower() != ".md":
            continue
        if not source.is_file():
            raise FileNotFoundError(f"SUMMARY links to missing source: {source}")
        relative = source.relative_to(ROOT).as_posix()
        current[1].append({match.group("title"): relative})
        sources.append(source)

    if len(sources) != 137:
        raise ValueError(
            f"expected 137 Markdown sources in SUMMARY.md, found {len(sources)}"
        )
    if len(set(sources)) != len(sources):
        raise ValueError("SUMMARY.md contains duplicate website sources")

    navigation: list[dict[str, object]] = [{"Home": "index.md"}]
    for title, entries in sections:
        if title == "Handbook":
            entries.insert(0, {"Complete Table of Contents": "SUMMARY.md"})
        navigation.append({title: entries})
    navigation.append(
        {
            "Community": [
                {title: path}
                for title, path in COMMUNITY_PAGES
            ]
        }
    )
    return navigation, sources


def staged_text(source: Path) -> str:
    """Return source text adjusted only for the staged website tree."""
    text = source.read_text(encoding="utf-8")

    def replace(match: re.Match[str]) -> str:
        destination = match.group("destination").strip()
        parsed = urlsplit(unquote(destination))
        if parsed.scheme or parsed.netloc or not parsed.path:
            return match.group(0)
        target = (source.parent / parsed.path).resolve()
        try:
            relative = target.relative_to(ROOT)
        except ValueError:
            return match.group(0)
        if target.suffix.lower() == ".md":
            return match.group(0)
        if not target.exists():
            return match.group(0)
        url = f"{PROJECT_URL}/blob/main/{quote(relative.as_posix())}"
        if parsed.fragment:
            url += f"#{parsed.fragment}"
        return f"{match.group('prefix')}{url}{match.group('suffix')}"

    text = INLINE_LINK.sub(replace, text)
    return text.replace(
        "](LICENSE)", f"]({PROJECT_URL}/blob/main/LICENSE)"
    ).replace(
        "](CITATION.cff)", f"]({PROJECT_URL}/blob/main/CITATION.cff)"
    )


def chapter_description(markdown: str) -> str:
    """Derive search and sharing copy from a chapter's opening paragraph."""
    after_title = markdown.partition("\n")[2]
    for block in after_title.split("\n\n"):
        paragraph = " ".join(block.splitlines()).strip()
        if not paragraph or paragraph.startswith(("#", ">", "-", "|", "```", "<")):
            continue
        paragraph = re.sub(r"\[([^]]+)]\([^)]+\)", r"\1", paragraph)
        paragraph = paragraph.replace("`", "").replace("*", "")
        if len(paragraph) > 180:
            paragraph = paragraph[:181].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"
        return paragraph
    raise ValueError("chapter has no opening paragraph")


def copy_source(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    content = staged_text(source)
    if source.is_relative_to(ROOT / "handbook"):
        metadata = yaml.safe_dump(
            {"description": chapter_description(content)},
            allow_unicode=True,
        )
        content = f"---\n{metadata}---\n\n{content}"
    destination.write_text(content, encoding="utf-8")


def prepare_sources(summary_sources: list[Path]) -> None:
    """Create an isolated MkDocs input tree from canonical repository sources."""
    if STAGING.exists():
        shutil.rmtree(STAGING)
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    STAGING.mkdir(parents=True)

    # The authored welcome page lives one level below the repository root.
    # Rebase its local links when it becomes the staged website index.
    home = staged_text(ROOT / "site" / "home.md").replace("](../", "](")
    (STAGING / "index.md").write_text(home, encoding="utf-8")
    copy_source(SUMMARY, STAGING / "SUMMARY.md")
    for source in summary_sources:
        copy_source(source, STAGING / source.relative_to(ROOT))
    for _, relative in COMMUNITY_PAGES:
        source = ROOT / relative
        copy_source(source, STAGING / relative)

    asset_destination = STAGING / "assets" / "social-preview.png"
    asset_destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "assets" / "social-preview.png", asset_destination)
    shutil.copy2(ROOT / "assets" / "favicon.svg", STAGING / "assets" / "favicon.svg")
    (STAGING / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n",
        encoding="utf-8",
    )


def write_config(navigation: list[dict[str, object]]) -> None:
    """Write a deterministic generated MkDocs configuration."""
    config = {
        "site_name": "The Developer Handbook",
        "site_description": (
            "A systems-first guide to Unix, Git, networking, containers, "
            "cloud architecture, system design, and production debugging."
        ),
        "site_author": "Michael Adeniken and contributors",
        "site_url": SITE_URL,
        "repo_name": "superflyad/Developer-handbook",
        "repo_url": PROJECT_URL,
        "edit_uri": "edit/main/",
        "copyright": (
            "Copyright © 2026 Michael Adeniken · Published under the MIT License"
        ),
        "docs_dir": str(STAGING),
        "site_dir": str(OUTPUT),
        "use_directory_urls": True,
        "strict": True,
        "validation": {"links": {"anchors": "warn"}},
        "theme": {
            "name": "material",
            "custom_dir": str(ROOT / "site" / "overrides"),
            "language": "en",
            "icon": {"logo": "material/book-open-page-variant"},
            "favicon": "assets/favicon.svg",
            "features": [
                "announce.dismiss",
                "content.action.edit",
                "content.code.annotate",
                "content.code.copy",
                "navigation.footer",
                "navigation.indexes",
                "navigation.instant",
                "navigation.instant.prefetch",
                "navigation.sections",
                "navigation.top",
                "navigation.tracking",
                "search.highlight",
                "search.share",
                "search.suggest",
                "toc.follow",
            ],
            "palette": [
                {
                    "media": "(prefers-color-scheme: light)",
                    "scheme": "default",
                    "primary": "custom",
                    "accent": "custom",
                    "toggle": {
                        "icon": "material/weather-night",
                        "name": "Switch to dark mode",
                    },
                },
                {
                    "media": "(prefers-color-scheme: dark)",
                    "scheme": "slate",
                    "primary": "custom",
                    "accent": "custom",
                    "toggle": {
                        "icon": "material/weather-sunny",
                        "name": "Switch to light mode",
                    },
                },
            ],
        },
        "plugins": [
            {
                "search": {
                    "lang": "en",
                    "separator": r"[\s\-\.]+",
                }
            }
        ],
        "markdown_extensions": [
            "abbr",
            "admonition",
            "attr_list",
            "def_list",
            "md_in_html",
            "tables",
            {"toc": {"permalink": True, "toc_depth": 3}},
            "pymdownx.details",
            "pymdownx.inlinehilite",
            "pymdownx.keys",
            "pymdownx.smartsymbols",
            "pymdownx.superfences",
            {"pymdownx.highlight": {"anchor_linenums": True}},
            {"pymdownx.tasklist": {"custom_checkbox": True}},
        ],
        "extra_css": ["styles/site.css"],
        "extra": {
            "generator": False,
            "social": [
                {
                    "icon": "fontawesome/brands/github",
                    "link": "https://github.com/superflyad",
                    "name": "Michael Adeniken on GitHub",
                }
            ],
        },
        "nav": navigation,
    }
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(
        yaml.safe_dump(config, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )


def write_agent_index(navigation: list[dict[str, object]], revision: str | None) -> None:
    """Publish a compact index pointing agents to canonical Markdown sources."""
    source_url = f"{RAW_SOURCE_URL}/{revision or 'main'}"
    source_context = (
        f"These Markdown links use website source revision `{revision}`."
        if revision
        else "This build has no Git revision. The Markdown links follow the live main branch."
    )
    lines = [
        "# The Developer Handbook",
        "",
        "> A systems-first software engineering handbook.",
        "",
        "This file is a navigation aid. The linked Markdown chapters are the source of truth.",
        "Check their references for version-sensitive behavior and preserve stated limits in summaries.",
        source_context,
        "",
        f"- [Reader website]({SITE_URL})",
        f"- [How to use the handbook]({source_url}/HOW_TO_USE_THIS_HANDBOOK.md)",
        f"- [Complete table of contents]({source_url}/SUMMARY.md)",
    ]
    for section in navigation[1:]:
        section_title, entries = next(iter(section.items()))
        lines.extend(("", f"## {section_title}", ""))
        for entry in entries:
            title, path = next(iter(entry.items()))
            if path in {"SUMMARY.md", "AGENT_EVALUATION.md"}:
                continue
            lines.append(f"- [{title}]({source_url}/{quote(path, safe='/')})")
    (OUTPUT / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_build_revision() -> tuple[Path, str | None]:
    """Identify the checkout used to build the website."""
    revision = None
    if (ROOT / ".git").exists():
        revision = subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            text=True,
        ).strip()

    path = OUTPUT / "site-build.json"
    path.write_text(
        json.dumps({"source_revision": revision}, indent=2) + "\n",
        encoding="utf-8",
    )
    return path, revision


def build() -> None:
    navigation, sources = summary_navigation()
    prepare_sources(sources)
    style_destination = STAGING / "styles" / "site.css"
    style_destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "styles" / "site.css", style_destination)
    write_config(navigation)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "mkdocs",
            "build",
            "--config-file",
            str(CONFIG),
            "--strict",
        ],
        cwd=ROOT,
        check=True,
    )
    revision_record, revision = write_build_revision()
    write_agent_index(navigation, revision)
    index = OUTPUT / "index.html"
    search = OUTPUT / "search" / "search_index.json"
    favicon = OUTPUT / "assets" / "favicon.svg"
    agent_index = OUTPUT / "llms.txt"
    robots = OUTPUT / "robots.txt"
    sitemap = OUTPUT / "sitemap.xml"
    required_files = (index, search, favicon, agent_index, robots, sitemap, revision_record)
    if not all(path.is_file() for path in required_files):
        raise RuntimeError("website build did not produce its required files")
    print(
        f"Built searchable website from {len(sources) + len(COMMUNITY_PAGES) + 2} "
        f"Markdown pages in {OUTPUT}"
    )


if __name__ == "__main__":
    build()
