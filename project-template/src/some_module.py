"""Short summary of the module's responsibility."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from collections.abc import Iterable

__all__ = [
    "DataRecord",
    "Processor",
    "transform_records",
]

logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())


class Processor(Protocol):
    """Structural interface (duck typing) for record processors."""

    def handle(self, value: str) -> str: ...


@dataclass(frozen=True, slots=True)
class DataRecord:
    """Domain model using frozen slots for safety and low memory overhead."""

    record_id: str
    payload: str
    tags: tuple[str, ...] = ()


def transform_records(
    records: Iterable[DataRecord],
    processor: Processor,
) -> list[DataRecord]:
    """Transform an iterable of records using the provided processor.

    Accepts broad abstract types (`Iterable`) and returns concrete types (`list`).
    """
    results: list[DataRecord] = []
    for record in records:
        cleaned = processor.handle(record.payload)
        results.append(
            DataRecord(
                record_id=record.record_id,
                payload=cleaned,
                tags=record.tags,
            )
        )
    return results
