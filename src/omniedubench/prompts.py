from __future__ import annotations

from typing import Any


ANSWER_SYSTEM_PROMPT = "你是一名严谨的中文教育测评助手。请严格遵循题目要求，只输出最终答案，不输出思考过程。"
JUDGE_SYSTEM_PROMPT = "你是一名严格、公正的教育测评专家。你需要判断模型答案与参考答案在语义上是否等价。"


def _format_options(options: Any) -> str:
    if isinstance(options, dict):
        return "\n".join(f"{key}. {value}" for key, value in options.items())
    if isinstance(options, list):
        return "\n".join(str(value) for value in options)
    return str(options or "")


def build_answer_prompt(
    record: dict[str, Any], demonstrations: list[dict[str, Any]] | None = None
) -> str:
    options = _format_options(record.get("options"))
    option_block = f"\n选项：\n{options}" if options else ""
    prompt = ""
    if demonstrations:
        prompt += "以下是同类任务的示例，请参考作答格式：\n\n"
        for index, example in enumerate(demonstrations, start=1):
            prompt += (
                f"示例 {index}\n题目：{example.get('question', '')}\n"
                f"答案：{example.get('answer', '')}\n\n"
            )
    return prompt + (
        "请回答下面的题目。选择题只输出选项字母；判断题只输出“对”或“错”；"
        "其他题型给出简洁、直接的答案。\n\n"
        f"维度：{record.get('dimension', '')}\n"
        f"学科/能力：{record.get('field', '')}\n"
        f"题型：{record.get('type', '')}\n"
        f"题目：{record.get('question', '')}{option_block}"
    )


def build_judge_prompt(record: dict[str, Any], prediction: Any) -> str:
    return (
        "请判断模型答案是否正确。允许表达方式不同，但核心含义必须与参考答案一致；"
        "若参考答案包含多个要点，模型答案必须覆盖关键要点。\n\n"
        f"题型：{record.get('type', '')}\n"
        f"题目：{record.get('question', '')}\n"
        f"参考答案：{record.get('answer', '')}\n"
        f"模型答案：{prediction}\n\n"
        "只输出 JSON：{\"correct\": true 或 false, \"reason\": \"一句话理由\"}"
    )
