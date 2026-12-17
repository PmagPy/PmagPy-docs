# PmagPy-docs

This repository generates this Jupyter Book website: https://pmagpy.github.io/PmagPy-docs/

# Developing the book content and deploying the book

The book is built with [Jupyter Book 2](https://jupyterbook.org), which is powered by [MyST](https://mystmd.org). It is configured in `myst.yml`, which also holds the table of contents. A GitHub Action (`.github/workflows/book.yml`) builds the book and publishes it to GitHub Pages whenever changes are pushed to the `main` branch.

## Installing Jupyter Book

Jupyter Book 2 needs Node.js (version 20 or later) as well as Python. Both can be installed from conda-forge:
```
mamba install -c conda-forge "jupyter-book>=2" nodejs
```
or Jupyter Book can be installed with pip (`pip install -r requirements.txt`), with Node.js installed separately. Building the function docstring pages also needs `pmagpy` to be importable.

## Building the book locally

From within this directory:
```
python api/generate_api.py
jupyter-book start
```
`api/generate_api.py` writes the function docstring pages (`api/ipmag.md`, `api/pmag.md`, `api/pmagplotlib.md`, `api/rockmag.md`) from whichever `pmagpy` is installed; these pages are not tracked in git. The GitHub Action installs the latest `pmagpy` release from PyPI, so the published pages document that release. A local editable install of a development branch will show unreleased functions that the published site does not have. The Action runs on every push to `main`, weekly, and on demand from the Actions tab, so a new PmagPy release shows up within a week without a change to this repository. `jupyter-book start` serves the book at http://localhost:3000 and updates it as files change. To build the static HTML site, as the GitHub Action does:
```
BASE_URL=/PmagPy-docs jupyter-book build --html
python scripts/write_redirects.py --base-url /PmagPy-docs
```
The HTML is written to `_build/html`, which is not committed. `scripts/write_redirects.py` adds pages at the Jupyter Book 1 URLs (e.g. `programs/pmag_gui.html`) that forward to the new ones, so that links from the PmagPy GUIs and elsewhere keep working.

## Notes on the content

- The notebooks are rendered with their stored outputs; they are not executed during the build.
- The documentation notebooks in `documentation_notebooks/` are copies of the notebooks at the top level of the [PmagPy repository](https://github.com/PmagPy/PmagPy). Update them there and copy them here.
- The notebooks link to sections with Jupyter-style anchors such as `[aarm_magic](#aarm_magic)`. MyST gives headings different anchors (`#aarm-magic`), so `plugins/notebook_heading_anchors.mjs` adds the Jupyter-style anchors as labels so that those links resolve.
- A notebook or page is only built if it is listed in the table of contents in `myst.yml`.

## Translating from the PmagPy Cookbook

We are in the process of translating the content from the PmagPy Cookbook to this updated format. 

This involves getting the .txt documents into MyST markdown. Here is what I did for a two step process that worked on the osx_developer.tex file.

```
pandoc -s osx_developer.tex -o osx_developer.rst
```

```
rst2myst convert osx_developer.rst
```
