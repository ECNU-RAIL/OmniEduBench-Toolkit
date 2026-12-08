<div align="center">

# OmniEduBench

### A Comprehensive Chinese Benchmark for Evaluating Large Language Models in Education

[![Paper](https://img.shields.io/badge/arXiv-2510.26422-b31b1b.svg)](https://arxiv.org/abs/2510.26422)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab.svg)](https://www.python.org/)
[![CI](https://github.com/ECNU-RAIL/OmniEduBench-Toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/ECNU-RAIL/OmniEduBench-Toolkit/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/Code-Apache--2.0-green.svg)](LICENSE)
[![RAIL Lab](https://img.shields.io/badge/ECNU-RAIL%20Lab-f39c12.svg)](https://github.com/ECNU-RAIL)

**24,602 questions · 2 educational dimensions · 61 subjects · 12 categories · 11 question types**

[Paper](https://arxiv.org/pdf/2510.26422) · [Dataset](data/README.md) · [Toolkit](#-toolkit) · [Quick Start](#-quick-start) · [Citation](#-citation)

</div>

---

## 🔥 News

- **2025-10-30** — OmniEduBench was released on arXiv.
- **Dataset** — Three benchmark files are provided in [`data/`](data/README.md).
- **Toolkit** — Run inference, paper-aligned 0/1/3/5-shot settings, scoring, and result summaries with the included CLI.

## 🌟 Overview

Most educational benchmarks ask whether a model *knows the answer*. OmniEduBench also asks whether a model can respond with the judgment, support, and guidance expected in real educational settings.

The benchmark evaluates two complementary dimensions:

- **Knowledge** — 18,121 question-answer pairs across 41 subjects and six categories, spanning K-12, university, and professional examinations.
- **Cultivation** — 6,481 scenario-based question-answer pairs across 20 competencies and six categories, including thinking skills, personalized development, emotional support, values, and social interaction.

<p align="center">
  <img src="assets/omniedubench_overview.png" width="96%" alt="Overview of OmniEduBench">
</p>

<p align="center"><em>Figure 1. OmniEduBench covers 41 knowledge subjects and 20 cultivation competencies.</em></p>

### At a glance

| Dimension | Questions | Subjects | Categories | Focus |
|:--|--:|--:|--:|:--|
| Knowledge | 18,121 | 41 | 6 | Subject knowledge, problem solving, and exam-style reasoning |
| Cultivation | 6,481 | 20 | 6 | Pedagogical judgment, learner support, values, and higher-order skills |
| **Total** | **24,602** | **61** | **12** | Comprehensive Chinese educational evaluation |

The knowledge dimension includes 11 common exam formats: single choice, multiple choice, fill-in-the-blank, short answer, composite question, term explanation, true/false, calculation, logical reasoning, case analysis, and essay questions. The paper also introduces **OmniEduBench-HARD**, a challenging subset on which even strong contemporary models remain below 50% accuracy.

## 📦 Dataset and toolkit

This repository contains two parts: the **OmniEduBench dataset** and the **OmniEduBench Toolkit** for running model evaluations on it.

| Part | Contents |
|:--|:--|
| Dataset | K–12 knowledge, higher-education knowledge, and cultivation JSONL files in [`data/`](data/README.md) |
| Toolkit | Prompt construction, API-based inference, exact/LLM-assisted scoring, validation, and reports in [`src/omniedubench/`](src/omniedubench/) |

The paper evaluates zero-shot and 1/3/5-shot prompting. Few-shot examples come from a development set separate from evaluation. Supply that development JSONL with `--demonstrations`; the released evaluation files are not used as demonstrations.

## 🧭 Evaluation pipeline

```text
Benchmark JSONL
      │
      ├── validate ───────────────► schema and duplicate report
      │
      ├── answer ─────────────────► model predictions (resumable)
      │                                  │
      │                                  ▼
      └────────────────────────────► score
                                         │
                          exact match ────┤── LLM-assisted judge
                                         │
                                         ▼
                                      report
                               overall/category/field metrics
```

- Choice and true/false questions use deterministic normalized matching.
- Open-ended questions can use an OpenAI-compatible judge endpoint.
- Every command streams JSONL, preserves source fields, and supports safe resume behavior.
- API credentials are read from environment variables; no keys are stored in source code.

## 🚀 Quick start

### 1. Installation

```bash
git clone https://github.com/ECNU-RAIL/OmniEduBench-Toolkit.git
cd OmniEduBench-Toolkit
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e .
```

For development and tests:

```bash
python -m pip install -e ".[dev]"
pytest
```

### 2. Validate a benchmark file

```bash
omniedubench validate examples/sample.jsonl
```

### 3. Generate model answers

The inference client works with OpenAI-compatible APIs, including local vLLM/SGLang endpoints.

```bash
export OPENAI_API_KEY="your-key"               # Windows PowerShell: $env:OPENAI_API_KEY="your-key"
export OPENAI_BASE_URL="https://api.openai.com/v1"

omniedubench answer data/knowledge_k12.jsonl outputs/predictions.jsonl \
  --model gpt-4o \
  --prediction-field gpt_4o_answer \
  --workers 8 \
  --resume
```

To run a paper-aligned few-shot setting, pass a separate development JSONL containing `id`, `dimension`, `question`, and `answer`. The selected examples are reproducible for each evaluation record and seed.

```bash
omniedubench answer data/knowledge_k12.jsonl outputs/predictions_3shot.jsonl \
  --model gpt-4o \
  --prediction-field gpt_4o_answer \
  --shots 3 \
  --demonstrations path/to/development.jsonl \
  --seed 42
```

Use `--shots 0`, `1`, `3`, or `5`. The matching presets are in [`configs/few_shot/`](configs/few_shot/). To use one, replace `--shots 3 --seed 42` with `--config configs/few_shot/3-shot.json`. The selected `demonstration_ids` are included on each prediction row. The paper describes the shot count and separate development split, but does not provide the exact demonstration-selection procedure in its main text; this toolkit uses a seeded per-question sample. Record the development file and seed when reporting results.

For a local endpoint without authentication, set `OPENAI_API_KEY=EMPTY` and point `OPENAI_BASE_URL` to the server.

### 4. Score predictions

Deterministic scoring is sufficient for closed-form questions:

```bash
omniedubench score outputs/predictions.jsonl outputs/scored.jsonl \
  --prediction-field gpt_4o_answer \
  --mode exact
```

Use the LLM judge for open-ended answers:

```bash
export OMNIEDUBENCH_JUDGE_MODEL="gpt-4o"

omniedubench score outputs/predictions.jsonl outputs/scored.jsonl \
  --prediction-field gpt_4o_answer \
  --mode auto \
  --workers 8 \
  --resume
```

`auto` uses exact matching for objective questions and the configured judge for open-ended questions.

### 5. Build a report

```bash
omniedubench report outputs/scored.jsonl outputs/report.json \
  --score-field gpt_4o_answer_correct
```

The report contains overall accuracy and breakdowns by dimension, category, subject/competency, and question type.

## 📁 Repository structure

```text
OmniEduBench/
├── assets/                    # Paper figures used by the README
├── configs/
│   └── few_shot/              # 0/1/3/5-shot presets
├── data/                      # Benchmark data, schema, and loading guide
├── examples/                  # Synthetic example and development-set format
├── prompts/                   # Prompt-template guide; implementation is versioned in code
├── src/omniedubench/
│   ├── cli.py                 # Command-line interface
│   ├── client.py              # Async OpenAI-compatible client
│   ├── inference.py           # Resumable generation and demonstration tracking
│   ├── evaluation.py          # Exact and LLM-assisted scoring
│   ├── io.py                  # Streaming JSONL utilities
│   ├── prompts.py             # Zero/few-shot prompt construction
│   └── reporting.py           # Aggregate metrics
└── tests/                     # Offline unit tests
```

## 🧾 Data format

Each JSONL record follows this minimal schema:

```json
{
  "id": "knowledge_000001",
  "dimension": "knowledge",
  "category": "FD",
  "field": "Secondary mathematics",
  "type": "single_choice",
  "question": "...",
  "options": {"A": "...", "B": "...", "C": "...", "D": "..."},
  "answer": "B"
}
```

See [data/README.md](data/README.md) for split descriptions, field definitions, and loading examples.

## 📊 Main findings

The paper evaluates 11 mainstream open- and closed-source LLMs. Its results show that educational competence remains far from solved:

- Only Gemini 2.5 Pro exceeds 60% accuracy on the knowledge dimension.
- On the cultivation dimension, the strongest evaluated model still trails human performance by nearly 30 percentage points.
- OmniEduBench-HARD remains below 50% accuracy for state-of-the-art systems evaluated in the paper.

Please refer to the [paper](https://arxiv.org/abs/2510.26422) for complete settings, model versions, and per-category results.

## 🤝 Contributing

Issues and pull requests are welcome. Please do not commit model outputs, raw annotation exports, API keys, or private endpoint URLs. Run `pytest` before opening a pull request.

## 📜 License

The code in this repository is released under the [Apache License 2.0](LICENSE). Benchmark data may be subject to separate terms described in [data/README.md](data/README.md).

## 📝 Citation

If you find OmniEduBench useful, please cite:

```bibtex
@article{zhang2025omniedubench,
  title   = {OmniEduBench: A Comprehensive Chinese Benchmark for Evaluating Large Language Models in Education},
  author  = {Zhang, Min and Chen, Hao and Chen, Hao and Zhang, Wenqi and Zhu, Didi and Lin, Xin and Jiang, Bo and Zhou, Aimin and Wu, Fei and Kuang, Kun},
  journal = {arXiv preprint arXiv:2510.26422},
  year    = {2025},
  doi     = {10.48550/arXiv.2510.26422}
}
```

<div align="center">

Made with ❤️ by researchers from East China Normal University, Zhejiang University, and Imperial College London.

</div>
