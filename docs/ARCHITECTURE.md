# Architecture Overview

## Logical components
1. **Experience/API:** FastAPI, CLI and later UI.
2. **Orchestration:** LangGraph state graph; deterministic nodes for policy, routing, validation and persistence; LLM nodes for bounded reasoning tasks.
3. **Agent layer:** specialists defined in `agents/`; shared agent contract.
4. **Model gateway:** provider adapters (LiteLLM or direct adapters), model registry, fallback and budget enforcement.
5. **Knowledge/RAG:** ingestion workers, parser, chunker, embeddings, hybrid search, reranker and citation assembly.
6. **Memory:** LangGraph checkpointer for thread state; PostgreSQL for durable facts/metadata; pgvector or Qdrant for semantic retrieval.
7. **Tools:** MCP/API/CLI adapters with per-mission allowlists and approval gates.
8. **Quality and operations:** evaluator, reviewer board, OpenTelemetry, audit and CI/CD.

## Runtime flow
1. API validates the mission envelope and autonomy level.
2. Policy node checks scope, data classification, budget and allowed tools.
3. Planner decomposes work and assigns bounded tasks.
4. Specialists execute in isolated task contexts.
5. Integrator validates schemas and evidence.
6. Evaluator runs deterministic tests and quality metrics.
7. Security and architecture/code reviewers inspect material changes.
8. Approval node pauses for human authorization when required.
9. Artifact registry stores outputs, traces, model/prompt versions and decisions.

## Key decisions
- LangGraph is the preferred orchestration runtime because explicit graph state, persistence and human-in-the-loop are important. It does not remove the need for application-level security.
- Keep provider/model selection behind an adapter. Free endpoints are optional development capacity, not an availability guarantee.
- Start with Postgres + pgvector to reduce operational components. Adopt Qdrant only when measured scale/operations justify it.
- Use deterministic workflow steps for gates, routing, validation and side effects.
- Do not create a self-modifying production agent. Improvement proposals become reviewed pull requests.

## Deployment evolution
- Local: one API process + mock model, then one remote model.
- Development: Docker Compose with PostgreSQL/pgvector.
- Homologation: isolated environment, synthetic/de-identified data, evaluation gates.
- Production: managed secrets, private networking, identity/authorization, audit, SLOs, backups, disaster recovery and change approval.
