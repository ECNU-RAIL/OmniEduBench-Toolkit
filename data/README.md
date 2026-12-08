# OmniEduBench Dataset

OmniEduBench is a comprehensive Chinese benchmark for evaluating large language models in education. The dataset covers two complementary dimensions:

- **Knowledge**: subject knowledge, problem solving, and exam-style reasoning across K–12 and higher-education settings.
- **Cultivation**: educational judgment and learner development, including critical thinking, emotional support, values, collaboration, and personalized learning.

## Files

| File | Dimension | Scope |
|:--|:--|:--|
| [`knowledge_k12.jsonl`](knowledge_k12.jsonl) | Knowledge | Primary and secondary education subjects |
| [`knowledge_higher_education.jsonl`](knowledge_higher_education.jsonl) | Knowledge | University courses and professional examinations |
| [`cultivation.jsonl`](cultivation.jsonl) | Cultivation | Educational scenarios across 20 competencies |

All files use UTF-8 encoded [JSON Lines](https://jsonlines.org/): one JSON object per line. Intermediate model predictions, automatic evaluation fields, and annotation-platform metadata are not included.

These are evaluation data files. The paper's few-shot examples are drawn from a separate development set; do not use these evaluation files as the demonstration pool.

## Schema

Every record contains the following fields:

| Field | Type | Description |
|:--|:--|:--|
| `id` | string | Stable record identifier |
| `dimension` | string | `knowledge` or `cultivation` |
| `split` | string | Dataset split name |
| `category` | string | Paper category abbreviation such as `FD`, `HH`, `TCS`, or `EMH` |
| `field` | string | Academic subject or cultivation competency |
| `type` | string | Normalized question format |
| `question` | string | Question or educational scenario |
| `answer` | string | Reference answer |
| `analysis` | string | Reference explanation when available; currently included in the cultivation split |

Example:

```json
{"id":"q_b55c5c571d441c45","dimension":"knowledge","split":"k12","category":"HH","field":"语文","type":"填空题","question":"……","answer":"……"}
```

## Load the dataset

Python standard library:

```python
import json
from pathlib import Path

def load_jsonl(path):
    with Path(path).open(encoding="utf-8") as file:
        return [json.loads(line) for line in file]

k12 = load_jsonl("data/knowledge_k12.jsonl")
higher_education = load_jsonl("data/knowledge_higher_education.jsonl")
cultivation = load_jsonl("data/cultivation.jsonl")
```

Streaming large files:

```python
import json

with open("data/knowledge_k12.jsonl", encoding="utf-8") as file:
    for line in file:
        record = json.loads(line)
        # Run inference or evaluation on record.
```

Using the optional [`datasets`](https://github.com/huggingface/datasets) Python library to read the same local files:

> This example loads JSONL files from the cloned GitHub repository. It does not download the dataset from the Hugging Face Hub.

```python
from datasets import load_dataset

dataset = load_dataset(
    "json",
    data_files={
        "knowledge_k12": "data/knowledge_k12.jsonl",
        "knowledge_higher_education": "data/knowledge_higher_education.jsonl",
        "cultivation": "data/cultivation.jsonl",
    },
)
```

## Citation

If you use OmniEduBench, please cite:

```bibtex
@article{zhang2025omniedubench,
  title   = {OmniEduBench: A Comprehensive Chinese Benchmark for Evaluating Large Language Models in Education},
  author  = {Zhang, Min and Chen, Hao and Chen, Hao and Zhang, Wenqi and Zhu, Didi and Lin, Xin and Jiang, Bo and Zhou, Aimin and Wu, Fei and Kuang, Kun},
  journal = {arXiv preprint arXiv:2510.26422},
  year    = {2025},
  doi     = {10.48550/arXiv.2510.26422}
}
```

Paper: [arXiv:2510.26422](https://arxiv.org/abs/2510.26422)

## Responsible use

The benchmark is intended for research and evaluation. It should not be used as a substitute for qualified educators, clinicians, or other professionals in consequential settings. The Apache-2.0 license in the repository applies to the code; users are responsible for observing the rights and terms associated with the underlying educational materials.
