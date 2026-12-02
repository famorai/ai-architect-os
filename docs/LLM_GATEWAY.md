# Fase 1 — LLM Gateway

## Implementado
- Registro YAML de aliases e expansão de variáveis de ambiente.
- Contratos de requisição/resposta independentes de provedor.
- Adaptador mock para desenvolvimento offline.
- Adaptador LiteLLM para provedores hospedados.
- Retry limitado para rate limit, timeout e indisponibilidade transitória.
- Um salto de fallback; erros de autenticação/configuração não acionam fallback.
- Normalização de tokens, latência e custo quando informado pelo provedor.
- O gateway não registra o conteúdo dos prompts.

## Instalação e teste offline
```bash
pip install -e ".[dev,gateway]"
cp .env.example .env
# Mantenha LLM_MODEL_ALIAS=default
pytest -q
python scripts/smoke_llm.py
```

## Configurar provedor hospedado
Valide o ID no catálogo atual do provedor e configure no `.env`. Exemplo:
```dotenv
LLM_MODEL_ALIAS=gemini_general
GEMINI_API_KEY=...
GEMINI_MODEL=<id-validado-no-catalogo>
LLM_FALLBACK_ALIAS=groq_fast
GROQ_API_KEY=...
GROQ_MODEL=<id-validado-no-catalogo>
```
Nunca versione `.env` nem envie dados confidenciais a provedores gratuitos sem aprovação.

## Política e limitações
Retry somente para falhas transitórias. Fallback único, sem cadeia recursiva. Erros de autenticação, configuração e requisição não são mascarados. Ainda não há streaming, tool calling, saída estruturada validada, orçamento persistente por missão ou endpoint público. Custo fica `null` quando o provedor não fornece estimativa. Não exponha este gateway publicamente sem autenticação, rate limiting e controles de autorização.
