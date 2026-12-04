"""Generate the site navigation from page front matter.

Pages describe where they live in the navigation with the same front matter
keys the site used under Jekyll / just-the-docs:

    title:        Page title (shown at the top of the page and in the sidebar)
    nav_title:    Optional shorter title for the sidebar. If present, child
                  pages refer to this page by it in their `parent` key.
    parent:       The (nav) title of the parent page
    grand_parent: The (nav) title of the grandparent page (only needed to
                  disambiguate identically named parents)
    nav_order:    Sort order among siblings
    has_children: Whether the page has child pages

This script runs as a Quarto pre-render step and writes two generated files:

    _sidebar.yml    The sidebar, merged into the config via `metadata-files`
    _children.json  The children of each parent page, used by
                    _filters/children.lua to list them on the parent page

It deliberately uses only the standard library so it runs with whatever
Python Quarto finds. JSON is valid YAML, so _sidebar.yml is written as JSON.
"""

from __future__ import annotations

import json
import os
import posixpath
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Files that are not site pages, plus anything in a directory starting with
# "." or "_" (which Quarto ignores too).
EXCLUDE = {"README.md", "NewPageTemplate.md", "Data/README.md"}

FRONT_MATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)


def parse_front_matter(text: str) -> dict[str, str]:
    """Parse the flat `key: value` front matter the pages use."""
    match = FRONT_MATTER.match(text)
    if not match:
        return {}
    meta = {}
    for line in match.group(1).splitlines():
        if ":" not in line or line.startswith((" ", "\t", "#")):
            continue
        key, value = line.split(":", 1)
        value = re.split(r"\s+#", value, maxsplit=1)[0].strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key.strip()] = value
    return meta


def first_heading(text: str) -> str | None:
    body = FRONT_MATTER.sub("", text, count=1)
    match = re.search(r"^# (.+?)\s*$", body, re.M)
    return match.group(1) if match else None


def sort_key(page: dict) -> tuple:
    # just-the-docs sorts pages with a nav_order first, then the rest by title
    try:
        return (0, float(page["nav_order"]), page["nav"].lower())
    except (KeyError, TypeError, ValueError):
        return (1, 0.0, page["nav"].lower())


def collect_pages() -> list[dict]:
    pages = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith((".", "_")))
        for name in sorted(filenames):
            if not name.endswith((".md", ".qmd")):
                continue
            path = Path(dirpath, name)
            rel = path.relative_to(ROOT).as_posix()
            if rel in EXCLUDE:
                continue
            text = path.read_text(encoding="utf-8")
            meta = parse_front_matter(text)
            title = meta.get("title") or first_heading(text) or path.stem
            pages.append(
                {
                    "path": rel,
                    "title": title,
                    "nav": meta.get("nav_title") or title,
                    "parent": meta.get("parent"),
                    "grand_parent": meta.get("grand_parent"),
                    "nav_order": meta.get("nav_order"),
                    "children": [],
                }
            )
    return pages


def link_pages(pages: list[dict]) -> list[dict]:
    """Attach each page to its parent; return the top-level pages."""
    by_nav: dict[str, list[dict]] = {}
    for page in pages:
        by_nav.setdefault(page["nav"], []).append(page)

    top = []
    for page in pages:
        if not page["parent"]:
            top.append(page)
            continue
        candidates = by_nav.get(page["parent"], [])
        if page["grand_parent"] and len(candidates) > 1:
            candidates = [
                c for c in candidates if c["parent"] == page["grand_parent"]
            ]
        if len(candidates) != 1:
            print(
                f"build_nav: {page['path']}: cannot resolve parent "
                f"{page['parent']!r}; listing it at the top level",
                file=sys.stderr,
            )
            top.append(page)
            continue
        candidates[0]["children"].append(page)

    for page in pages:
        page["children"].sort(key=sort_key)
    return top


def sidebar_entry(page: dict) -> dict:
    if page["children"]:
        return {
            "section": page["nav"],
            "href": page["path"],
            "contents": [sidebar_entry(child) for child in page["children"]],
        }
    return {"text": page["nav"], "href": page["path"]}


def main() -> None:
    pages = collect_pages()
    top = link_pages(pages)

    home = [p for p in top if p["path"] == "index.md"]
    rest = sorted((p for p in top if p["path"] != "index.md"), key=sort_key)

    sidebar = {
        "website": {
            "sidebar": {
                "style": "docked",
                "search": True,
                "collapse-level": 1,
                "contents": [sidebar_entry(p) for p in home + rest],
            }
        }
    }
    (ROOT / "_sidebar.yml").write_text(
        "# Generated by _scripts/build_nav.py; do not edit.\n"
        + json.dumps(sidebar, indent=2)
        + "\n",
        encoding="utf-8",
    )

    children = {}
    for page in pages:
        if page["children"]:
            base = posixpath.dirname(page["path"])
            children[page["path"]] = [
                {
                    "title": child["nav"],
                    "href": posixpath.relpath(child["path"], base or "."),
                }
                for child in page["children"]
            ]
    (ROOT / "_children.json").write_text(
        json.dumps(children, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
