from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path
from typing import Any

from .client import ChatClient, ClientConfig
from .evaluation import score_file
from .inference import answer_file
from .io import validate_records
from .reporting import build_report, write_report


def _add_client_arguments(parser: argparse.ArgumentParser, *, model_required: bool) -> None:
    parser.add_argument("--model", required=model_required)
    parser.add_argument("--base-url", default=os.getenv("OPENAI_BASE_URL"))
    parser.add_argument("--api-key-env", default="OPENAI_API_KEY")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-tokens", type=int, default=1024)
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--max-retries", type=int, default=3)


def _client(args: argparse.Namespace, model: str | None = None) -> ChatClient:
    api_key = os.getenv(args.api_key_env)
    if not api_key:
        raise SystemExit(f"environment variable {args.api_key_env} is not set")
    return ChatClient(
        ClientConfig(
            model=model or args.model,
            api_key=api_key,
            base_url=args.base_url,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
            timeout=args.timeout,
            max_retries=args.max_retries,
        )
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="omniedubench")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate = subparsers.add_parser("validate", help="validate a benchmark JSONL file")
    validate.add_argument("input", type=Path)

    answer = subparsers.add_parser("answer", help="generate answers with an API model")
    answer.add_argument("input", type=Path)
    answer.add_argument("output", type=Path)
    answer.add_argument("--prediction-field", required=True)
    answer.add_argument("--workers", type=int, default=8)
    answer.add_argument("--resume", action="store_true")
    answer.add_argument("--config", type=Path, help="few-shot preset JSON")
    answer.add_argument("--shots", type=int, choices=(0, 1, 3, 5))
    answer.add_argument("--demonstrations", type=Path)
    answer.add_argument("--seed", type=int)
    _add_client_arguments(answer, model_required=True)

    score = subparsers.add_parser("score", help="score an existing prediction field")
    score.add_argument("input", type=Path)
    score.add_argument("output", type=Path)
    score.add_argument("--prediction-field", required=True)
    score.add_argument("--mode", choices=("exact", "judge", "auto"), default="auto")
    score.add_argument("--workers", type=int, default=8)
    score.add_argument("--resume", action="store_true")
    _add_client_arguments(score, model_required=False)

    report = subparsers.add_parser("report", help="aggregate scores into a JSON report")
    report.add_argument("input", type=Path)
    report.add_argument("output", type=Path)
    report.add_argument("--score-field", required=True)
    return parser


def _print(value: Any) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "validate":
        result = validate_records(args.input)
        _print(result)
        return 0 if result["valid"] else 1

    if args.command == "answer":
        preset: dict[str, Any] = {}
        if args.config:
            with args.config.open(encoding="utf-8") as stream:
                preset = json.load(stream)
            if preset.get("shots") not in (0, 1, 3, 5):
                raise SystemExit("few-shot config shots must be one of 0, 1, 3, or 5")
        shots = args.shots if args.shots is not None else preset.get("shots", 0)
        seed = args.seed if args.seed is not None else preset.get("seed", 42)
        result = asyncio.run(
            answer_file(
                args.input,
                args.output,
                _client(args),
                args.prediction_field,
                workers=args.workers,
                resume=args.resume,
                demonstrations_path=args.demonstrations,
                shots=shots,
                seed=seed,
            )
        )
        _print(result)
        return 0 if result["failed"] == 0 else 2

    if args.command == "score":
        judge = None
        if args.mode in {"judge", "auto"}:
            judge_model = args.model or os.getenv("OMNIEDUBENCH_JUDGE_MODEL")
            if not judge_model:
                raise SystemExit("set --model or OMNIEDUBENCH_JUDGE_MODEL for judge/auto mode")
            judge = _client(args, judge_model)
        result = asyncio.run(
            score_file(
                args.input,
                args.output,
                args.prediction_field,
                args.mode,
                judge=judge,
                workers=args.workers,
                resume=args.resume,
            )
        )
        _print(result)
        return 0 if result["failed"] == 0 else 2

    if args.command == "report":
        report = build_report(args.input, args.score_field)
        write_report(args.output, report)
        _print(report["overall"])
        return 0
    raise AssertionError("unreachable")


if __name__ == "__main__":
    raise SystemExit(main())
