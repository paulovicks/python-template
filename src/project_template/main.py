"""Brief summary of what this module or application does."""

from __future__ import annotations

import logging
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

__all__ = [
    "AppConfig",
    "AppResult",
    "configure_logging",
    "main",
    "run",
]

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class AppConfig:
    """Shared configuration passed from a CLI, GUI, or test caller."""

    workspace: Path = field(default_factory=Path.cwd)
    debug: bool = False


@dataclass(frozen=True, slots=True)
class AppResult:
    """Structured outcome returned by core execution."""

    ok: bool
    message: str = ""
    exit_code: int = 0


def configure_logging(*, debug: bool = False) -> None:
    """Configure application-wide logging for scripts, CLIs, or GUIs."""
    logging.basicConfig(
        level=logging.DEBUG if debug else logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z",
    )


def run(config: AppConfig) -> AppResult:
    """Core application or workflow logic (UI-agnostic).

    Replace or extend this with your CLI command handler, GUI event loop
    bootstrapper, or script workflow.
    """
    if not config.workspace.exists():
        msg = f"Workspace does not exist: {config.workspace}"
        logger.error("%s", msg)
        return AppResult(ok=False, message=msg, exit_code=2)

    logger.debug("Running with workspace=%s", config.workspace)
    return AppResult(ok=True, message="Completed successfully.", exit_code=0)


def main(argv: Sequence[str] | None = None) -> int:
    """Default entrypoint wired to console or GUI scripts in pyproject.toml."""
    _ = argv  # Parse CLI args or launch GUI here when wiring a specific interface
    config = AppConfig()
    configure_logging(debug=config.debug)

    try:
        result = run(config)
    except KeyboardInterrupt:
        logger.warning("Interrupted by user.")
        return 130
    except Exception:
        logger.exception("Unhandled error")
        return 1

    return result.exit_code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
