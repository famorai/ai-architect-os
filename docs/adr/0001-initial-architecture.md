# ADR-0001: Initial architecture and technology choices

- Status: Accepted for prototype
- Date: 2026-12-02

## Context
The platform must demonstrate end-to-end LLM/RAG architecture, stateful multi-agent workflows, evaluation, security and operational maturity while remaining usable on a constrained 8 GB RAM WSL2 development environment.

## Decision
- Python + FastAPI for service boundary.
- LangGraph for stateful orchestration and human approval.
- Provider adapter/gateway so hosted APIs and local models can be swapped.
- PostgreSQL + pgvector as the initial durable metadata/vector store.
- Ragas/DeepEval as candidate evaluation frameworks, selected after a small benchmark.
- OpenTelemetry for vendor-neutral traces.
- Docker Compose for reproducible development.
- Human approval and least privilege as default controls.

## Alternatives
- Pure custom orchestration: lower dependency footprint, but more workflow/persistence logic to own.
- CrewAI/AutoGen: viable alternatives; compare based on control-flow, observability, persistence and team familiarity.
- Qdrant: viable vector database; defer until retrieval scale/operational needs justify separate service.
- Fully local LLM: privacy/control benefits, but not suitable for large models on current RAM budget.

## Consequences
More dependencies than a minimal script, but stronger explicit workflow control and testability. Hosted free tiers introduce rate-limit, privacy and availability constraints. The prototype must not use sensitive production data.
