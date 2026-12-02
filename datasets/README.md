# Evaluation datasets

Store synthetic or approved de-identified examples here. Never commit production tickets, customer records, credentials or confidential documents.

Suggested JSONL schema:
```json
{"id":"rag-001","question":"What is the approved retention period?","expected_answer":"...","source_ids":["policy-001"],"answerable":true,"risk":"normal","difficulty":"medium"}
```
Keep immutable test-set versions and record dataset hash in each evaluation report.
