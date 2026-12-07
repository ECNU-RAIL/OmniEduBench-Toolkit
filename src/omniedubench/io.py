from __future__ import annotations

import json
from collections.abc import Iterable, Iterator, Mapping
from pathlib import Path
from typing import Any


REQUIRED_FIELDS = ("id", "dimension", "category", "field", "type", "question", "answer")
VALID_DIMENSIONS = {"knowledge", "cultivation"}


def read_jsonl(path: str | Path) -> Iterator[dict[str, Any]]:
    """Yield JSON objects from *path* without loading the entire file."""
    source = Path(path)
    with source.open("r", encoding="utf-8") as stream:
        for line_number, raw in enumerate(stream, start=1):
            if not raw.strip():
                continue
            try:
                value = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{source}:{line_number}: invalid JSON: {exc.msg}") from exc
            if not isinstance(value, dict):
                raise ValueError(f"{source}:{line_number}: expected an object")
            yield value


def append_jsonl(path: str | Path, record: Mapping[str, Any]) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")


def write_jsonl(path: str | Path, records: Iterable[Mapping[str, Any]]) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="\n") as stream:
        for record in records:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")


def processed_ids(path: str | Path, id_field: str = "id") -> set[str]:
    source = Path(path)
    if not source.exists():
        return set()
    return {str(row[id_field]) for row in read_jsonl(source) if row.get(id_field) is not None}


def validate_records(path: str | Path) -> dict[str, Any]:
    seen: set[str] = set()
    duplicates: list[str] = []
    missing: dict[str, int] = {field: 0 for field in REQUIRED_FIELDS}
    dimensions: dict[str, int] = {}
    total = 0

    for record in read_jsonl(path):
        total += 1
        for field in REQUIRED_FIELDS:
            if field not in record or record[field] in (None, ""):
                missing[field] += 1
        record_id = str(record.get("id", ""))
        if record_id in seen:
            duplicates.append(record_id)
        seen.add(record_id)
        dimension = str(record.get("dimension", "missing"))
        dimensions[dimension] = dimensions.get(dimension, 0) + 1

    bad_dimensions = sorted(set(dimensions) - VALID_DIMENSIONS)
    return {
        "path": str(Path(path)),
        "records": total,
        "unique_ids": len(seen),
        "duplicate_ids": duplicates,
        "missing_fields": {key: value for key, value in missing.items() if value},
        "dimensions": dimensions,
        "unexpected_dimensions": bad_dimensions,
        "valid": not duplicates and not any(missing.values()) and not bad_dimensions,
    }
