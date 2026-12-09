# Python Data Structures and Algorithms

A notebook-based project for exploring **data structures and algorithms in Python**. The goal is to build an approachable, organized reference that can be read on GitHub, explored in Jupyter notebooks, and compiled into a single PDF book.

## Start here

- **[Read the book (PDF)](python_data_structures/book.pdf)** — the current compiled version.
- **[Open the table of contents](python_data_structures/notebooks/index.ipynb)** — browse the topic outline.
- **[Browse the notebook folder](python_data_structures/notebooks/)** — find the source notebooks.

## What you'll find

The table of contents maps out a broad set of topics, grouped into these areas:

| Area | Examples |
| --- | --- |
| Arrays and sequences | Arrays, matrices, bit vectors, dynamic and compressed sequences |
| Linear data structures | Linked lists, stacks, queues, deques, and buffers |
| Specialized structures | Dictionaries, sets, caches, sparse tables, and other advanced structures |
| Algorithms and techniques | Searching, sorting, graph traversal, and expression evaluation |
| Priority queues and heaps | Binary heaps, Fibonacci heaps, pairing heaps, and variants |
| Trees and tries | Binary search trees, balanced trees, suffix/prefix structures, and tries |
| Graphs | Graph representations, shortest paths, spanning trees, and connectivity |
| Algorithmic and specialized topics | Number theory, bitwise structures, and advanced query structures |

**Project status:** the repository currently contains the master topic outline and its compiled PDF. Individual lesson notebooks can be added over time; each notebook is intended to become a separate chapter in the book.

## Repository layout

```text
PythonDSA/
├── README.md
├── LICENSE
├── .github/
│   └── workflows/
│       └── build-book.yml
└── python_data_structures/
    ├── book.pdf
    ├── build_book.py
    ├── requirements.txt
    └── notebooks/
        └── index.ipynb
```

## Read and run locally

### 1. Clone the repository

```bash
git clone https://github.com/Rajinikanth-Kakarla/PythonDSA.git
cd PythonDSA
```

### 2. Set up the Python environment

Python 3.11 is used by the automated build.

```bash
cd python_data_structures
python -m venv .venv
```

Activate the environment:

**macOS / Linux**
```bash
source .venv/bin/activate
```

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

Install the Python dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Build the PDF

The PDF build also requires the [Quarto CLI](https://quarto.org/) and a LaTeX installation with XeLaTeX.

From the `python_data_structures` directory, run:

```bash
python build_book.py
```

The generated book is written to `python_data_structures/book.pdf`.

## How the book is built

The build process uses `notebooks/index.ipynb` as the book's table-of-contents page. Other Jupyter notebooks in the `notebooks/` directory are included as individual chapters, in natural filename order (for example, `02-linked-lists.ipynb` follows `01-arrays.ipynb`).

A GitHub Actions workflow builds the PDF when relevant notebook, build-script, dependency, or workflow files are updated on `main`. It then commits the updated PDF to the repository. The workflow can also be started manually from the **Actions** tab.

## Add a chapter

1. Create a Jupyter notebook in `python_data_structures/notebooks/`.
2. Give it a clear, numbered filename, such as `01-arrays.ipynb` or `02-linked-lists.ipynb`.
3. Add explanations and examples in Markdown and Python code cells.
4. Keep `index.ipynb` as the Markdown-only table of contents; put executable examples in chapter notebooks.
5. Commit and push to `main`. The GitHub Actions workflow will rebuild the PDF.

## Contributing

Suggestions, corrections, examples, and new chapter notebooks are welcome. Open an issue to discuss a change, or submit a pull request with a focused improvement. Please keep examples readable and make sure Python code cells run from top to bottom.

## License

This project is released under the **CC0 1.0 Universal** license. See [LICENSE](LICENSE) for the full text.
