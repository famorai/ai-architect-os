# AI Architect OS
**Autonomous AI Solution Architecture & Engineering Platform**

Plataforma multiagente para projetar, implementar, avaliar e operar soluções corporativas com LLM, RAG e agentes. O projeto foi desenhado para começar em modo local/dev, usar APIs gratuitas quando disponíveis e evoluir para produção com controles explícitos.

> **Princípio:** autonomia para pesquisar, planejar, gerar código e testar em sandbox; aprovação humana para publicação, gastos, mudanças destrutivas, credenciais e produção.

## Objetivos de aprendizagem e evidência profissional
- Arquitetura end-to-end, C4, ADRs e trade-offs.
- RAG: ingestão, parsing, chunking, embeddings, retrieval, reranking, geração e citações.
- LangGraph: workflows stateful, checkpoints, memória e human-in-the-loop.
- Python, APIs, testes, segurança, observabilidade e avaliação.
- Portfólio: estudos de caso reproduzíveis, benchmarks e decisões documentadas.

## Estado do projeto
**Foundation / scaffold inicial.** O esqueleto contém contratos, prompts, skills, agentes, arquitetura, API mínima, testes iniciais e configuração. Não é um produto pronto para produção. Evolua por fases e mantenha as evidências de cada etapa.

## Stack de referência
- Python 3.11+
- LangGraph para orquestração stateful; LangChain apenas onde suas integrações agregarem valor.
- FastAPI para API.
- PostgreSQL + pgvector para dados relacionais e vetores; Qdrant é alternativa quando houver necessidade operacional específica.
- LiteLLM como gateway/adaptador multi-provedor (validar compatibilidade e versão).
- Ragas e/ou DeepEval para avaliação RAG; pytest para testes.
- OpenTelemetry para tracing; logs estruturados.
- Docker Compose para desenvolvimento.
- MCP para ferramentas externas, com allowlist e permissões mínimas.

## Requisitos locais recomendados
- Linux/WSL2, Python 3.11+, Git, Docker Engine/Compose.
- 8 GB RAM: use APIs remotas; não tente hospedar modelos grandes localmente. Ollama é opcional para modelos pequenos quantizados e experimentos, sujeito à memória disponível.
- Chaves de API armazenadas em `.env` local, nunca commitadas.

## Quick start
```bash
git clone <URL_DO_SEU_REPOSITORIO>
cd ai-architect-os
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
cp .env.example .env
# Edite .env e configure apenas um provedor inicialmente.
uvicorn src.ai_architect_os.api.main:app --reload
```

Em outro terminal:
```bash
curl http://127.0.0.1:8000/health
```

Execução de testes:
```bash
pytest -q
```

## Primeira missão
Leia `docs/ROADMAP.md` e execute somente a Fase 0 e a Fase 1. A primeira entrega funcional é um endpoint de saúde, configuração validada, seleção de provedor e uma missão que produz plano estruturado sem executar ferramentas externas.

## Estrutura
```text
agents/                 Definições e contratos dos agentes
skills/                 Conhecimento operacional reutilizável
prompts/                System prompts versionados
config/                 Modelos, políticas e avaliação
docs/                   Arquitetura, segurança, ADRs e roadmap
src/ai_architect_os/    Código da aplicação
tests/                  Testes automatizados
scripts/                Rotinas locais e manutenção
```

## Governança
- Toda missão tem objetivo, escopo, restrições, critérios de aceite e nível de autonomia.
- Agentes especialistas não alteram seus próprios contratos ou políticas.
- Revisores são independentes do agente que produziu a entrega.
- Falhas, alucinações, custos e latência são registrados como evidência.
- Não armazenar dados sensíveis em provedores gratuitos sem aprovação de segurança e análise dos termos.
- Melhorias propostas pelo sistema entram em branch/PR; nunca são aplicadas automaticamente em produção.

## Documentos essenciais
- `docs/ARCHITECTURE.md`
- `docs/MEMORY_DESIGN.md`
- `docs/SECURITY.md`
- `docs/EVALUATION.md`
- `docs/OPERATING_MODEL.md`
- `docs/ROADMAP.md`
- `docs/INTERVIEW_PORTFOLIO.md`
- `docs/adr/0001-initial-architecture.md`


## Fase 1 — LLM Gateway

**Status:** implementado e validado com Mock, Gemini, Groq e OpenRouter.

- Seleção de modelos por alias e configuração YAML.
- Retry para falhas transitórias.
- Fallback encadeado entre provedores.
- Modo Mock para desenvolvimento offline.
- Testes automatizados e smoke tests reais.

Consulte `docs/LLM_GATEWAY.md`. Instale com `pip install -e ".[dev,gateway]"`; use `LLM_MODEL_ALIAS=default` para o mock offline.

Instalação:

```bash
pip install -e ".[dev,gateway]"
```

Para execução offline, utilize LLM_MODEL_ALIAS=default. Para utilizar provedores hospedados, configure o alias e as credenciais correspondentes no .env.