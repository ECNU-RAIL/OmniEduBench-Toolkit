from __future__ import annotations

import asyncio
import hashlib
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
    demonstrations_path: str | Path | None = None,
    shots: int = 0,
    seed: int = 42,
) -> dict[str, int]:
    if shots < 0:
        raise ValueError("shots must be non-negative")
    if shots and demonstrations_path is None:
        raise ValueError("a separate development JSONL is required when shots > 0")
    demonstrations = list(read_jsonl(demonstrations_path)) if demonstrations_path else []
    if shots and len(demonstrations) < shots:
        raise ValueError(f"development JSONL has fewer than {shots} examples")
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
                candidates = [
                    row
                    for row in demonstrations
                    if str(row.get("id")) != str(record.get("id"))
                    and row.get("dimension") == record.get("dimension")
                ]
                if len(candidates) < shots:
                    raise ValueError("not enough same-dimension development examples")
                digest = hashlib.sha256(f"{seed}:{record.get('id')}".encode()).digest()
                rng_seed = int.from_bytes(digest[:8], "big")
                selected = sorted(
                    candidates,
                    key=lambda row: hashlib.sha256(
                        f"{rng_seed}:{row.get('id')}".encode()
                    ).digest(),
                )[:shots]
                result["demonstration_ids"] = [str(row.get("id", "")) for row in selected]
                result[prediction_field] = await client.complete(
                    ANSWER_SYSTEM_PROMPT, build_answer_prompt(record, selected)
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
