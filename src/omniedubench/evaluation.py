from __future__ import annotations

import asyncio
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

from .client import ChatClient
from .io import append_jsonl, processed_ids, read_jsonl
from .prompts import JUDGE_SYSTEM_PROMPT, build_judge_prompt


OBJECTIVE_TYPES = {
    "single_choice",
    "multiple_choice",
    "multiple_answer",
    "true_false",
    "choice",
    "单选题",
    "多选题",
    "判断题",
}


def normalize_answer(value: Any) -> str:
    if isinstance(value, list):
        value = ",".join(str(item) for item in value)
    text = unicodedata.normalize("NFKC", str(value or "")).upper().strip()
    text = re.sub(r"^(答案|ANSWER)\s*[:：]\s*", "", text)
    choice_match = re.findall(r"(?<![A-Z])[A-H](?![A-Z])", text)
    if choice_match:
        return "".join(sorted(set(choice_match)))
    return re.sub(r"[\s,，。.;；:：!?！？()（）\[\]{}]", "", text)


def exact_match(reference: Any, prediction: Any) -> bool:
    return normalize_answer(reference) == normalize_answer(prediction)


def is_objective(record: dict[str, Any]) -> bool:
    return str(record.get("type", "")).strip().lower() in OBJECTIVE_TYPES


def parse_judge_response(text: str) -> tuple[bool, str]:
    candidate = text.strip()
    if "```" in candidate:
        candidate = candidate.replace("```json", "").replace("```", "").strip()
    match = re.search(r"\{.*\}", candidate, flags=re.DOTALL)
    if not match:
        raise ValueError(f"judge did not return JSON: {text[:160]}")
    payload = json.loads(match.group(0))
    correct = payload.get("correct")
    if not isinstance(correct, bool):
        raise ValueError("judge JSON field 'correct' must be boolean")
    return correct, str(payload.get("reason", ""))


async def score_file(
    input_path: str | Path,
    output_path: str | Path,
    prediction_field: str,
    mode: str,
    judge: ChatClient | None = None,
    workers: int = 8,
    resume: bool = False,
) -> dict[str, int]:
    output = Path(output_path)
    if output.exists() and not resume:
        raise FileExistsError(f"{output} exists; pass --resume or choose another output")
    if mode not in {"exact", "judge", "auto"}:
        raise ValueError("mode must be exact, judge, or auto")
    if mode in {"judge", "auto"} and judge is None:
        raise ValueError("a judge client is required for judge/auto mode")

    score_field = f"{prediction_field}_correct"
    reason_field = f"{prediction_field}_reason"
    done = processed_ids(output) if resume else set()
    records = [row for row in read_jsonl(input_path) if str(row.get("id")) not in done]
    stats = {"submitted": len(records), "completed": 0, "failed": 0, "skipped": len(done)}
    semaphore = asyncio.Semaphore(max(1, workers))
    write_lock = asyncio.Lock()

    async def process(record: dict[str, Any]) -> None:
        async with semaphore:
            result = dict(record)
            prediction = result.get(prediction_field)
            try:
                use_exact = mode == "exact" or (mode == "auto" and is_objective(result))
                if use_exact:
                    result[score_field] = exact_match(result.get("answer"), prediction)
                    result[reason_field] = "normalized exact match"
                else:
                    assert judge is not None
                    raw = await judge.complete(
                        JUDGE_SYSTEM_PROMPT, build_judge_prompt(result, prediction)
                    )
                    result[score_field], result[reason_field] = parse_judge_response(raw)
            except Exception as exc:
                result["evaluation_error"] = f"{type(exc).__name__}: {exc}"
                stats["failed"] += 1
            else:
                stats["completed"] += 1
            async with write_lock:
                append_jsonl(output, result)

    await asyncio.gather(*(process(record) for record in records))
    return stats
