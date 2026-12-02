# Roadmap

## Phase 0 — Environment and baseline
- [ ] Create Git repository; default branch `master`.
- [ ] Confirm Python 3.11+, Docker/Compose, Git and virtual environment.
- [ ] Install project in editable mode; run API and tests.
- [ ] Keep `LLM_PROVIDER=mock`; verify no external call occurs.
**Exit:** health endpoint and tests pass.

## Phase 1 — Model gateway
- [ ] Implement provider adapter and model registry.
- [ ] Connect one provider; add timeout, retry, rate-limit and fallback.
- [ ] Add model capability metadata and data-handling policy.
- [ ] Test unavailable model, rate limit and malformed output.
**Exit:** provider can be switched by config without changing agent logic.

## Phase 2 — Single bounded workflow
- [ ] Add LangGraph state graph: intake → policy → plan → response → review.
- [ ] Add structured mission schema and audit record.
- [ ] Add interrupt/approval point.
**Exit:** repeatable mission execution with persisted state.

## Phase 3 — Multi-agent specialists
- [ ] Implement architect, RAG engineer, Python engineer and reviewers.
- [ ] Add task envelopes and typed handoff.
- [ ] Enforce independent reviewer and bounded retries.
**Exit:** one end-to-end mission completed with evidence and review.

## Phase 4 — RAG
- [ ] Build ingestion for Markdown/PDF and provenance metadata.
- [ ] Add chunking and embeddings; index in pgvector.
- [ ] Add hybrid retrieval and reranking.
- [ ] Build gold dataset and baseline metrics.
**Exit:** answers cite source passages; no-answer behavior evaluated.

## Phase 5 — Memory
- [ ] Add Postgres mission store and LangGraph checkpointer.
- [ ] Add long-term memory schema, ACL, TTL and deletion.
- [ ] Add memory quality tests.
**Exit:** controlled cross-session recall with provenance.

## Phase 6 — Security and observability
- [ ] Threat model and adversarial tests.
- [ ] OpenTelemetry traces, structured logs and metrics.
- [ ] CI lint/type/test/security/evaluation gates.
**Exit:** reviewable release candidate.

## Phase 7 — Portfolio and production readiness
- [ ] Build a realistic case study with synthetic/de-identified data.
- [ ] Publish C4 diagrams, ADRs, benchmark report and demo.
- [ ] Document SLOs, runbooks, backup/restore and rollback.
**Exit:** reproducible portfolio project; production readiness independently assessed.
