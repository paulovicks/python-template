#!/usr/bin/env python3
# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "httpx>=0.28.0",
# ]
# ///
"""Brief one-line summary of what this script does.

Optional longer description explaining the script's purpose, inputs,
outputs, and any environment variables it expects.
"""

from __future__ import annotations

import argparse
import logging
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

# Configure module-level logger (never use print() for operational logs)
logger = logging.getLogger(__name__)

# Module-level constants in UPPER_SNAKE_CASE
DEFAULT_ENCODING = "utf-8"
DEFAULT_TIMEOUT_SECONDS = 30.0


@dataclass(frozen=True, slots=True)
class AppConfig:
    """Immutable configuration container for the script."""

    input_path: Path
    output_path: Path
    dry_run: bool = False


def parse_args(argv: Sequence[str] | None = None) -> AppConfig:
    """Parse command-line arguments into a typed configuration object."""
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0] if __doc__ else None,
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        required=True,
        help="Path to the input file.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("output.txt"),
        help="Path to the output file.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate inputs without writing changes.",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable debug logging.",
    )

    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z",
    )

    return AppConfig(
        input_path=args.input,
        output_path=args.output,
        dry_run=args.dry_run,
    )


def process_file(config: AppConfig) -> int:
    """Execute core business logic.

    Args:
        config: Validated application configuration.

    Returns:
        Number of items processed.

    Raises:
        FileNotFoundError: If the input file does not exist.
    """
    if not config.input_path.is_file():
        msg = f"Input file not found: {config.input_path}"
        raise FileNotFoundError(msg)

    raw_text = config.input_path.read_text(encoding=DEFAULT_ENCODING)
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]

    logger.info("Loaded %d non-empty lines from %s", len(lines), config.input_path)

    if config.dry_run:
        logger.info("Dry run enabled; skipping write to %s", config.output_path)
        return len(lines)

    config.output_path.parent.mkdir(parents=True, exist_ok=True)
    config.output_path.write_text("\n".join(lines) + "\n", encoding=DEFAULT_ENCODING)
    logger.info("Wrote output to %s", config.output_path)

    return len(lines)


def main(argv: Sequence[str] | None = None) -> int:
    """Entrypoint returning an explicit POSIX exit code."""
    try:
        config = parse_args(argv)
        process_file(config)
    except FileNotFoundError as exc:
        logger.error("%s", exc)
        return 2
    except KeyboardInterrupt:
        logger.warning("Execution interrupted by user.")
        return 130
    except Exception:
        logger.exception("Unhandled error during execution")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
