# OmniEduBench data

The public benchmark package contains **24,602** Chinese question-answer pairs:

| Dimension | Size | Categories | Subjects / competencies |
|:--|--:|--:|--:|
| Knowledge | 18,121 | 6 | 41 |
| Cultivation | 6,481 | 6 | 20 |

The full data files are not committed to the code repository while the final release and licensing review is in progress. This prevents accidental publication of annotation-platform metadata, intermediate model generations, or duplicate artifacts. When released, place the approved JSONL files in this directory; the repository already ignores local data files by default.

## Record schema

Required fields:

| Field | Type | Description |
|:--|:--|:--|
| `id` | string | Stable unique identifier |
| `dimension` | string | `knowledge` or `cultivation` |
| `category` | string | Paper category abbreviation |
| `field` | string | Subject or cultivation competency |
| `type` | string | Question format |
| `question` | string | Question or educational scenario |
| `answer` | string/list | Reference answer |

Optional fields include `options`, `analysis`, `difficulty`, `grade`, `source`, and model-specific prediction fields.

## Category abbreviations

Knowledge: `LP`, `FD`, `HH`, `MH`, `IIS`, `SSEM`.

Cultivation: `CV`, `PD`, `SIS`, `TCS`, `TFS`, `EMH`.

## Local validation

```bash
omniedubench validate data/omniedubench.jsonl
```

Do not upload raw annotation exports. They may contain annotator identifiers, timestamps, comments, and other metadata that is not part of the benchmark.
