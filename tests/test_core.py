"""Unit tests for core domain logic, configuration, and logging."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

import pytest

from project_template.core import AppConfig, AppResult, configure_logging, run

if TYPE_CHECKING:
    from pathlib import Path


def test_app_config_defaults() -> None:
    """AppConfig initializes with sensible defaults."""
    config = AppConfig()
    assert config.target.exists()
    assert config.dry_run is False
    assert config.debug is False


def test_run_missing_target_returns_error(tmp_path: Path) -> None:
    """run() returns a failure result when target path does not exist."""
    missing = tmp_path / "does_not_exist"
    result = run(AppConfig(target=missing))

    assert result == AppResult(
        ok=False,
        summary=f"Target path does not exist: {missing}",
        items_processed=0,
        exit_code=2,
    )


def test_run_single_file_target(tmp_path: Path) -> None:
    """run() processes a single file and reports progress."""
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("hello\n", encoding="utf-8")

    progress_events: list[tuple[int, str]] = []
    result = run(
        AppConfig(target=sample_file),
        on_progress=lambda step, msg: progress_events.append((step, msg)),
    )

    assert result.ok is True
    assert result.exit_code == 0
    assert result.items_processed == 1
    assert str(sample_file) in result.summary
    assert progress_events == [(1, "Processed sample.txt")]


def test_run_directory_target_dry_run(tmp_path: Path) -> None:
    """run() iterates entries in a directory and reflects dry_run in summary."""
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    (tmp_path / "b.txt").write_text("b", encoding="utf-8")

    result = run(AppConfig(target=tmp_path, dry_run=True))

    assert result.ok is True
    assert result.exit_code == 0
    assert result.items_processed == 2
    assert result.summary.startswith("Dry-run checked 2 item(s)")


@pytest.mark.parametrize(
    ("debug", "expected_level"),
    [
        (False, logging.INFO),
        (True, logging.DEBUG),
    ],
)
def test_configure_logging_sets_root_level(debug: bool, expected_level: int) -> None:
    """configure_logging() applies the expected log level on the root logger."""
    root = logging.getLogger()
    original_level = root.level
    original_handlers = list(root.handlers)

    try:
        configure_logging(debug=debug, handler=logging.NullHandler())
        assert root.level == expected_level
    finally:
        root.setLevel(original_level)
        root.handlers = original_handlers
