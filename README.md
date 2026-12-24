# DocAgente

Protótipo público de agente que lê documentos de uma base pequena e responde perguntas com citações, usando ferramentas de busca em vez de responder de memória.

> Status: semana 3 concluída (servidor MCP, evals e deploy público); semana 4 bônus em andamento (página de chat) — semana 2 concluída — laço de agente com registro de ferramentas e provedor mock extrativo como padrão (simula o protocolo de tool calling, mas a resposta é montada do trecho encontrado, sem geração de linguagem) e provedor real opcional via API compatível com OpenAI, **testado com a Groq gratuita** (`openai/gpt-oss-20b`) em 21/12/2026: pergunta respondível citou o trecho correto, pergunta sem base recusou sem inventar e a listagem de documentos passou pela ferramenta; a chave fica só no `.env` local. Ainda não é um sistema em produção.

## Objetivo
Fechar, com prova pública, os gaps de Python/FastAPI, agentes com tool calling, MCP, evals, pytest, Docker e deploy — mirando vagas iniciais de IA/automação.

## Arquitetura planejada
- `app/` — API FastAPI (`/health`, `/documentos`, `/perguntas`)
- `app/agente.py` — laço do agente, registro de ferramentas com schemas e travas de citação/recusa fora do provedor
- `app/provedor_llm.py` — adaptador de provedor real (formato OpenAI), configurável por env; `DOCAGENTE_PROVEDOR=mock|llm`
- `app/tools.py` — ferramentas testáveis: `buscar_documentos`, `ler_trecho`, `listar_documentos`
- `app/ingestao.py` — chunking puro (800 caracteres, 120 de overlap) com metadados de posição para citação verificável
- `mcp_server/` — servidor MCP expondo as mesmas ferramentas (semana 3)
- `evals/` — perguntas com respostas esperadas: acerto, citação correta e recusa sem base
- `data/exemplos/` — apenas documentos fictícios/públicos de exemplo
- `tests/` — pytest das ferramentas, travas e API

## Como rodar (planejado)
```bash
cp .env.example .env
docker compose up --build
curl http://localhost:8000/health
```

Sem Docker:
```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python scripts/gerar_exemplo_pdf.py  # gera o PDF fictício de exemplo (não versionado)
uvicorn app.main:app --reload
pytest
```

## Regras do projeto
- Nenhuma chave de API no repositório; use `.env` (ignorado pelo git).
- Modo mock para testes/evals rodarem sem custo nem chave.
- Se a busca não encontrar base, o agente responde que não sabe — sem inventar.
- Documentos de exemplo são fictícios.

## Cronograma
1. Ingestão + chunking + busca, ferramentas testáveis, API mínima, pytest.
2. Tool calling + modo mock, citações, trava de "não sei", logs, Docker.
3. Servidor MCP, evals com relatório, CI, deploy público.
4. (Bônus) Página simples de chat e comparação de modelos/prompts.

## Exemplo (modo mock)

Pergunta: "qual o horário de atendimento da secretaria?" → o agente chama
`buscar_documentos`, responde de forma extrativa citando o documento e
devolve o rastro em `ferramentas_chamadas`. Sem base nos documentos, a
resposta é "não sei" — trava determinística, fora do provedor.

## Evals

`python -m evals.rodar_evals` roda 9 casos (6 responder com citação +
3 recusar sem base) em modo mock, sem chave nem custo, e gera
`evals/relatorio.md`. Resultado atual em mock: 100% de acerto, citação
e recusa — o mock é extrativo, então isso mede o laço e as travas, não
qualidade de LLM. Com `--llm`, roda no provedor real configurado.

Comparação de modelos (Groq gratuita, 24/12/2026, relatórios em
`evals/relatorio-openai-gpt-oss-*.md`):

| Modelo | Acerto | Citação correta | Recusa correta | Latência média |
|---|---|---|---|---|
| `openai/gpt-oss-20b` | 9/9 (100%) | 100% | 100% | 6,3 s |
| `openai/gpt-oss-120b` | 8/9 (89%) | 100% | 100% | 27,9 s |

Notas honestas: a latência inclui esperas de retry — o plano gratuito
limita 10 requisições/minuto e 100/dia, e cada pergunta faz 2 chamadas
ao LLM. O único caso reprovado do 120b foi o último, por HTTP 429 com
a cota diária esgotada (100/100), não por resposta incorreta; erro do
provedor nunca conta como acerto nos relatórios. A latência do 120b
inclui as esperas de retry contra essa cota diária esgotada.

## Demo pública

https://docagente.onrender.com — `/health`, `/documentos`, `/docs` e
`POST /perguntas`. Roda em **modo mock** (extrativo, sem LLM) no plano
gratuito do Render: dorme após ~15 min sem tráfego e a primeira
requisição pode levar ~1 min para acordar. O provedor real (Groq) foi
validado localmente; não fica exposto publicamente para não consumir a
cota gratuita.
