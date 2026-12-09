"""Core domain logic, configuration models, and logging setup."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

__all__ = [
    "AppConfig",
    "AppResult",
    "configure_logging",
    "run",
]

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class AppConfig:
    """Shared input configuration for CLI, GUI, or programmatic callers."""

    target: Path = field(default_factory=Path.cwd)
    dry_run: bool = False
    debug: bool = False


@dataclass(frozen=True, slots=True)
class AppResult:
    """Structured result returned by core execution."""

    ok: bool
    summary: str
    items_processed: int = 0
    exit_code: int = 0


def configure_logging(*, debug: bool = False, handler: logging.Handler | None = None) -> None:
    """Configure logging without hardcoding a specific UI sink."""
    root = logging.getLogger()
    root.setLevel(logging.DEBUG if debug else logging.INFO)

    if handler is not None:
        root.handlers = [handler]
    elif not root.handlers:
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(
            logging.Formatter(
                fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
                datefmt="%Y-%m-%dT%H:%M:%S%z",
            )
        )
        root.addHandler(stream_handler)


def run(
    config: AppConfig,
    *,
    on_progress: Callable[[int, str], None] | None = None,
) -> AppResult:
    """Execute core workflow independent of CLI or GUI frameworks."""
    if not config.target.exists():
        msg = f"Target path does not exist: {config.target}"
        logger.error("%s", msg)
        return AppResult(ok=False, summary=msg, exit_code=2)

    entries = list(config.target.iterdir()) if config.target.is_dir() else [config.target]
    total = len(entries)

    for idx, entry in enumerate(entries, start=1):
        logger.debug("Processing %s (%d/%d)", entry.name, idx, total)
        if on_progress is not None:
            on_progress(idx, f"Processed {entry.name}")

    mode = "Dry-run checked" if config.dry_run else "Processed"
    summary = f"{mode} {total} item(s) at {config.target}."
    logger.info("%s", summary)
    return AppResult(ok=True, summary=summary, items_processed=total, exit_code=0)
