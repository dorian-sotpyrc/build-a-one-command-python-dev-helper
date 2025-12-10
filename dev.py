from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict, List, Tuple

# Project-specific configuration (tweak when copying to another repo)
PACKAGE_DIR = "src"
PACKAGE_NAME = "calculator"
TEST_PATHS = ["tests"]

# Type alias for task functions
TaskFunc = Callable[[], int]


def run_command(cmd: List[str], description: str) -> int:
    """Run a subprocess command, streaming output, and return its exit code.

    Uses the current Python interpreter for Python modules to avoid PATH issues.
    """

    banner = f"\n=== {description} ==="
    print(banner)
    print("$", " ".join(cmd))
    try:
        result = subprocess.run(cmd, check=False)
    except FileNotFoundError:
        tool = cmd[0]
        print(f"Error: required tool '{tool}' is not installed or not on PATH.")
        return 1
    return result.returncode


def run_tests() -> int:
    """Run pytest on the configured test paths."""

    cmd = [sys.executable, "-m", "pytest", *TEST_PATHS]
    return run_command(cmd, "Running tests (pytest)")


def run_fmt() -> int:
    """Format code using ruff format.

    Adjust this to use black instead if you prefer:
    cmd = [sys.executable, "-m", "black", PACKAGE_DIR, *TEST_PATHS]
    """

    cmd = [sys.executable, "-m", "ruff", "format", PACKAGE_DIR, *TEST_PATHS]
    return run_command(cmd, "Formatting code (ruff format)")


def run_lint() -> int:
    """Lint code using ruff check."""

    cmd = [sys.executable, "-m", "ruff", "check", PACKAGE_DIR, *TEST_PATHS]
    return run_command(cmd, "Linting code (ruff check)")


def run_typecheck() -> int:
    """Run mypy type checks on the package."""

    package_path = str(Path(PACKAGE_DIR) / PACKAGE_NAME)
    cmd = [sys.executable, "-m", "mypy", package_path]
    return run_command(cmd, "Type checking (mypy)")


def run_all() -> int:
    """Run formatter, linter, type checker, and tests in sequence.

    Stops on the first failure and returns its exit code.
    """

    steps: List[Tuple[str, TaskFunc]] = [
        ("fmt", run_fmt),
        ("lint", run_lint),
        ("typecheck", run_typecheck),
        ("test", run_tests),
    ]

    for name, func in steps:
        code = func()
        if code != 0:
            print(f"\nTask '{name}' failed with exit code {code}. Aborting 'all'.")
            return code
    print("\nAll tasks completed successfully.")
    return 0


COMMANDS: Dict[str, Tuple[str, TaskFunc]] = {
    "test": ("Run tests with pytest", run_tests),
    "fmt": ("Format code with ruff format", run_fmt),
    "lint": ("Lint code with ruff check", run_lint),
    "typecheck": ("Run type checks with mypy", run_typecheck),
    "all": ("Run fmt, lint, typecheck, and test", run_all),
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Tiny dev helper: run tests, formatting, linting, and type checks "
            "from a single entrypoint."
        )
    )
    parser.add_argument(
        "command",
        choices=sorted(COMMANDS.keys()),
        help="Which task to run",
    )
    return parser


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    description, func = COMMANDS[args.command]
    print(f"Selected command: {args.command} - {description}")
    return func()


if __name__ == "__main__":  # pragma: no cover - CLI entrypoint
    raise SystemExit(main())
