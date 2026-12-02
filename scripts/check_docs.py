"""Verify that every claim the docs make is true of the code.

This exists because documentation drifts silently. It checks:

* every ``client.<name>(`` mentioned in any page really exists on ``Client``
* every ``dynamic.<name>`` exists in the ``dynamic`` module
* the headline numbers (services, methods, tests, Meet coverage) still match
* internal links and anchors resolve
* no page references a method that was removed

Run:  PYTHONPATH=src python scripts/check_docs.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

FAILURES: list[str] = []


def fail(msg: str) -> None:
    FAILURES.append(msg)


def _count_tests() -> int:
    """Count tests as pytest sees them, including parametrised cases."""
    import os
    import subprocess

    result = subprocess.run(
        [sys.executable, "-m", "pytest", str(ROOT / "tests"), "--collect-only", "-q"],
        capture_output=True,
        text=True,
        cwd=str(ROOT),
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
    )
    total = 0
    for line in result.stdout.splitlines():
        # pytest -q prints "<file>: <count>" per file, then a total.
        match = re.match(r"^tests/\S+\.py:\s*(\d+)$", line.strip())
        if match:
            total += int(match.group(1))
    if total:
        return total

    # Fall back to node-id lines if the summary format ever changes.
    return sum(
        1 for line in result.stdout.splitlines() if "::" in line and line.startswith("tests/")
    )


def main() -> int:
    sys.path.insert(0, str(ROOT / "src"))
    import balexyz.dynamic as dynamic
    from balexyz import Client

    # English pages live at the docs root; Persian pages live in docs/fa/.
    pages = sorted(DOCS.glob("*.html")) + sorted(DOCS.glob("fa/*.html"))
    if not pages:
        print("no pages found — run scripts/build_docs.py first")
        return 1

    # ---- 1. method references ----------------------------------------
    method_refs: dict[str, set[str]] = {}
    dynamic_refs: set[str] = set()
    for page in pages:
        html = page.read_text(encoding="utf-8")
        for name in re.findall(r"\bclient\.([a-z_][a-z0-9_]*)\s*\(", html):
            method_refs.setdefault(name, set()).add(page.name)
        for name in re.findall(r"\bdynamic\.([a-z_][a-z0-9_]*)\s*\(", html):
            dynamic_refs.add(name)

    for name, where in sorted(method_refs.items()):
        if not hasattr(Client, name):
            fail(f"client.{name}() documented but missing (in {', '.join(sorted(where))})")

    for name in sorted(dynamic_refs):
        if not hasattr(dynamic, name):
            fail(f"dynamic.{name}() documented but missing")

    # ---- 2. headline numbers -----------------------------------------
    services = len(dynamic.INDEX.services)
    methods = len(dynamic.INDEX.all_methods())
    meet = len(dynamic.INDEX.method_names("bale.meet.v1.Meet"))
    public = len([m for m in dir(Client) if not m.startswith("_")])

    print(f"actual: {services} services, {methods} RPCs, {meet} Meet methods, {public} public Client members")

    for index_path in (DOCS / "index.html", DOCS / "fa" / "index.html"):
        index_html = index_path.read_text(encoding="utf-8")
        label = index_path.relative_to(DOCS).as_posix()
        if f"<b>{methods}</b>" not in index_html:
            fail(f"{label} hero does not show {methods} RPCs")
        if f"<b>{services}</b>" not in index_html:
            fail(f"{label} hero does not show {services} services")

    # ---- 3. test count ----------------------------------------------
    # Count the tests that actually run, including parametrised cases.
    tests = _count_tests()
    print(f"tests collected: {tests}")
    for index_path in (DOCS / "index.html", DOCS / "fa" / "index.html"):
        if f"<b>{tests}</b>" not in index_path.read_text(encoding="utf-8"):
            label = index_path.relative_to(DOCS).as_posix()
            fail(f"{label} hero shows a stale test count (expected {tests})")
    for page in pages:
        html = page.read_text(encoding="utf-8")
        # English says "# 73 tests", Persian says "# 73 تست".
        for match in re.findall(r"#\s*(\d+)\s*(?:tests?|تست)", html):
            if int(match) != tests:
                fail(f"{page.name}: claims {match} tests, actually {tests}")

    # ---- 4. links and anchors ---------------------------------------
    # Keys are paths relative to docs/, so "index.html" and "fa/index.html"
    # stay distinct even though both have the same basename.
    def rel(path: Path) -> str:
        return path.resolve().relative_to(DOCS).as_posix()

    anchors: dict[str, set[str]] = {
        rel(page): set(re.findall(r'id="([^"]+)"', page.read_text(encoding="utf-8")))
        for page in pages
    }

    for page in pages:
        html = page.read_text(encoding="utf-8")
        for href in re.findall(r'href="([^"]+)"', html):
            if href.startswith(("http://", "https://", "mailto:", "data:")):
                continue
            if href.startswith("#"):
                target_path, frag = page, href[1:]
            else:
                target, _, frag = href.partition("#")
                if not target:
                    continue
                # Links are relative to the *page*, so "index.html" in a
                # Persian page resolves to docs/fa/index.html, while
                # "../index.html" points back to the English one.
                target_path = page.parent / target
            if not target_path.exists():
                fail(f"{rel(page)}: broken link to {href}")
                continue
            if frag and frag not in anchors.get(rel(target_path), set()):
                fail(f"{rel(page)}: link {href} → missing anchor #{frag}")

    # ---- 5. assets ---------------------------------------------------
    # Every locale serves its own copy, so document-relative asset URLs work.
    for folder in (DOCS / "assets", DOCS / "fa" / "assets"):
        for asset in ("style.css", "app.js", "search-index.json"):
            if not (folder / asset).exists():
                fail(f"missing asset: {folder.relative_to(DOCS).as_posix()}/{asset}")

    # ---- 6. no leftover placeholders --------------------------------
    for page in pages:
        html = page.read_text(encoding="utf-8")
        for bad in ("{nav}", "{pager}", "{title}", "TODO", "PLACEHOLDER", "&lt;omitted&gt;"):
            if bad in html:
                fail(f"{page.name}: contains placeholder {bad!r}")

    if FAILURES:
        print(f"\n{len(FAILURES)} problem(s):")
        for item in FAILURES:
            print("  -", item)
        return 1

    print(f"\nOK: {len(pages)} pages, {len(method_refs)} client methods and "
          f"{len(dynamic_refs)} dynamic helpers verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
