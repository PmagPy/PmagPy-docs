"""Write the function docstring pages of the book from the installed pmagpy.

Jupyter Book 2 (MyST) has no equivalent of Sphinx autodoc, so this script
imports the pmagpy modules and writes one MyST Markdown page per module
(api/ipmag.md, api/pmag.md, ...). Run it before building the book:

    python api/generate_api.py
    jupyter-book build --html

The pages document whichever pmagpy is importable; the GitHub Action installs
the latest release from PyPI. The generated pages are not tracked in git.
"""

import importlib
import inspect
import re
import textwrap
from pathlib import Path

API_DIR = Path(__file__).resolve().parent

MODULES = {
    "ipmag": "High-level functions for analysis, plotting and MagIC data handling.",
    "pmag": "Lower-level paleomagnetic calculations used throughout PmagPy.",
    "pmagplotlib": "Plotting functions used by ipmag and the PmagPy programs.",
    "rockmag": "Functions for rock magnetic data analysis (RockmagPy).",
}

# Section names recognised in the docstrings, which mix numpydoc
# ("Parameters" underlined with dashes) and "Parameters:" headers.
PARAMETER_SECTIONS = {
    "parameters", "parameter", "params", "args", "arguments",
    "keyword arguments", "keyword parameters", "other parameters",
    "optional parameters", "optional arguments", "input", "inputs",
    "returns", "return", "yields", "raises", "attributes",
}
PROSE_SECTIONS = {
    "notes", "note", "references", "reference", "see also", "warnings",
    "warning", "todo", "output", "outputs", "description",
}
EXAMPLE_SECTIONS = {"examples", "example"}
ALL_SECTIONS = PARAMETER_SECTIONS | PROSE_SECTIONS | EXAMPLE_SECTIONS

INLINE_CODE = re.compile(r"(``.+?``|`[^`]+`)")


def escape_prose(text):
    """Escape characters that MyST would read as markup, outside inline code.

    reST ``literal`` becomes Markdown `literal`; `interpreted text` is kept as code.
    """
    pieces = []
    for piece in INLINE_CODE.split(text):
        if INLINE_CODE.fullmatch(piece):
            pieces.append("`" + piece.strip("`") + "`")
        else:
            pieces.append(re.sub(r"([\\*_<>$\[\]|{}#~^@])", r"\\\1", piece))
    return "".join(pieces)


def section_name(lines, i):
    """Return the section name if lines[i] starts a docstring section, else None.

    Returns the name and the number of lines the header occupies.
    """
    line = lines[i]
    if line.startswith((" ", "\t")):
        return None, 0
    stripped = line.strip()
    next_line = lines[i + 1].strip() if i + 1 < len(lines) else ""
    if stripped.lower() in ALL_SECTIONS and re.fullmatch(r"-{3,}|={3,}", next_line):
        return stripped.lower(), 2
    if stripped.endswith(":") and stripped[:-1].strip().lower() in ALL_SECTIONS:
        return stripped[:-1].strip().lower(), 1
    return None, 0


def split_sections(docstring):
    """Split a cleaned docstring into (section name, body lines) pairs.

    The text before the first section header has the section name None.
    """
    lines = docstring.splitlines()
    sections = [(None, [])]
    i = 0
    while i < len(lines):
        name, header_length = section_name(lines, i)
        if name:
            sections.append((name, []))
            i += header_length
            continue
        sections[-1][1].append(lines[i])
        i += 1
    return [(name, textwrap.dedent("\n".join(body)).strip("\n"))
            for name, body in sections if "\n".join(body).strip()]


def render_prose(text):
    """Render free text, keeping indented blocks that follow a blank line as code."""
    out = []
    literal = []

    def flush_literal():
        body = textwrap.dedent("\n".join(literal)).strip("\n")
        out.extend(["", "```text", body, "```", ""])
        literal.clear()

    previous_blank = True
    for line in text.splitlines():
        blank = not line.strip()
        indented = not blank and line.startswith((" ", "\t"))
        if literal and (indented or blank):
            literal.append(line)
            continue
        if literal:
            flush_literal()
        if indented and previous_blank:
            literal.append(line)
        else:
            out.append("" if blank else escape_prose(line.strip()))
        previous_blank = blank
    if literal:
        flush_literal()
    return "\n".join(out).strip()


def render_parameters(text):
    """Render "name : type" entries, each followed by an indented description."""
    entries = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if not line.startswith((" ", "\t")) or not entries:
            entries.append([line.strip(), []])
        else:
            entries[-1][1].append(line.strip())
    out = []
    for term, description in entries:
        term = re.sub(r"^[-*•]\s+", "", term)  # entries already written as a list
        name, sep, kind = term.partition(" : ")
        if not sep:
            name, sep, kind = term.partition(": ")
        if sep and re.fullmatch(r"[\w*, .\[\]]+", name.strip()):
            item = f"- `{name.strip()}` : {escape_prose(kind.strip())}"
        else:
            item = f"- {escape_prose(term)}"
        if description:
            item += "  \n  " + escape_prose(" ".join(description))
        out.append(item)
    return "\n".join(out)


def render_examples(text):
    """Put doctest runs in python code blocks and the text between them in prose."""
    out = []
    prose = []
    code = []

    def flush_prose():
        if any(line.strip() for line in prose):
            out.append(render_prose("\n".join(prose)))
        prose.clear()

    def flush_code():
        if code:
            out.append("```python\n" + textwrap.dedent("\n".join(code)).strip("\n") + "\n```")
        code.clear()

    for line in text.splitlines():
        if line.lstrip().startswith(">>>"):
            flush_prose()
            code.append(line)
        elif code and line.strip():
            code.append(line)
        else:
            flush_code()
            prose.append(line)
    flush_code()
    flush_prose()
    return "\n\n".join(out)


def render_docstring(docstring):
    """Render a docstring as MyST Markdown."""
    parts = []
    for name, body in split_sections(docstring):
        if name is None:
            parts.append(render_prose(body))
            continue
        parts.append(f"**{name.title()}**")
        if name in PARAMETER_SECTIONS:
            parts.append(render_parameters(body))
        elif name in EXAMPLE_SECTIONS:
            parts.append(render_examples(body))
        else:
            parts.append(render_prose(body))
    return "\n\n".join(part for part in parts if part)


def signature(obj):
    try:
        return str(inspect.signature(obj))
    except (TypeError, ValueError):
        return "(...)"


def module_page(module_name, summary):
    module = importlib.import_module(f"pmagpy.{module_name}")
    members = [
        (name, obj)
        for name, obj in inspect.getmembers(module)
        if not name.startswith("_")
        and (inspect.isfunction(obj) or inspect.isclass(obj))
        and getattr(obj, "__module__", None) == module.__name__
    ]
    lines = [
        "---",
        f"title: pmagpy.{module_name}",
        "---",
        "",
        "<!-- Generated by api/generate_api.py; edit the docstrings in PmagPy, not this file. -->",
        "",
        escape_prose(summary),
        "",
    ]
    module_doc = inspect.getdoc(module)
    if module_doc:
        lines += [render_docstring(module_doc), ""]
    for name, obj in members:
        prefix = "class " if inspect.isclass(obj) else ""
        lines += [
            f"## `{name}`",
            "",
            "```python",
            f"{prefix}{module_name}.{name}{signature(obj)}",
            "```",
            "",
        ]
        docstring = inspect.getdoc(obj)
        lines += [render_docstring(docstring) if docstring else "*No docstring.*", ""]
    return "\n".join(lines), len(members)


def main():
    import pmagpy

    version = getattr(pmagpy, "__version__", None)
    for module_name, summary in MODULES.items():
        page, count = module_page(module_name, summary)
        (API_DIR / f"{module_name}.md").write_text(page, encoding="utf-8")
        print(f"api/{module_name}.md: {count} functions and classes")
    if version:
        print(f"from pmagpy {version}")


if __name__ == "__main__":
    main()
