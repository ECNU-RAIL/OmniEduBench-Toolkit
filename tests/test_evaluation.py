import pytest

from omniedubench.evaluation import exact_match, normalize_answer, parse_judge_response


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("答案：B", "B"), ("B, C", "BC"), (["C", "A"], "AC"), (" 对。 ", "对")],
)
def test_normalize_answer(raw, expected):
    assert normalize_answer(raw) == expected


def test_exact_match_choice_order():
    assert exact_match("AC", "答案：C、A")


def test_parse_judge_response():
    assert parse_judge_response('{"correct": true, "reason": "一致"}') == (True, "一致")
