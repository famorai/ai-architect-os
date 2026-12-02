# Evaluation Strategy

## Evaluation layers
1. Unit/contract tests: deterministic functions, schemas, adapters and policy.
2. Retrieval: recall@k, precision@k, MRR/nDCG, context precision/recall.
3. Generation: faithfulness, answer relevancy, citation correctness, abstention quality.
4. Agent workflow: task success, tool correctness, policy compliance, retries, cost and latency.
5. Human review: usefulness, completeness, factuality and operational readiness.

## Dataset
Maintain versioned JSONL with: question, expected answer or rubric, source document IDs, expected citations, answerability, risk category and difficulty. Keep train/dev/test sets separate. Include no-answer and adversarial cases.

## Release gates (initial proposed targets; calibrate against baseline)
- 100% unit/contract tests pass.
- No critical/high security findings.
- Citation correctness >= 95% on the curated test set.
- Faithfulness >= 0.90 on the selected evaluator, validated with human samples.
- No regression greater than 3 percentage points against baseline on core metrics.
- p95 latency and cost within the mission budget.
- Human approval for production-impacting release.

These are starting targets, not universal truths. Document evaluator version, model, prompt, corpus, chunking, embedding and index configuration for every run.
