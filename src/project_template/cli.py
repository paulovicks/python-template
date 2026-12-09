"""Command-line interface adapter around core application logic."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from project_template.core import AppConfig, configure_logging, run

if TYPE_CHECKING:
    from collections.abc import Sequence

__all__ = ["build_parser", "main", "parse_args"]


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="my-cli",
        description="Run the workflow from the command line.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "-t",
        "--target",
        type=Path,
        default=Path.cwd(),
        help="Target file or directory path.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview actions without mutating state.",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable verbose debug logging.",
    )
    return parser


def parse_args(argv: Sequence[str] | None = None) -> AppConfig:
    """Parse CLI arguments into an immutable AppConfig."""
    args = build_parser().parse_args(argv)
    return AppConfig(
        target=args.target,
        dry_run=args.dry_run,
        debug=args.debug,
    )


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint returning a process exit code."""
    config = parse_args(argv)
    configure_logging(debug=config.debug)

    try:
        result = run(config)
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
    except Exception as exc:
        print(f"Unexpected error: {exc}", file=sys.stderr)
        return 1

    stream = sys.stdout if result.ok else sys.stderr
    print(result.summary, file=stream)
    return result.exit_code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
