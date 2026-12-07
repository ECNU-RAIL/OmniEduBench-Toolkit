from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from .io import read_jsonl


def _summary(values: list[bool]) -> dict[str, int | float | None]:
    total = len(values)
    correct = sum(values)
    return {
        "correct": correct,
        "total": total,
        "accuracy": round(correct / total, 6) if total else None,
    }


def build_report(path: str | Path, score_field: str) -> dict[str, Any]:
    overall: list[bool] = []
    groups: dict[str, dict[str, list[bool]]] = {
        key: defaultdict(list) for key in ("dimension", "category", "field", "type")
    }
    missing_scores = 0

    for record in read_jsonl(path):
        score = record.get(score_field)
        if not isinstance(score, bool):
            missing_scores += 1
            continue
        overall.append(score)
        for group_name, bucket in groups.items():
            bucket[str(record.get(group_name, "missing"))].append(score)

    return {
        "source": str(Path(path)),
        "score_field": score_field,
        "overall": _summary(overall),
        "missing_scores": missing_scores,
        "breakdown": {
            group_name: {
                label: _summary(values) for label, values in sorted(bucket.items())
            }
            for group_name, bucket in groups.items()
        },
    }


def write_report(path: str | Path, report: dict[str, Any]) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
