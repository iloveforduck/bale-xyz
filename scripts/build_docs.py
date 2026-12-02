"""Generate the bilingual static documentation site for ``bale xyz``.

The site is plain HTML/CSS/JS: no bundler, no CDN, no build dependency at
runtime.  This script only exists so that the shared chrome (top bar, sidebar,
pager) is written once instead of 40 times.

Two locales are produced from the same page list:

* English pages live at the site root (``docs/index.html``) and keep the
  URLs they have always had, so existing links never break.
* Persian pages live under ``docs/fa/`` (``docs/fa/index.html``) and render
  right-to-left.

Each locale gets its own search index, because the ranking is done on the
translated text.

Usage::

    python scripts/build_docs.py            # write docs/*.html and docs/fa/*.html
    python scripts/build_docs.py --check    # fail if output is stale
"""

from __future__ import annotations

import argparse
import html as html_mod
import json
import re
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

# ----------------------------------------------------------------------
# locales
# ----------------------------------------------------------------------


@dataclass(frozen=True)
class Locale:
    """One rendered language of the site."""

    code: str
    dir: str
    label: str
    #: Where the pages of this locale live, relative to ``docs/``.
    folder: str
    #: Prefix applied to every link so the other locale can be reached.
    link_prefix: str
    #: The prefix the *other* locale uses.
    other_prefix: str

    @property
    def is_root(self) -> bool:
        return self.folder == ""


EN = Locale(
    code="en",
    dir="ltr",
    label="English",
    folder="",
    link_prefix="",
    other_prefix="fa/",
)

FA = Locale(
    code="fa",
    dir="rtl",
    label="فارسی",
    folder="fa",
    link_prefix="fa/",
    other_prefix="",
)

LOCALES = (EN, FA)


def page_href(source: Locale, target: Locale, slug: str) -> str:
    """URL of ``slug`` in ``target``, relative to a page in ``source``.

    English pages sit at the docs root and Persian pages in ``docs/fa/``.
    Keeping every link document-relative (never root-relative) means the site
    works both from a filesystem and from a GitHub Pages project path such as
    ``https://iloveforduck.github.io/bale-xyz/``.
    """
    if source.code == target.code:
        return slug
    if source.is_root:
        return f"fa/{slug}"
    return f"../{slug}"


# ----------------------------------------------------------------------
# navigation model
# ----------------------------------------------------------------------
# Each entry is (slug, english label, persian label, search keywords).
# The slug is shared by both locales: ``index.html`` in English and
# ``fa/index.html`` in Persian, so anchors keep matching across languages.

NAV: list[tuple[str, str, str, list[tuple[str, str, str]]]] = [
    (
        "Getting started",
        "شروع",
        [
            ("index.html", "Overview", "نمای کلی", "overview bale xyz introduction"),
            ("install.html", "Installation", "نصب", "pip install setup requirements wheel"),
            ("quickstart.html", "Quick start", "شروع سریع", "quickstart hello world example"),
            ("auth.html", "Authentication", "احراز هویت", "login session jwt phone sms two factor bot token"),
        ],
    ),
    (
        "Guides",
        "راهنماها",
        [
            ("messaging.html", "Messages & media", "پیام‌ها و رسانه", "messaging send message media"),
            ("chats.html", "Chats, groups, users", "گفتگوها، گروه‌ها، کاربران", "chats groups users dialogs"),
            ("conferences.html", "Conferences & Meet", "کنفرانس و میت", "conference meet call voice"),
            ("bots.html", "Bot API", "ربات API", "bot token api webhook"),
            ("events.html", "Events & dispatcher", "رویدادها و دیسپچر", "events dispatcher handlers on_message"),
            ("fsm.html", "FSM & state machines", "ماشین حالت و FSM", "fsm state machine conversation"),
            ("raw-rpc.html", "Raw RPC escape hatch", "دسترسی خام به RPC", "rpc call invoke methods"),
        ],
    ),
    (
        "Reference",
        "مرجع",
        [
            ("api-client.html", "Client reference", "مرجع کلاس Client", "client api reference methods signatures"),
            ("api-types.html", "Types & models", "تایپ‌ها و مدل‌ها", "types models message user chat"),
            ("api-protocol.html", "Protocol index", "ایندکس پروتکل", "protocol index schema protobuf"),
            ("enums.html", "Enums & errors", "انوم‌ها و خطاها", "enums errors exceptions"),
            ("cli.html", "Command line", "خط فرمان", "cli command line terminal"),
        ],
    ),
    (
        "Under the hood",
        "زیر هود",
        [
            ("protocol.html", "Wire protocol", "پروتکل روی شبکه", "protocol wire websocket frames"),
            ("har-verification.html", "HAR verification", "راستی‌آزمایی HAR", "har capture verification browser"),
            ("limitations.html", "Limitations", "محدودیت‌ها", "limitations caveats notes"),
            ("contributing.html", "Contributing", "مشارکت در توسعه", "contributing development"),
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

    # Persian translation.  ``title`` and ``description`` fall back to the
    # English ones when a translation has not been written yet.
    title_fa: str = ""
    description_fa: str = ""
    body_fa: str = ""
    keywords_fa: str = ""


def nav_for(locale: Locale) -> list[tuple[str, list[tuple[str, str, str]]]]:
    """Return the navigation for a locale, with labels already translated."""
    out: list[tuple[str, list[tuple[str, str, str]]]] = []
    for group_en, group_fa, entries in NAV:
        title = group_en if locale.code == "en" else group_fa
        rendered: list[tuple[str, str, str]] = []
        for slug, label_en, label_fa, kw in entries:
            label = label_en if locale.code == "en" else label_fa
            rendered.append((slug, label, kw))
        out.append((title, rendered))
    return out


def flatten_nav(locale: Locale) -> list[tuple[str, str, str]]:
    out: list[tuple[str, str, str]] = []
    for _, entries in nav_for(locale):
        out.extend(entries)
    return out


def current_index(locale: Locale, slug: str) -> int:
    for i, (s, _, _) in enumerate(flatten_nav(locale)):
        if s == slug:
            return i
    return -1


# ----------------------------------------------------------------------
# head / chrome
# ----------------------------------------------------------------------

HEAD = """<!DOCTYPE html>
<html lang="{lang}" dir="{dir}" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · bale xyz</title>
<meta name="description" content="{description}">
<meta name="theme-color" content="#ffffff">
<meta property="og:title" content="{title} · bale xyz">
<meta property="og:description" content="{description}">
<meta property="og:type" content="website">
<meta name="robots" content="index,follow">
<link rel="alternate" hreflang="en" href="{href_en}">
<link rel="alternate" hreflang="fa" href="{href_fa}">
<link rel="alternate" hreflang="x-default" href="{href_en}">
<link rel="stylesheet" href="{asset_prefix}assets/style.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%231f6feb'/%3E%3Ctext x='16' y='22' font-size='17' font-family='sans-serif' font-weight='700' fill='white' text-anchor='middle'%3Eb%3C/text%3E%3C/svg%3E">
</head>
<body>
<header class="topbar">
  <button class="icon-btn menu-btn" data-menu-toggle aria-label="{menu_label}">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 6h18M3 12h18M3 18h18"/></svg>
  </button>
  <a class="logo" href="{home}">
    <span class="logo-mark">b</span>
    bale xyz <small>docs</small>
  </a>
  <div class="topbar-spacer"></div>
  <div class="lang-switch" role="group" aria-label="{lang_label}">
{lang_links}
  </div>
  <div class="search-wrap">
    <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
    <input type="search" placeholder="{search_placeholder}" data-search-input autocomplete="off" spellcheck="false" aria-label="{search_label}">
    <div class="search-results" data-search-results role="listbox"></div>
  </div>
  <button class="icon-btn" data-theme-toggle aria-label="Toggle theme"></button>
  <a class="icon-btn" href="https://github.com/iloveforduck/bale-xyz" aria-label="GitHub repository" title="GitHub">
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
<aside class="toc" aria-label="{toc_label}">
<div class="toc-title">{toc_label}</div>
</aside>
"""

FOOT = """{pager}
<div class="pagefoot">
  <span>bale xyz {version} · MIT licensed · unofficial client</span>
  <span>© <span data-year>2026</span> bale xyz contributors</span>
</div>
</div>
{toc}
</main>
</div>
<script src="{asset_prefix}assets/app.js"></script>
</body>
</html>
"""


# ----------------------------------------------------------------------
# chrome builders
# ----------------------------------------------------------------------

CHROME_TEXT = {
    "en": {
        "menu_label": "Toggle navigation",
        "search_placeholder": "Search docs…  /",
        "search_label": "Search documentation",
        "lang_label": "Language",
        "toc_label": "On this page",
        "prev": "Previous",
        "next": "Next",
    },
    "fa": {
        "menu_label": "نمایش فهرست",
        "search_placeholder": "جستجو در مستندات…  /",
        "search_label": "جستجو در مستندات",
        "lang_label": "زبان",
        "toc_label": "در این صفحه",
        "prev": "قبلی",
        "next": "بعدی",
    },
}


def build_nav(locale: Locale, slug: str) -> str:
    out = ['<nav class="nav">']
    for group, entries in nav_for(locale):
        out.append('<div class="nav-group">')
        out.append(f'<div class="nav-title">{html_mod.escape(group)}</div>')
        for href, label, _kw in entries:
            active = ' class="active"' if href == slug else ""
            out.append(
                f'<a href="{href}"{active}>{html_mod.escape(label)}</a>'
            )
        out.append("</div>")
    out.append("</nav>")
    return "\n".join(out)


def build_pager(locale: Locale, slug: str) -> str:
    flat = flatten_nav(locale)
    i = current_index(locale, slug)
    if i < 0:
        return ""
    text = CHROME_TEXT[locale.code]
    prev = flat[i - 1] if i > 0 else None
    nxt = flat[i + 1] if i < len(flat) - 1 else None
    cells = []
    if prev:
        cells.append(
            f'<a class="prev" href="{prev[0]}">'
            f'<span>{html_mod.escape(text["prev"])}</span>'
            f"<small>{html_mod.escape(prev[1])}</small></a>"
        )
    if nxt:
        cells.append(
            f'<a class="next" href="{nxt[0]}">'
            f'<span>{html_mod.escape(text["next"])}</span>'
            f"<small>{html_mod.escape(nxt[1])}</small></a>"
        )
    if not cells:
        return ""
    return '<div class="pager">' + "".join(cells) + "</div>"


def build_lang_links(locale: Locale, slug: str) -> str:
    """Render the EN | فارسی switcher, pointing at the same page."""
    out = []
    for other in LOCALES:
        href = page_href(locale, other, slug)
        if other.code == locale.code:
            out.append(f'<a class="active" href="{href}" aria-current="true">{other.label}</a>')
        else:
            out.append(f'<a href="{href}">{other.label}</a>')
    return "\n".join(out)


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


def extract_sections(page: Page, locale: Locale) -> list[dict[str, str]]:
    sections: list[dict[str, str]] = []
    title = page.title if locale.code == "en" else (page.title_fa or page.title)
    body = page.body if locale.code == "en" else (page.body_fa or page.body)
    # per-section body text
    chunks = HEADING_RE.split(body)
    if chunks[0].strip():
        sections.append(
            {
                "title": title,
                "href": f"{locale.link_prefix}{page.slug}",
                "section": title,
                "body": clean_text(chunks[0])[:1400],
            }
        )
    for j in range(1, len(chunks), 4):
        _level, anchor, heading, content = chunks[j], chunks[j + 1], chunks[j + 2], chunks[j + 3]
        sections.append(
            {
                "title": clean_text(heading),
                "href": f"{locale.link_prefix}{page.slug}#{anchor}",
                "section": title,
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


def render(page: Page, locale: Locale, version: str) -> str:
    text = CHROME_TEXT[locale.code]
    title = page.title if locale.code == "en" else (page.title_fa or page.title)
    description = (
        page.description if locale.code == "en" else (page.description_fa or page.description)
    )
    body = page.body if locale.code == "en" else (page.body_fa or page.body)
    # Assets are copied into each locale's own assets/ folder, so they are
    # addressed relative to the page with no locale prefix at all.
    asset_prefix = ""

    # Each alternate points at the same slug in the other locale, expressed
    # relative to the page that carries the tag.
    href_en = page_href(locale, EN, page.slug)
    href_fa = page_href(locale, FA, page.slug)

    head = HEAD.format(
        lang=locale.code,
        dir=locale.dir,
        title=html_mod.escape(title),
        description=html_mod.escape(description),
        nav=build_nav(locale, page.slug),
        asset_prefix=asset_prefix,
        home="index.html",
        href_en=href_en,
        href_fa=href_fa,
        menu_label=html_mod.escape(text["menu_label"]),
        search_placeholder=html_mod.escape(text["search_placeholder"]),
        search_label=html_mod.escape(text["search_label"]),
        lang_label=html_mod.escape(text["lang_label"]),
        lang_links=build_lang_links(locale, page.slug),
    )
    pager = build_pager(locale, page.slug)
    # The TOC is a sibling of .content, not a child.  app.js scans
    # ".content h2[id]" to build it, and keeping it outside the article stops
    # the sticky column from floating over the text while scrolling.
    toc = TOC.format(toc_label=html_mod.escape(text["toc_label"])) if page.toc else ""
    foot = FOOT.format(
        pager=pager, version=version, asset_prefix=asset_prefix, toc=toc
    )
    return head + body + "\n" + foot


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)

    from docs_pages import PAGES, VERSION

    DOCS.mkdir(exist_ok=True)
    total_pages = 0
    total_entries = 0
    stale: list[str] = []

    def write_or_check(target: Path, content: str) -> None:
        """Write ``content`` to ``target``, or record it if stale in --check."""
        if args.check:
            if not target.exists() or target.read_text(encoding="utf-8") != content:
                stale.append(str(target.relative_to(ROOT)))
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")

    for locale in LOCALES:
        out_dir = DOCS / locale.folder if locale.folder else DOCS
        out_dir.mkdir(parents=True, exist_ok=True)
        index: list[dict[str, str]] = []
        for page in PAGES:
            html = render(page, locale, VERSION)
            write_or_check(out_dir / page.slug, html)
            index.extend(extract_sections(page, locale))
        total_pages += len(PAGES)
        total_entries += len(index)

        write_or_check(
            out_dir / "assets" / "search-index.json",
            json.dumps(index, ensure_ascii=False, separators=(",", ":")),
        )

        # Each locale serves its own CSS/JS so every document-relative asset
        # URL resolves without knowing which locale it lives in.
        for asset in ("style.css", "app.js"):
            source = DOCS / "assets" / asset
            if source == out_dir / "assets" / asset:
                continue
            if not source.exists():
                stale.append(f"missing source asset: {source.relative_to(ROOT)}")
            elif args.check:
                target = out_dir / "assets" / asset
                if not target.exists() or target.read_bytes() != source.read_bytes():
                    stale.append(str(target.relative_to(ROOT)))
            else:
                shutil.copy2(source, out_dir / "assets" / asset)

    if args.check:
        if stale:
            print(f"{len(stale)} stale file(s):")
            for name in stale:
                print("  -", name)
            return 1
        print("docs are up to date")
        return 0

    print(
        f"wrote {total_pages} pages across {len(LOCALES)} locales, "
        f"{total_entries} search entries"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
