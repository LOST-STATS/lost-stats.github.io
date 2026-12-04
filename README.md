# LOST

This is the official repo for **Library of Statistical Techniques** (LOST) website: https://lost-stats.github.io/

LOST is a publicly-editable website with the goal of making it easy to execute statistical techniques in statistical software.

## Building locally

The site is built with [Quarto](https://quarto.org/docs/get-started/) (version 1.7 or later). Pages are plain Markdown (`.md`) files; Quarto renders them without executing any code. Once Quarto is installed, run

```bash
quarto preview
```

to serve the site locally with live reload, or `quarto render` to build it into `_site/`. Quarto warns about any link to a page that doesn't exist while it renders.

How the build fits together:

- `_quarto.yml` configures the site.
- `_scripts/build_nav.py` runs before each render. It reads the `title`, `nav_title`, `parent`, `grand_parent`, and `nav_order` front matter of every page and generates the sidebar (`_sidebar.yml`) and the list of child pages for each parent page (`_children.json`). Both files are generated, so don't edit or commit them.
- `_filters/children.lua` adds the "Table of contents" list of child pages to each parent page.
- `_filters/code_languages.lua` strips test options like `?example=name` from code block languages so they still get syntax highlighting.
- `_syntax/stata.xml` provides Stata syntax highlighting.

## Testing code samples

We have some facilities for testing to make sure that all the code samples in this repository work, at least fo the open source languages. You will need a few extra requirements for this section.

*CAVEAT EMPTOR* The following commands run arbitrary code samples on your machine from this repository. They _are_ run inside isolated docker containers, but currently those containers have no ulimits. Thus, it is possible that they could, e.g., download giant files and cause your machine to come to a crawl.

### Requirements

You will first need to install [Docker](https://docs.docker.com/desktop/). You will also need [uv](https://docs.astral.sh/uv/), which will install the right version of Python for you. After this, you will need to run the following commands:

```bash
uv sync

docker pull ghcr.io/lost-stats/docker-images/tester-r
docker pull ghcr.io/lost-stats/docker-images/tester-python
```

At this point, the docker images will _not_ be updated unless you explicitly repull them.

### Running tests

After completing the setup, you can simply run

```
uv run pytest test_samples.py
```

Note that this will take a _long_ time to run. You can reduce the set of tests run using the `--mdpath` option. For instance, to find and run all the code samples in the `Time_Series` and `Presentation` folders, you can run

```
uv run pytest test_samples.py --mdpath Time_Series --mdpath Presentation
```

Furthermore, you can run tests in parallel by adding the `-n` parameter:

```
uv run pytest test_samples.py -n 3 --mdpath Time_Series
```

### Adding dependencies

The docker images in which these tests are run are managed in the [docker-images](https://github.com/LOST-STATS/docker-images) repo. See instructions there for adding dependencies. After which, you will need to refresh your docker images with:

```
docker pull ghcr.io/lost-stats/docker-images/tester-r
docker pull ghcr.io/lost-stats/docker-images/tester-python
```

### Connecting code samples

Note that a lot of code samples in this repository are broken up by raw markdown text. If you would like to connect these in a single runtime, you should specify the language as `language?example=some_id` for each code sample in the chain. For instance, a Python example might be specified as `python?example=seaborn` as you can see in the [Line Graphs Example](https://github.com/LOST-STATS/lost-stats.github.io/blob/source/Presentation/Figures/line_graphs.md).