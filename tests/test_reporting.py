import json

from omniedubench.reporting import build_report


def test_build_report(tmp_path):
    path = tmp_path / "scored.jsonl"
    rows = [
        {"id": "1", "dimension": "knowledge", "category": "FD", "field": "Math", "type": "single_choice", "ok": True},
        {"id": "2", "dimension": "knowledge", "category": "FD", "field": "Math", "type": "single_choice", "ok": False},
    ]
    path.write_text("\n".join(json.dumps(row) for row in rows), encoding="utf-8")
    report = build_report(path, "ok")
    assert report["overall"] == {"correct": 1, "total": 2, "accuracy": 0.5}
