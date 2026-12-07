from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from .client import ChatClient
from .io import append_jsonl, processed_ids, read_jsonl
from .prompts import ANSWER_SYSTEM_PROMPT, build_answer_prompt


async def answer_file(
    input_path: str | Path,
    output_path: str | Path,
    client: ChatClient,
    prediction_field: str,
    workers: int = 8,
    resume: bool = False,
) -> dict[str, int]:
    output = Path(output_path)
    if output.exists() and not resume:
        raise FileExistsError(f"{output} exists; pass --resume or choose another output")

    done = processed_ids(output) if resume else set()
    semaphore = asyncio.Semaphore(max(1, workers))
    write_lock = asyncio.Lock()
    records = [row for row in read_jsonl(input_path) if str(row.get("id")) not in done]
    stats = {"submitted": len(records), "completed": 0, "failed": 0, "skipped": len(done)}

    async def process(record: dict[str, Any]) -> None:
        async with semaphore:
            result = dict(record)
            try:
                result[prediction_field] = await client.complete(
                    ANSWER_SYSTEM_PROMPT, build_answer_prompt(record)
                )
            except Exception as exc:
                result["error"] = f"{type(exc).__name__}: {exc}"
                stats["failed"] += 1
            else:
                stats["completed"] += 1
            async with write_lock:
                append_jsonl(output, result)

    await asyncio.gather(*(process(record) for record in records))
    return stats
