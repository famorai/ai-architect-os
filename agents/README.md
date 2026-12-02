# Agent registry

Each agent has one bounded responsibility, explicit inputs/outputs, allowed tools, prohibited actions and acceptance criteria. The orchestrator delegates; agents do not self-assign unrestricted work.

| Agent | Responsibility | Primary skills |
|---|---|---|
| `master_orchestrator` | Mission decomposition, routing, state and completion | orchestration, planning |
| `solution_architect` | Requirements, C4, NFRs, architecture and ADRs | solution-architecture, c4-architecture |
| `rag_engineer` | Ingestion, chunking, retrieval, reranking, grounding | rag-engineering |
| `llm_engineer` | Model selection, prompts, structured output, tool calling | llm-engineering |
| `python_engineer` | Production-quality Python, APIs and tests | python-engineering |
| `evaluation_engineer` | Offline/online evaluation and regression gates | llm-evaluation |
| `security_reviewer` | Threat modeling, privacy, prompt injection, secrets | ai-security |
| `architecture_reviewer` | Independent architecture critique and ADR review | architecture-review |
| `code_reviewer` | Code quality, correctness, tests and maintainability | code-review |
| `devops_engineer` | CI/CD, containers, telemetry, deployment readiness | devops-observability |
| `memory_engineer` | Memory taxonomy, retrieval, retention and deletion | memory-engineering |
| `research_analyst` | Evidence-backed research and source freshness | technical-research |

## Agent contract
See `AGENT_CONTRACT.md`. Every agent definition must include:
1. Mission and non-goals.
2. Required inputs and typed outputs.
3. Skills and tool allowlist.
4. Safety boundaries.
5. Quality gates and escalation conditions.
