import re
import sys
import textwrap
from pathlib import Path

USAGE = textwrap.dedent(
    """\
    python fix_links.py FILENAME [FILENAME...]

        Attempt to fix links in accordance with a predefined list of rules.
        You must specify at least one FILENAME. Note that filenames are
        treated as glob patterns relative to the working directory. After
        any glob returns, we will filter for filenames that end in `.md`.
"""
)


def fix_md(path: Path) -> str:
    """
    Given a file, read it and change all the links that look like::

        http[s]://lost-stats.github.io/blah

    into the site-relative link::

        /blah

    If the link points at a rendered page (``/blah.html``) whose Markdown
    source exists, link to the source (``/blah.md``) instead so that Quarto
    checks the link when it builds the site.

    Args:
        path: The path to transform

    Returns:
        The transformed md file
    """
    with open(path, "rt") as infile:
        md_file = infile.read()

    def to_relative(match: re.Match) -> str:
        url = match.group(1)
        page, sep, fragment = url.partition("#")
        if page.endswith(".html") and Path(page[1:]).with_suffix(".md").exists():
            page = page[: -len(".html")] + ".md"
        return page + sep + fragment

    return re.sub(
        r"https?://lost-stats.github.io(/[a-zA-Z0-9/#-&=+_%\.]*)",
        to_relative,
        md_file,
    )


def main():
    if len(sys.argv) < 2:
        print(USAGE, file=sys.stderr)
        sys.exit(1)

    cwd = Path(".")
    for pattern in sys.argv[1:]:
        for path in cwd.glob(pattern):
            if path.is_dir():
                # We skip directories
                continue

            if path.suffix == ".md":
                fixed_md = fix_md(path)
                with open(path, "wt") as outfile:
                    outfile.write(fixed_md)
            else:
                print(f"Skipping {path} as it is not an md")


if __name__ == "__main__":
    main()
