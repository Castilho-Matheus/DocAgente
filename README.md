# DocAgente

Protótipo público de agente que lê documentos de uma base pequena e responde perguntas com citações, usando ferramentas de busca em vez de responder de memória.

> Status: semana 1 em andamento — ingestão de .md/.txt/.pdf com chunking e busca por chunk com citação de trecho (e página, em PDF). Ainda não é um sistema em produção.

## Objetivo
Fechar, com prova pública, os gaps de Python/FastAPI, agentes com tool calling, MCP, evals, pytest, Docker e deploy — mirando vagas iniciais de IA/automação.

## Arquitetura planejada
- `app/` — API FastAPI (`/health`, `/documentos`, `/perguntas`)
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
