#!/usr/bin/env python3

"""Generic standalone task script for project maintenance and checks."""

from __future__ import annotations

import argparse
import logging
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

__all__ = ["TaskOptions", "clean_artifacts", "main", "parse_args"]

logger = logging.getLogger(__name__)

DEFAULT_ARTIFACTS: tuple[str, ...] = (
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    ".pyright",
    ".ty_cache",
    "__pycache__",
)


@dataclass(frozen=True, slots=True)
class TaskOptions:
    """Options for running a standalone maintenance task."""

    root: Path
    dry_run: bool = False
    verbose: bool = False


def configure_logging(*, verbose: bool = False) -> None:
    """Configure console logging for standalone script execution."""
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z",
    )


def parse_args(argv: Sequence[str] | None = None) -> TaskOptions:
    """Parse CLI flags for the standalone task script."""
    parser = argparse.ArgumentParser(
        description="Run a generic project maintenance task.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Repository or target root directory.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview actions without modifying or removing files.",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable debug logging.",
    )

    args = parser.parse_args(argv)
    return TaskOptions(
        root=args.root.expanduser().resolve(),
        dry_run=args.dry_run,
        verbose=args.verbose,
    )


def clean_artifacts(
    root: Path,
    *,
    targets: Sequence[str] = DEFAULT_ARTIFACTS,
    dry_run: bool = False,
) -> int:
    """Remove common build/cache directories under root and return count removed."""
    if not root.exists():
        msg = f"Root path does not exist: {root}"
        raise FileNotFoundError(msg)

    removed = 0
    for candidate in root.rglob("*"):
        if candidate.name in targets and candidate.is_dir():
            if dry_run:
                logger.info("[dry-run] Would remove %s", candidate)
            else:
                shutil.rmtree(candidate, ignore_errors=True)
                logger.info("Removed %s", candidate)
            removed += 1

    return removed


def main(argv: Sequence[str] | None = None) -> int:
    """Entrypoint for standalone execution via `uv run scripts/task.py`."""
    options = parse_args(argv)
    configure_logging(verbose=options.verbose)

    try:
        count = clean_artifacts(options.root, dry_run=options.dry_run)
    except FileNotFoundError as exc:
        logger.error("%s", exc)
        return 2
    except KeyboardInterrupt:
        logger.warning("Interrupted.")
        return 130
    except Exception:
        logger.exception("Task failed unexpectedly")
        return 1

    logger.info("Task complete (%d target directory/directories).", count)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
