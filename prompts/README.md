# Prompt templates

The answer prompt template is implemented in [`src/omniedubench/prompts.py`](../src/omniedubench/prompts.py) as `build_answer_prompt`.

- **0-shot**: task instructions followed by the evaluation question.
- **1/3/5-shot**: the same instructions with the selected development examples and their reference answers prepended.

The LLM judge template is implemented in the same module as `build_judge_prompt`. Keeping the templates in code makes the exact prompt used by the CLI explicit and versioned with the toolkit.
