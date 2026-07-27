"""Normalize CSV records without inventing missing data.

The module demonstrates a bounded delivery pattern:

* normalize headers to snake_case;
* trim surrounding whitespace while preserving unknown values as ``None``;
* require a stable identifier;
* deduplicate by keeping the record with the latest ISO-8601 timestamp; and
* emit records in deterministic identifier order.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, TextIO

_NON_WORD = re.compile(r"[^a-z0-9]+")


class RecordValidationError(ValueError):
    """Raised when an input row cannot satisfy the declared contract."""


def normalize_header(value: str) -> str:
    """Return a deterministic snake_case representation of a header."""

    normalized = _NON_WORD.sub("_", value.strip().lower()).strip("_")
    if not normalized:
        raise RecordValidationError("column names must contain letters or digits")
    return normalized


def normalize_value(value: Any) -> Any:
    """Trim strings and represent blank strings as missing values."""

    if not isinstance(value, str):
        return value
    cleaned = value.strip()
    return cleaned if cleaned else None


def parse_timestamp(value: Any, field: str, row_number: int) -> datetime:
    """Parse an ISO-8601 timestamp and normalize it to UTC."""

    if not isinstance(value, str) or not value:
        raise RecordValidationError(
            f"row {row_number}: {field!r} must be a non-empty ISO-8601 timestamp"
        )

    candidate = value.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(candidate)
    except ValueError as exc:
        raise RecordValidationError(
            f"row {row_number}: {field!r} is not valid ISO-8601"
        ) from exc

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def normalize_records(
    rows: Iterable[Mapping[str, Any]],
    *,
    id_field: str = "record_id",
    updated_field: str = "updated_at",
) -> list[dict[str, Any]]:
    """Normalize and deduplicate rows.

    If timestamps tie, the later input row wins. Output order is stable by
    normalized identifier.
    """

    normalized_id_field = normalize_header(id_field)
    normalized_updated_field = normalize_header(updated_field)
    winners: dict[str, tuple[datetime, int, dict[str, Any]]] = {}

    for row_number, row in enumerate(rows, start=1):
        normalized: dict[str, Any] = {}
        for key, value in row.items():
            normalized_key = normalize_header(str(key))
            if normalized_key in normalized:
                raise RecordValidationError(
                    f"row {row_number}: duplicate normalized column "
                    f"{normalized_key!r}"
                )
            normalized[normalized_key] = normalize_value(value)

        record_id = normalized.get(normalized_id_field)
        if not isinstance(record_id, str) or not record_id:
            raise RecordValidationError(
                f"row {row_number}: {normalized_id_field!r} is required"
            )

        timestamp = parse_timestamp(
            normalized.get(normalized_updated_field),
            normalized_updated_field,
            row_number,
        )
        normalized[normalized_updated_field] = timestamp.isoformat().replace(
            "+00:00", "Z"
        )

        previous = winners.get(record_id)
        candidate_rank = (timestamp, row_number)
        if previous is None or candidate_rank >= (previous[0], previous[1]):
            winners[record_id] = (timestamp, row_number, normalized)

    return [winners[key][2] for key in sorted(winners, key=str.casefold)]


def read_csv(stream: TextIO) -> list[dict[str, str | None]]:
    """Read CSV rows while preserving source values for normalization."""

    reader = csv.DictReader(stream)
    if not reader.fieldnames:
        raise RecordValidationError("CSV input must include a header row")
    return [dict(row) for row in reader]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Normalize and deduplicate CSV records into JSON."
    )
    parser.add_argument("input", type=Path, help="source CSV path")
    parser.add_argument("output", type=Path, help="destination JSON path")
    parser.add_argument("--id-field", default="record_id")
    parser.add_argument("--updated-field", default="updated_at")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    with args.input.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = read_csv(stream)

    normalized = normalize_records(
        rows,
        id_field=args.id_field,
        updated_field=args.updated_field,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(normalized, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
