#!/usr/bin/env python3
"""Build one PDF book from all notebooks in this directory's notebooks/ folder."""
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
NOTEBOOKS = ROOT / "notebooks"
OUTPUT = ROOT / "book.pdf"

def natural_key(path: Path):
    return [int(part) if part.isdigit() else part.lower()
            for part in re.split(r"(\d+)", path.name)]

def main():
    notebooks = sorted(NOTEBOOKS.glob("*.ipynb"), key=natural_key)
    if not notebooks:
        print(f"No .ipynb files found in {NOTEBOOKS}", file=sys.stderr)
        return 1

    # Quarto requires a book landing page; generate it rather than adding a README.
    (ROOT / "index.qmd").write_text(
        "# Python Data Structures and Algorithms\n\n"
        "This book is generated automatically from the Jupyter notebooks in the notebooks/ directory. "
        "Each notebook is executed during the build and included as a chapter.\n",
        encoding="utf-8",
    )
    chapter_lines = "\n".join(f'    - "notebooks/{p.name}"' for p in notebooks)
    config = f"""project:
  type: book
  output-dir: _book

book:
  title: "Python Data Structures and Algorithms"
  chapters:
    - "index.qmd"
{chapter_lines}

format:
  pdf:
    documentclass: book
    toc: true
    number-sections: true
    colorlinks: true
    geometry:
      - margin=1in
"""
    (ROOT / "_quarto.yml").write_text(config, encoding="utf-8")
    try:
        subprocess.run(["quarto", "render", str(ROOT), "--to", "pdf"],
                       cwd=ROOT, check=True)
    except subprocess.CalledProcessError as exc:
        print("Quarto failed while executing/rendering the notebooks.", file=sys.stderr)
        return exc.returncode
    rendered = ROOT / "_book" / "book.pdf"
    if not rendered.exists():
        print(f"Expected PDF was not produced: {rendered}", file=sys.stderr)
        return 1
    OUTPUT.write_bytes(rendered.read_bytes())
    print(f"Created {OUTPUT}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
