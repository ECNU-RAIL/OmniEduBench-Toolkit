import json

from omniedubench.io import validate_records


def test_validate_sample(tmp_path):
    path = tmp_path / "sample.jsonl"
    records = [
        {
            "id": "a",
            "dimension": "knowledge",
            "category": "FD",
            "field": "Math",
            "type": "single_choice",
            "question": "1+1?",
            "answer": "A",
        },
        {
            "id": "b",
            "dimension": "cultivation",
            "category": "EMH",
            "field": "Growth mindset",
            "type": "single_choice",
            "question": "Best response?",
            "answer": "B",
        },
    ]
    path.write_text("\n".join(json.dumps(row) for row in records), encoding="utf-8")
    report = validate_records(path)
    assert report["valid"] is True
    assert report["records"] == 2
