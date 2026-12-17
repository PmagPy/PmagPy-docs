"""Write redirect pages from the Jupyter Book 1 URLs to the Jupyter Book 2 ones.

Jupyter Book 1 served each page at its source path with .html added
(programs/pmag_gui.html); Jupyter Book 2 serves it at a slug
(programs/pmag-gui). Links to the old URLs exist in the PmagPy GUIs, the
notebooks and elsewhere, so after the site is built this script writes a small
page at each old path that forwards to the new one, keeping any #section.
Heading anchors are the same in both versions.

Run after the build, with the same base URL:

    BASE_URL=/PmagPy-docs jupyter-book build --html
    python scripts/write_redirects.py --base-url /PmagPy-docs
"""

import argparse
import html
import json
from pathlib import Path

BOOK_DIR = Path(__file__).resolve().parent.parent

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Redirecting to {title}</title>
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<script>window.location.replace({url_json} + window.location.hash);</script>
</head>
<body>
<p>This page has moved to <a href="{url}">{title}</a>.</p>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base-url", default="", help="the BASE_URL the site was built with, e.g. /PmagPy-docs")
    args = parser.parse_args()
    base_url = args.base_url.rstrip("/")

    content_dir = BOOK_DIR / "_build" / "site" / "content"
    html_dir = BOOK_DIR / "_build" / "html"
    if not content_dir.is_dir() or not html_dir.is_dir():
        raise SystemExit("Build the HTML site first: jupyter-book build --html")

    written = 0
    for page_file in sorted(content_dir.glob("*.json")):
        page = json.loads(page_file.read_text(encoding="utf-8"))
        location = page["location"].lstrip("/")  # e.g. programs/pmag_gui.md
        slug = page["slug"]
        new_path = "" if slug == "index" else slug.replace(".", "/")
        # The new pages are folders (programs/pmag-gui/index.html); link to the folder itself
        url = f"{base_url}/{new_path}/" if new_path else f"{base_url}/"
        title = page.get("frontmatter", {}).get("title", new_path or "home")

        # e.g. programs/pmag_gui.html; the old home page intro.html goes to the new index
        target = html_dir / Path(location).with_suffix(".html")
        if target.exists():
            continue  # never overwrite a page of the new site
        if (html_dir / Path(location).with_suffix("") / "index.html").exists():
            # The old and new URLs are the same (api/ipmag.md is served at
            # api/ipmag/); GitHub Pages would serve the redirect at api/ipmag
            # in place of the page, so it would redirect to itself forever
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            TEMPLATE.format(
                title=html.escape(title),
                url=html.escape(url),
                url_json=json.dumps(url),
            ),
            encoding="utf-8",
        )
        written += 1
    print(f"Wrote {written} redirect pages in {html_dir}")


if __name__ == "__main__":
    main()
