#!/usr/bin/env python3
"""Build the Python Data Structures and Algorithms PDF book with the user's index as front matter."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parent
NOTEBOOKS = ROOT / "notebooks"
INDEX_NOTEBOOK = NOTEBOOKS / "index.ipynb"
INDEX_PAGE = ROOT / "index.qmd"
OUTPUT = ROOT / "book.pdf"
QUARTO_BOOK = ROOT / "_book" / "Python-Data-Structures-and-Algorithms.pdf"

BOOK_TITLE = "Python Data Structures and Algorithms"
BOOK_AUTHOR = "Rajinikanth Kakarla"


def natural_key(path: Path) -> tuple[tuple[int, int | str], ...]:
    """Sort notebook paths naturally (chapter2 before chapter10)."""
    parts = re.split("([0-9]+)", path.as_posix())
    return tuple(
        (0, int(part)) if part.isdigit() else (1, part.casefold())
        for part in parts
    )


def mark_index_as_front_matter(markdown: str) -> str:
    """Keep the user's index content, but make its title an unnumbered front-matter heading."""
    lines = markdown.splitlines()
    for index, line in enumerate(lines):
        if re.match(r"^#\s+\S", line):
            classes = re.search(r"\{([^}]*)\}\s*$", line)
            if classes:
                values = classes.group(1).split()
                for required in (".unnumbered", ".unlisted"):
                    if required not in values:
                        values.append(required)
                line = re.sub(
                    r"\{[^}]*\}\s*$",
                    "{" + " ".join(values) + "}",
                    line,
                )
            else:
                line = line.rstrip() + " {.unnumbered .unlisted}"
            lines[index] = line
            return "\n".join(lines).rstrip() + "\n"

    raise ValueError(
        "The first Markdown heading in notebooks/index.ipynb is missing. "
        "Add a level-one title heading so the contents page can be rendered as front matter."
    )


def main() -> int:
    if not NOTEBOOKS.is_dir():
        print(f"Notebook directory does not exist: {NOTEBOOKS}", file=sys.stderr)
        return 1

    if not INDEX_NOTEBOOK.is_file():
        print(
            f"Required table-of-contents notebook is missing: {INDEX_NOTEBOOK}",
            file=sys.stderr,
        )
        return 1

    notebooks = sorted(
        (path for path in NOTEBOOKS.rglob("*.ipynb") if path.is_file()),
        key=lambda path: natural_key(path.relative_to(NOTEBOOKS)),
    )

    loaded: dict[Path, nbformat.NotebookNode] = {}
    for notebook_path in notebooks:
        try:
            notebook = nbformat.read(notebook_path, as_version=4)
            nbformat.validate(notebook)
        except Exception as exc:
            print(
                f"Invalid notebook {notebook_path.relative_to(ROOT)}: {exc}",
                file=sys.stderr,
            )
            return 1
        loaded[notebook_path] = notebook

    # The user's index is front matter, not a numbered chapter. Preserve all of
    # its Markdown text and only mark its first heading as unnumbered/unlisted.
    index_notebook = loaded[INDEX_NOTEBOOK]
    index_markdown = [
        str(cell.source)
        for cell in index_notebook.cells
        if cell.cell_type == "markdown" and str(cell.source).strip()
    ]
    if not index_markdown:
        print(
            "notebooks/index.ipynb must contain Markdown cells for the table of contents.",
            file=sys.stderr,
        )
        return 1
    if any(cell.cell_type == "code" for cell in index_notebook.cells):
        print(
            "notebooks/index.ipynb is the table of contents; keep it Markdown-only. "
            "Put executable Python cells in a separate chapter notebook.",
            file=sys.stderr,
        )
        return 1

    index_source = mark_index_as_front_matter("\n\n".join(index_markdown))
    INDEX_PAGE.write_text(index_source, encoding="utf-8")

    # Quarto requires index.qmd in the book's chapter sequence. Marking its
    # heading unnumbered keeps it as front matter; actual notebooks remain the
    # numbered chapters and the source index.ipynb is never duplicated.
    chapter_notebooks = [path for path in notebooks if path != INDEX_NOTEBOOK]
    code_cells = sum(
        cell.cell_type == "code"
        for notebook_path in chapter_notebooks
        for cell in loaded[notebook_path].cells
    )
    print(
        f"Using notebooks/index.ipynb as unnumbered front matter; "
        f"found {len(chapter_notebooks)} chapter notebook(s) "
        f"with {code_cells} code cell(s)."
    )

    # Normalize Python kernelspecs in the CI checkout only when chapter code
    # cells need execution. The user's index notebook is not modified.
    if code_cells:
        for notebook_path in chapter_notebooks:
            notebook = loaded[notebook_path]
            notebook_code_cells = sum(
                cell.cell_type == "code" for cell in notebook.cells
            )
            language = str(
                notebook.metadata.get("language_info", {}).get("name", "python")
            ).lower()
            if notebook_code_cells and language not in {"python", "python3"}:
                print(
                    f"Unsupported code kernel in {notebook_path.relative_to(ROOT)}: "
                    f"{language}. This workflow is configured for Python notebooks.",
                    file=sys.stderr,
                )
                return 1
            notebook.metadata["kernelspec"] = {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            }
            nbformat.write(notebook, notebook_path)

    execute_enabled = code_cells > 0
    if not execute_enabled:
        print(
            "No chapter code cells found. Rendering Markdown without starting a Jupyter kernel."
        )

    chapters = ['    - "index.qmd"']
    chapters.extend(
        "    - " + json.dumps(path.relative_to(ROOT).as_posix())
        for path in chapter_notebooks
    )

    config = (
        "project:\n"
        "  type: book\n"
        "  output-dir: _book\n\n"
        "execute:\n"
        f"  enabled: {'true' if execute_enabled else 'false'}\n"
        "  freeze: false\n"
        "  cache: false\n\n"
        "book:\n"
        f"  title: {json.dumps(BOOK_TITLE)}\n"
        f"  author: {json.dumps(BOOK_AUTHOR)}\n"
        "  chapters:\n"
        + "\n".join(chapters)
        + "\n\n"
        "format:\n"
        "  pdf:\n"
        "    # report starts each chapter on the next page, not necessarily a right-hand page.\n"
        "    # This keeps the contents page immediately after the title page.\n"
        "    documentclass: report\n"
        "    pdf-engine: xelatex\n"
        "    toc: false\n"
        "    number-sections: false\n"
        "    colorlinks: true\n"
        "    geometry:\n"
        "      - margin=1in\n"
    )
    (ROOT / "_quarto.yml").write_text(config, encoding="utf-8")

    try:
        subprocess.run(
            ["quarto", "render", str(ROOT), "--to", "pdf"],
            cwd=ROOT,
            check=True,
        )
    except FileNotFoundError:
        print("Quarto CLI was not found. Check the workflow setup step.", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as exc:
        print(
            "Quarto failed while executing or rendering the notebook book.",
            file=sys.stderr,
        )
        return exc.returncode or 1

    if not QUARTO_BOOK.is_file() or QUARTO_BOOK.stat().st_size == 0:
        print(f"Quarto did not produce the expected PDF: {QUARTO_BOOK}", file=sys.stderr)
        return 1

    with QUARTO_BOOK.open("rb") as pdf_file:
        if pdf_file.read(5) != b"%PDF-":
            print(f"The rendered output is not a valid PDF: {QUARTO_BOOK}", file=sys.stderr)
            return 1

    shutil.copy2(QUARTO_BOOK, OUTPUT)
    print(f"Created PDF: {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
