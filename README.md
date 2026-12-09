# Python Template

A modular Python template supporting standalone scripts, CLI tools, and desktop GUI applications (`PySide6`), managed with **`uv`** and built with **`hatchling`**.

## Architecture

The codebase follows a strict unidirectional dependency layout where `core.py` remains completely decoupled from any CLI or GUI framework:

```text
cli.py ──┐
         ├──▶ core.py (domain logic, config, results, logging)
gui.py ──┘
```

### Project Structure

```text
python-template/
├── .gitignore
├── .python-version          # Pinned Python version for uv (e.g., 3.13+)
├── pyproject.toml           # Hatchling build config, entrypoints, Ruff & type-check settings
├── README.md
├── uv.lock                  # Reproducible dependency lockfile
├── src/
│   └── project_template/
│       ├── __init__.py
│       ├── main.py          # Default package entrypoint
│       ├── core.py          # UI-agnostic domain logic, AppConfig, and AppResult
│       ├── cli.py           # CLI argument parsing and console entrypoint
│       └── gui.py           # PySide6 desktop GUI and QThread worker adapter
├── scripts/
│   └── task.py              # Standalone automation scripts (PEP 723 compatible)
└── tests/
    ├── __init__.py
    └── test_core.py         # Unit tests targeting core logic
```

## Prerequisites

- [Python 3.13+](https://www.python.org/)
- [uv](https://docs.astral.sh/uv/)

## Setup & Installation

Clone the repository and sync the virtual environment and dependencies:

```bash
uv sync
```

## Usage

### Run the CLI

```bash
uv run project-cli --target . --dry-run
```

Available flags:
- `-t, --target PATH` — Target file or directory path (defaults to current working directory).
- `--dry-run` — Preview actions without modifying files.
- `--debug` — Enable verbose debug logging.

### Launch the GUI

```bash
uv run project-gui
```

### Run Standalone Scripts

```bash
uv run python scripts/task.py
```

## Development

This project uses **Ruff** for linting and formatting, **mypy** (or **pyright**) for static type checking, and **pytest** for testing.

```bash
# Run linter and auto-fix issues
uv run ruff check --fix .

# Format code
uv run ruff format .

# Run static type checking
uv run mypy .
# Or, if using pyright:
# uv run pyright .

# Run test suite
uv run pytest
```

## Building Distributable Packages

Build wheel and source distributions using `hatchling` via `uv`:

```bash
uv build
```