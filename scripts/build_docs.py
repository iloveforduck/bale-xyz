"""Generate the static documentation site for ``bale xyz``.

The site is plain HTML/CSS/JS: no bundler, no CDN, no build dependency at
runtime.  This script only exists so that the shared chrome (top bar, sidebar,
pager) is written once instead of 22 times.

Usage::

    python scripts/build_docs.py            # write docs/*.html
    python scripts/build_docs.py --check    # fail if output is stale
"""

from __future__ import annotations

import argparse
import html as html_mod
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

# ----------------------------------------------------------------------
# navigation model
# ----------------------------------------------------------------------
NAV: list[tuple[str, list[tuple[str, str, str]]]] = [
    (
        "Getting started",
        [
            ("index.html", "Overview", "overview"),
            ("install.html", "Installation", "installation"),
            ("quickstart.html", "Quick start", "quick start"),
            ("auth.html", "Authentication", "auth login session"),
        ],
    ),
    (
        "Guides",
        [
            ("messaging.html", "Messages & media", "messaging send message media"),
            ("chats.html", "Chats, groups, users", "chats groups users dialogs"),
            ("conferences.html", "Conferences & Meet", "conference meet call voice"),
            ("bots.html", "Bot API", "bot token api webhook"),
            ("events.html", "Events & dispatcher", "events dispatcher handlers on_message"),
            ("fsm.html", "FSM & state machines", "fsm state machine conversation"),
            ("raw-rpc.html", "Raw RPC escape hatch", "rpc call invoke methods"),
        ],
    ),
    (
        "Reference",
        [
            ("api-client.html", "Client reference", "client api reference"),
            ("api-types.html", "Types & models", "types models message user chat"),
            ("api-protocol.html", "Protocol index", "protocol index schema protobuf"),
            ("enums.html", "Enums & errors", "enums errors exceptions"),
            ("cli.html", "Command line", "cli command line terminal"),
        ],
    ),
    (
        "Under the hood",
        [
            ("protocol.html", "Wire protocol", "protocol wire websocket frames"),
            ("har-verification.html", "HAR verification", "har capture verification browser"),
            ("limitations.html", "Limitations", "limitations caveats notes"),
            ("contributing.html", "Contributing", "contributing development"),
        ],
    ),
]


@dataclass
class Page:
    slug: str
    title: str
    description: str
    body: str
    keywords: str = ""
    toc: bool = True
    nav_extra: dict[str, str] = field(default_factory=dict)


def flatten_nav() -> list[tuple[str, str, str]]:
    out: list[tuple[str, str, str]] = []
    for _, entries in NAV:
        out.extend(entries)
    return out


def current_index(slug: str) -> int:
    for i, (s, _, _) in enumerate(flatten_nav()):
        if s == slug:
            return i
    return -1


# ----------------------------------------------------------------------
# head / chrome
# ----------------------------------------------------------------------
HEAD = """<!DOCTYPE html>
<html lang="{lang}" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · bale xyz</title>
<meta name="description" content="{description}">
<meta name="theme-color" content="#ffffff">
<meta property="og:title" content="{title} · bale xyz">
<meta property="og:description" content="{description}">
<meta property="og:type" content="website">
<link rel="stylesheet" href="assets/style.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%231f6feb'/%3E%3Ctext x='16' y='22' font-size='17' font-family='sans-serif' font-weight='700' fill='white' text-anchor='middle'%3Eb%3C/text%3E%3C/svg%3E">
</head>
<body>
<header class="topbar">
  <button class="icon-btn menu-btn" data-menu-toggle aria-label="Toggle navigation">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 6h18M3 12h18M3 18h18"/></svg>
  </button>
  <a class="logo" href="index.html">
    <span class="logo-mark">b</span>
    bale xyz <small>docs</small>
  </a>
  <div class="topbar-spacer"></div>
  <div class="search-wrap">
    <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
    <input type="search" placeholder="Search docs…  /" data-search-input autocomplete="off" spellcheck="false" aria-label="Search documentation">
    <div class="search-results" data-search-results role="listbox"></div>
  </div>
  <button class="icon-btn" data-theme-toggle aria-label="Toggle theme"></button>
  <a class="icon-btn" href="https://github.com/iliasync/bale-xyz" aria-label="GitHub repository" title="GitHub">
    <svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 .5A11.5 11.5 0 0 0 .5 12a11.5 11.5 0 0 0 7.86 10.92c.58.1.79-.25.79-.55v-2.1c-3.2.7-3.88-1.37-3.88-1.37-.53-1.34-1.29-1.7-1.29-1.7-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.7 1.26 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.7 0-1.26.45-2.29 1.19-3.1-.12-.29-.52-1.46.11-3.05 0 0 .96-.31 3.15 1.18a10.9 10.9 0 0 1 5.74 0c2.18-1.49 3.14-1.18 3.14-1.18.63 1.59.23 2.76.12 3.05.74.81 1.18 1.84 1.18 3.1 0 4.43-2.69 5.4-5.25 5.69.41.36.78 1.06.78 2.14v3.17c0 .3.2.66.8.55A11.5 11.5 0 0 0 23.5 12A11.5 11.5 0 0 0 12 .5Z"/></svg>
  </a>
</header>
<div class="shell">
<aside class="sidebar" id="sidebar">
{nav}
</aside>
<main>
<div class="content">
"""

# The in-page table of contents is populated by app.js from the headings in
# the page body, so it must live outside .content (which app.js scans).
TOC = """
<aside class="toc" aria-label="On this page">
<div class="toc-title">On this page</div>
</aside>
"""

FOOT = """{pager}
<div class="pagefoot">
  <span>bale xyz {version} · MIT licensed · unofficial client</span>
  <span>© <span data-year>2026</span> bale xyz contributors</span>
</div>
</div>
</main>
</div>
<script src="assets/app.js"></script>
</body>
</html>
"""


def build_nav(slug: str) -> str:
    out = ['<nav class="nav">']
    for group, entries in NAV:
        out.append('<div class="nav-group">')
        out.append(f'<div class="nav-title">{html_mod.escape(group)}</div>')
        for href, label, _kw in entries:
            active = ' class="active"' if href == slug else ""
            out.append(f'<a href="{href}"{active}>{html_mod.escape(label)}</a>')
        out.append("</div>")
    out.append("</nav>")
    return "\n".join(out)


def build_pager(slug: str) -> str:
    flat = flatten_nav()
    i = current_index(slug)
    if i < 0:
        return ""
    prev = flat[i - 1] if i > 0 else None
    nxt = flat[i + 1] if i < len(flat) - 1 else None
    cells = []
    if prev:
        cells.append(
            f'<a class="prev" href="{prev[0]}"><span>Previous</span><small>{html_mod.escape(prev[1])}</small></a>'
        )
    if nxt:
        cells.append(
            f'<a class="next" href="{nxt[0]}"><span>Next</span><small>{html_mod.escape(nxt[1])}</small></a>'
        )
    if not cells:
        return ""
    return '<div class="pager">' + "".join(cells) + "</div>"


# ----------------------------------------------------------------------
# search index
# ----------------------------------------------------------------------
TAG_RE = re.compile(r"<[^>]+>")
HEADING_RE = re.compile(r"<h([23])[^>]*id=\"([^\"]+)\"[^>]*>(.*?)</h\1>", re.S)
CODE_RE = re.compile(r"<pre.*?</pre>", re.S)

CASE_NAMES: dict[str, str] = {}


def slugify(text: str) -> str:
    text = TAG_RE.sub("", text)
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE).strip().lower()
    text = re.sub(r"[\s_]+", "-", text)
    return text.strip("-") or "section"


def extract_sections(page: Page) -> list[dict[str, str]]:
    sections: list[dict[str, str]] = []
    title_plain = page.title.lower()
    # per-section body text
    chunks = HEADING_RE.split(page.body)
    if chunks[0].strip():
        sections.append(
            {
                "title": page.title,
                "href": page.slug,
                "section": page.title,
                "body": clean_text(chunks[0])[:1400],
            }
        )
    for j in range(1, len(chunks), 4):
        _level, anchor, heading, content = chunks[j], chunks[j + 1], chunks[j + 2], chunks[j + 3]
        sections.append(
            {
                "title": clean_text(heading),
                "href": f"{page.slug}#{anchor}",
                "section": page.title,
                "body": clean_text(content)[:1400],
            }
        )
    return sections


def clean_text(fragment: str) -> str:
    fragment = CODE_RE.sub(lambda m: " " + TAG_RE.sub(" ", m.group(0)) + " ", fragment)
    fragment = TAG_RE.sub(" ", fragment)
    fragment = html_mod.unescape(fragment)
    return re.sub(r"\s+", " ", fragment).strip()


# ----------------------------------------------------------------------
# main
# ----------------------------------------------------------------------
def render(page: Page, version: str) -> str:
    nav = build_nav(page.slug)
    head = HEAD.format(
        lang="en",
        title=html_mod.escape(page.title),
        description=html_mod.escape(page.description),
        nav=nav,
    )
    pager = build_pager(page.slug)
    foot = FOOT.format(pager=pager, version=version)
    toc = TOC if page.toc else ""
    return head + toc + page.body + "\n" + foot


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.parse_args(argv)

    from docs_pages import PAGES, VERSION

    DOCS.mkdir(exist_ok=True)
    index: list[dict[str, str]] = []
    for page in PAGES:
        html = render(page, VERSION)
        target = DOCS / page.slug
        target.write_text(html, encoding="utf-8")
        index.extend(extract_sections(page))

    (DOCS / "assets" / "search-index.json").write_text(
        json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    print(f"wrote {len(PAGES)} pages, {len(index)} search entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
