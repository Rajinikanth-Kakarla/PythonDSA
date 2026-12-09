#!/usr/bin/env python3
"""Build one PDF book from every Jupyter notebook under notebooks/."""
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
OUTPUT = ROOT / "book.pdf"
QUARTO_BOOK = ROOT / "_book" / "Python-Data-Structures-and-Algorithms.pdf"


def natural_key(path: Path) -> tuple[tuple[int, int | str], ...]:
    """Sort notebook paths naturally (chapter2 before chapter10)."""
    parts = re.split("([0-9]+)", path.as_posix())
    return tuple((0, int(part)) if part.isdigit() else (1, part.casefold())
                 for part in parts)


def main() -> int:
    if not NOTEBOOKS.is_dir():
        print(f"Notebook directory does not exist: {NOTEBOOKS}", file=sys.stderr)
        return 1

    notebooks = sorted(
        (path for path in NOTEBOOKS.rglob("*.ipynb") if path.is_file()),
        key=lambda path: natural_key(path.relative_to(NOTEBOOKS)),
    )
    if not notebooks:
        print(f"No .ipynb files found under {NOTEBOOKS}", file=sys.stderr)
        return 1

    loaded = []
    code_cells = 0
    for notebook_path in notebooks:
        try:
            notebook = nbformat.read(notebook_path, as_version=4)
            nbformat.validate(notebook)
        except Exception as exc:
            print(f"Invalid notebook {notebook_path.relative_to(ROOT)}: {exc}",
                  file=sys.stderr)
            return 1

        notebook_code_cells = sum(cell.cell_type == "code" for cell in notebook.cells)
        code_cells += notebook_code_cells
        loaded.append((notebook_path, notebook, notebook_code_cells))

    print(f"Found {len(notebooks)} notebook(s) with {code_cells} code cell(s).")

    # If any notebook contains code, give every Python notebook a usable kernel
    # spec in this temporary CI checkout. The source notebook content is kept
    # intact; only execution metadata is normalized for the runner.
    if code_cells:
        for notebook_path, notebook, notebook_code_cells in loaded:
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
        print("No code cells were found. Rendering notebook Markdown without starting a Jupyter kernel.")

    # Quarto requires a landing page. Generate one here; README files are not
    # discovered or included in the chapter list.
    (ROOT / "index.qmd").write_text(
        "# Python Data Structures and Algorithms\n\n"
        "This book is generated from the Jupyter notebooks in the "
        "notebooks/ directory. Each notebook is included as a separate chapter.\n",
        encoding="utf-8",
    )

    chapters = ["    - " + json.dumps("index.qmd")]
    chapters.extend(
        "    - " + json.dumps(path.relative_to(ROOT).as_posix())
        for path in notebooks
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
        "  title: " + json.dumps("Python Data Structures and Algorithms") + "\n"
        "  chapters:\n"
        + "\n".join(chapters)
        + "\n\n"
        "format:\n"
        "  pdf:\n"
        "    documentclass: book\n"
        "    pdf-engine: xelatex\n"
        "    toc: true\n"
        "    number-sections: true\n"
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
        print("Quarto failed while executing or rendering the notebook book.",
              file=sys.stderr)
        return exc.returncode or 1

    if not QUARTO_BOOK.is_file() or QUARTO_BOOK.stat().st_size == 0:
        print(f"Quarto did not produce the expected PDF: {QUARTO_BOOK}",
              file=sys.stderr)
        return 1

    with QUARTO_BOOK.open("rb") as pdf_file:
        if pdf_file.read(5) != b"%PDF-":
            print(f"The rendered output is not a valid PDF: {QUARTO_BOOK}",
                  file=sys.stderr)
            return 1

    shutil.copy2(QUARTO_BOOK, OUTPUT)
    print(f"Created PDF: {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
