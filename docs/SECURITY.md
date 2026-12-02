# Security and Trust Model

## Threats
Prompt injection (direct/indirect), data leakage, malicious documents, unsafe tool execution, privilege escalation, cross-tenant retrieval, secret leakage, supply-chain compromise, denial of service and model/provider misuse.

## Mandatory controls
- Default autonomy level 0; external tools disabled.
- Tool allowlist per mission; schema validation for arguments.
- Human approval for deployments, production writes, spending and destructive operations.
- No arbitrary shell execution from LLM output; no `eval` or `exec`.
- Secrets only via environment/secret manager; redact logs.
- TLS in transit, encryption at rest, least privilege and tenant isolation.
- File type/size limits, malware scanning where applicable, parser sandboxing.
- Prompt injection defenses: delimit retrieved content, label it untrusted, constrain tools, validate output and enforce policy outside the model.
- Audit mission, model, prompt version, tool calls, approvals and artifact hashes.
- Data classification and provider-specific privacy review before sending content externally.

## Autonomy levels
- **L0:** plan and explain; no external side effects.
- **L1:** read-only tools in approved scope.
- **L2:** write to isolated development workspace/branch; tests allowed.
- **L3:** controlled deployment workflow only after explicit approval and all gates.

No agent can change its own level. L3 is not enabled by default.

## Release blockers
Any unresolved critical/high security finding, missing tenant filter, exposed secret, unapproved external side effect or absent rollback blocks release.
