# Build a One-Command Python Dev Helper

One plain-Python script to run tests, formatting, and type checks across all your projects.

## Overview

Most small Python projects end up with slightly different commands for running tests, formatters, and type checkers. After a few repos, you can’t remember if it’s `pytest -q`, `python -m pytest`, `black .`, `ruff check src`, or some bespoke shell script.

This repo shows a pragmatic alternative: a single `dev.py` script that you can drop into any project and run:

```bash
python dev.py all
```

It wraps `pytest`, `ruff`, and `mypy` using only the Python standard library, giving you one memorable entrypoint for your local workflow and CI.

This code accompanies the PLEX tutorial:

> https://plexdata.online/post/build-a-one-command-python-dev-helper

You can also follow Dorian’s broader writing on Medium:

> https://medium.com/@doriansotpyrc

## Features

- **Single entrypoint**: `python dev.py <task>` works the same in every repo.
- **Plain Python only**: no Makefile, no invoke/nox/doit, no extra dependencies.
- **Common tasks built in**:
  - `test` → run `pytest` on your tests.
  - `fmt` → run `ruff format` on your code.
  - `lint` → run `ruff check` for linting.
  - `typecheck` → run `mypy` on your package.
  - `all` → run `fmt`, `lint`, `typecheck`, and `test` in sequence, failing fast.
- **Copy-pasteable**: `dev.py` is a single file with a small config section at the top.
- **CI-friendly**: GitHub Actions example calls `python dev.py all` so local and CI behavior match.

## Project Structure

```text
build-a-one-command-python-dev-helper/
├── dev.py                      # Single-file dev helper CLI (copy-pasteable)
├── pyproject.toml              # Tooling config: ruff, pytest, mypy
├── mypy.ini                    # Mypy configuration
├── requirements.txt            # Dev dependencies: pytest, ruff, mypy
├── src/
│   └── calculator/
│       ├── __init__.py         # Package init
│       └── core.py             # Tiny calculator implementation
├── tests/
│   └── test_core.py            # Pytest tests for calculator
├── .github/
│   └── workflows/
│       └── ci.yml              # Example CI calling `python dev.py all`
└── README.md                   # Full tutorial-style documentation
```

## How It Works

At its core, `dev.py` is just:

- A small **configuration section** for project-specific paths.
- A set of **task functions** (`run_tests`, `run_fmt`, `run_lint`, `run_typecheck`).
- A **command registry** mapping names like `"test"` to those functions.
- A tiny **CLI layer** using `argparse` that dispatches to the right task.

Each task uses `subprocess.run` to call the underlying tool via `python -m ...` so it respects your current virtual environment. Exit codes are propagated so CI can fail correctly.

High-level flow:

```text
+-----------+       +----------------+       +-----------------+
|  dev.py   |  -->  |  parse args    |  -->  |  run task func  |
+-----------+       +----------------+       +-----------------+
       ^                       |                        |
       |                       v                        v
       |                COMMANDS dict           subprocess.run([...])
       |                                              |
       +----------------------------------------------+
```

The `all` command simply runs a list of tasks in order and stops on the first failure, printing a clear banner before each step.

## Quickstart

1. **Clone the repo**

```bash
git clone git@github-dorian:dorian-sotpyrc/build-a-one-command-python-dev-helper.git
cd build-a-one-command-python-dev-helper
```

2. **Create and activate a virtual environment**

```bash
python -m venv .venv
# On Unix/macOS
source .venv/bin/activate
# On Windows (PowerShell)
# .venv\Scripts\Activate.ps1
```

3. **Install dev dependencies**

```bash
pip install -r requirements.txt
```

4. **Run all checks with one command**

```bash
python dev.py all
```

You should see ruff formatting, linting, mypy type checks, and pytest all run in sequence.

## Usage

### CLI commands

List available commands:

```bash
python dev.py --help
```

Run tests only:

```bash
python dev.py test
```

Format code with `ruff format`:

```bash
python dev.py fmt
```

Lint with `ruff check`:

```bash
python dev.py lint
```

Type-check with `mypy`:

```bash
python dev.py typecheck
```

Run everything (format → lint → typecheck → tests):

```bash
python dev.py all
```

If any step fails, `dev.py` exits with a non-zero status and stops running further tasks.

### Python import usage (optional)

You can also import and call the task functions directly from Python, which can be handy for experimentation or custom tooling:

```python
from dev import run_tests, run_fmt, run_lint, run_typecheck

# Run pytest
code = run_tests()
print("pytest exit code:", code)

# Run formatter
run_fmt()
```

## Adapting `dev.py` to Your Own Project

The top of `dev.py` contains a small configuration section:

```python
# Project-specific configuration (tweak when copying to another repo)
PACKAGE_DIR = "src"
PACKAGE_NAME = "calculator"
TEST_PATHS = ["tests"]
PYTHON_MODULE = "python"  # usually left as-is; uses current interpreter
```

When you copy `dev.py` into another project, you typically only need to:

- Adjust `PACKAGE_DIR` if your code lives somewhere else (e.g. `"app"`).
- Adjust `PACKAGE_NAME` to your package name.
- Adjust `TEST_PATHS` if your tests live in a different folder.

The rest of the script is generic and should work unchanged.

### Swapping tools (black vs ruff, mypy vs pyright)

The default setup uses:

- `ruff format` for formatting.
- `ruff check` for linting.
- `mypy` for type checking.

If you prefer `black` instead of `ruff format`, you can change the formatter command in `run_fmt`:

```python
cmd = [sys.executable, "-m", "black", PACKAGE_DIR, "tests"]
```

Similarly, you can swap `mypy` for `pyright` by adjusting `run_typecheck`.

## Example Project: Tiny Calculator

The included `calculator` package is intentionally simple but realistic enough to exercise the tools.

```python
# src/calculator/core.py
from __future__ import annotations

from typing import Union

Number = Union[int, float]


def add(a: Number, b: Number) -> Number:
    return a + b


def subtract(a: Number, b: Number) -> Number:
    return a - b


def multiply(a: Number, b: Number) -> Number:
    return a * b


def divide(a: Number, b: Number) -> float:
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    return a / b
```

Tests live in `tests/test_core.py` and are run via `python dev.py test`.

## CI Integration

The repo includes a minimal GitHub Actions workflow at `.github/workflows/ci.yml` that runs the same command you use locally:

```yaml
- name: Run dev helper
  run: python dev.py all
```

This keeps local and CI behavior aligned: if it passes locally, it should pass in CI.

## Comparison: dev.py vs Makefiles and Task Runners

Why not just use a Makefile, shell script, or a tool like invoke/nox/doit?

- **Makefiles / shell scripts**: great on Unix, but less friendly on Windows and harder to keep portable. They also introduce another language to remember.
- **Task runners (invoke/nox/doit)**: powerful, but add dependencies and their own configuration models. For many small projects, that’s overkill.
- **Plain Python (`dev.py`)**: uses the language you already know, works cross-platform, and stays dependency-light. You can always graduate to heavier tooling later if you outgrow this pattern.

## Running Tests for This Repo

Once your virtual environment is active and dependencies are installed:

```bash
# Directly via pytest
pytest

# Or via the dev helper
python dev.py test
```

Both should pass.

## Roadmap / Extensions

Some ideas you can build on top of this pattern:

- Add a `clean` task to remove `.pyc` files and build artifacts.
- Add a `check-fmt` task that runs `ruff format --check` or `black --check`.
- Add a `docs` task to build Sphinx or MkDocs documentation.
- Add a `release` task to tag versions and build wheels.
- Parameterize more behavior via environment variables (e.g. `DEV_VERBOSE=1`).

## PLEX Article & Medium

This repo is explained in more detail in the PLEX article:

> https://plexdata.online/post/build-a-one-command-python-dev-helper

You can also follow Dorian’s broader writing on Medium:

> https://medium.com/@doriansotpyrc

## License

This project is licensed under the MIT License.

## SEO Keywords

python dev helper script, python one command run tests, python single entrypoint dev script, pytest ruff mypy single command, plain python task runner, replace Makefile with python script, python local development workflow, python cli for dev tasks, standardize python project commands, lightweight python task runner, python dev.py pattern, run pytest and mypy together
