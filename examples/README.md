# Development examples

Pass a separately partitioned development JSONL to `omniedubench answer --demonstrations`. Each line must be a JSON object containing:

```json
{"id":"dev_0001","dimension":"knowledge","question":"示例问题","answer":"示例答案"}
```

Use development examples only. Do not pass any of the evaluation files in `data/` as demonstrations. The toolkit records the selected `demonstration_ids` on each prediction row so runs can be audited and reproduced.
