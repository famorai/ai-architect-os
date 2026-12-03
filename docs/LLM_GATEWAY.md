# Fase 1 — LLM Gateway

## 1. Objetivo

Implementar uma camada independente de provedor de LLM, centralizando seleção de modelos, configuração, chamadas, tratamento de erros, retry e fallback.

O Gateway é a infraestrutura compartilhada que será utilizada pelos agentes do AI Architect OS.

## 2. Implementado

- Registro de modelos e aliases via YAML.
- Expansão de variáveis de ambiente para modelos e credenciais.
- Contratos de requisição e resposta independentes de provedor.
- Adaptador Mock para desenvolvimento e testes offline.
- Adaptador LiteLLM para provedores hospedados.
- Retry limitado para falhas transitórias.
- Fallback encadeado configurável por perfil.
- Fallback global opcional, com precedência na primeira transição.
- Proteção contra ciclos na cadeia de fallback.
- Limite configurável de saltos de fallback, padrão de oito.
- Normalização de erros de provedores.
- Registro de latência, tokens e custo quando informado pelo provedor.
- Identificação do provedor efetivamente utilizado na resposta.
- Logs operacionais sem registrar o conteúdo dos prompts.

## 3. Arquitetura de provedores

Configuração atual em `config/models.yaml`:

| Alias | Provedor | Função |
|---|---|---|
| default | Mock | Desenvolvimento offline |
| gemini_general | Gemini | Provedor principal |
| groq_fast | Groq | Primeiro fallback |
| openrouter_free | OpenRouter | Segundo fallback |

Cadeia de execução:

```text
gemini_general
      |
      v
  groq_fast
      |
      v
openrouter_free
```

O perfil `default` permanece disponível para execução offline. Sua utilização depende da configuração de `LLM_MODEL_ALIAS`.

### Precedência de fallback

- O fallback definido no perfil YAML estabelece a cadeia padrão.
- `LLM_FALLBACK_ALIAS`, quando configurado, substitui o destino da primeira transição.
- As transições seguintes seguem os fallbacks declarados no YAML.
- O Gateway evita aliases repetidos e interrompe ciclos.
- O limite padrão de oito saltos impede encadeamentos ilimitados.

## 4. Política de retry e fallback

São consideradas transitórias:

- Rate limit.
- Timeout.
- Indisponibilidade temporária do provedor.

Essas falhas podem acionar novas tentativas e, quando esgotadas, a transição para o próximo provedor.

Não devem acionar fallback:

- Falhas de autenticação.
- Erros de configuração.
- Erros de requisição não transitórios.

O número de tentativas é definido individualmente por perfil em `max_retries`.

### Melhoria planejada: backoff exponencial com jitter

A implementação atual utiliza intervalos curtos entre tentativas. Os testes e chamadas reais demonstraram a necessidade de uma política mais robusta.

Evolução planejada:

- Backoff exponencial.
- Jitter aleatório para distribuir novas tentativas.
- Intervalo máximo configurável.
- Possibilidade de respeitar `Retry-After`, quando fornecido pelo provedor.
- Configuração diferenciada por provedor.
- Testes determinísticos com relógio e aleatoriedade controlados.

Essa melhoria não faz parte da entrega atual.

## 5. Configuração

### Desenvolvimento offline

Instalação:

```bash
pip install -e ".[dev,gateway]"
cp .env.example .env
```

Configuração:

```dotenv
LLM_MODEL_ALIAS=default
LLM_FALLBACK_ALIAS=
```

Execução:

```bash
pytest -q
python scripts/smoke_llm.py
```

### Provedores hospedados

Configuração principal utilizada na validação:

```dotenv
LLM_MODEL_ALIAS=gemini_general
LLM_FALLBACK_ALIAS=

GEMINI_API_KEY=<chave>
GEMINI_MODEL=gemini/gemini-3.5-flash-lite

GROQ_API_KEY=<chave>
GROQ_MODEL=<modelo-configurado>

OPENROUTER_API_KEY=<chave>
OPENROUTER_MODEL=openrouter/openrouter/free
```

Os identificadores de modelos devem ser conferidos nos catálogos dos provedores. Modelos gratuitos podem sofrer alterações de disponibilidade, limites e condições de utilização.

Nunca versione `.env` ou exponha credenciais em logs, commits ou documentação.

## 6. Validação realizada

### Testes automatizados

Resultado da última execução:

```text
14 passed
```

Cobertura implementada para:

- Resposta normal.
- Retry de falhas transitórias.
- Fallback após esgotamento de tentativas.
- Cadeia de fallback com múltiplos provedores.
- Precedência do fallback global.
- Erros de autenticação sem fallback.
- Erros de requisição sem fallback.
- Detecção de ciclos.
- Limite de saltos.
- Limite de saltos igual a zero.
- Normalização de timeout.
- Validação de limite negativo de saltos.

### Qualidade de código

Última validação:

```text
ruff check .
All checks passed!

ruff format --check .
54 files already formatted

pytest -q
14 passed
```

### Smoke tests reais

| Provedor | Resultado | Latência observada |
|---|---|---:|
| Gemini | Sucesso direto, sem fallback | 11,2 s |
| Groq | Sucesso via fallback | 4,8 s |
| OpenRouter | Sucesso direto após retry | 57,8 s |

Os tempos são observações pontuais, não benchmarks ou garantias de desempenho.

O OpenRouter apresentou latência elevada e precisou de uma nova tentativa. Sua integração funcional foi validada, mas seu desempenho ainda precisa ser avaliado antes de ser considerado adequado para missões interativas.

A disponibilidade dos provedores gratuitos não é garantida.

## 7. Limitações conhecidas

Ainda não implementados:

- Backoff exponencial com jitter.
- Streaming de respostas.
- Tool calling.
- Saída estruturada com validação de schema.
- Orçamento persistente por missão.
- Controle de custo acumulado por agente.
- Métricas e tracing distribuído completos.
- Circuit breaker e health check individual dos provedores.
- Endpoint público de geração.

O custo estimado permanece `null` quando o provedor não fornece dados suficientes.

## 8. Segurança e governança

- Credenciais devem permanecer exclusivamente no ambiente local ou em um gerenciador de segredos.
- Prompts não devem ser registrados nos logs operacionais.
- Dados sensíveis não devem ser enviados a provedores gratuitos sem aprovação e análise de segurança.
- Os agentes devem utilizar o Gateway, sem implementar chamadas independentes aos provedores.
- A escolha de modelo e fallback deve respeitar as políticas de missão e autonomia.
- O Gateway não deve ser exposto publicamente sem autenticação, autorização, rate limiting e controles de abuso.

## 9. Critérios de encerramento da Fase 1

- [x] Perfis de provedores configuráveis via YAML.
- [x] Modo Mock offline preservado.
- [x] Integração real com Gemini.
- [x] Integração real com Groq.
- [x] Integração real com OpenRouter.
- [x] Fallback encadeado.
- [x] Tratamento de falhas transitórias e permanentes.
- [x] Testes automatizados.
- [x] Verificação Ruff e formatação.
- [x] Documentação técnica.
- [ ] Backoff exponencial com jitter — melhoria posterior.
- [ ] Avaliação comparativa de latência e custo — evolução posterior.

**Status:** Fase 1 funcionalmente validada, com melhorias operacionais identificadas para evolução posterior.
