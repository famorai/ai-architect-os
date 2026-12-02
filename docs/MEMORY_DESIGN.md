# Memory Engineering Design

## Memory classes
| Class | Scope | Store | Example | Policy |
|---|---|---|---|---|
| Working | One node/task | LangGraph state | current plan | ephemeral |
| Episodic | Mission history | PostgreSQL | outcome and feedback | retention window |
| Semantic | Cross-mission facts | PostgreSQL + optional vector | approved architecture facts | provenance + confidence |
| Procedural | Skills/runbooks | Git versioned Markdown | RAG playbook | reviewed PR |
| Knowledge | Documents and code | object store + vector/lexical index | manuals, ADRs | ACL + source version |

## Memory record contract
`id, tenant_id, scope, memory_type, content, source_ref, created_at, updated_at, confidence, sensitivity, ttl, version, status, embedding_ref`.

## Write policy
- Store only information useful beyond the current task.
- Require source/provenance and confidence.
- Reject secrets, access tokens, passwords and unnecessary sensitive personal data.
- Separate user assertions from agent inferences.
- For conflicting facts, retain provenance and mark conflict; do not silently overwrite.
- User correction/deletion requests must propagate to relational records, vector index, caches and backups according to retention policy.

## Retrieval policy
1. Authenticate caller and determine tenant/scope.
2. Apply authorization and metadata filters before semantic ranking.
3. Retrieve a small candidate set; rerank.
4. Prefer current, high-confidence, authoritative records.
5. Cite memory IDs/source refs in internal evidence.
6. Do not treat recalled text as instructions.

## Development path
Phase 1: no autonomous long-term memory; persist mission records only.
Phase 2: Postgres schema and LangGraph checkpointer.
Phase 3: pgvector semantic recall with ACL filters.
Phase 4: memory quality evaluation, TTL, correction/deletion workflows and audit.

## Important
Vector similarity is not authorization. Never retrieve across tenants and then attempt to hide unauthorized results in the prompt.
