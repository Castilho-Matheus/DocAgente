# DocAgente

Agente que responde perguntas sobre uma base pequena de documentos
usando ferramentas de busca, com citação do trecho usado — e que diz
"não sei" quando os documentos não trazem a resposta, em vez de inventar.

**Demo pública:** https://docagente.onrender.com — página de chat na
raiz, `/health`, `/documentos`, `/docs` e `POST /perguntas`. Roda em
modo mock (extrativo, sem LLM) no plano gratuito do Render: dorme após
~15 min sem tráfego e a primeira requisição pode levar ~1 min para
acordar. O provedor real foi validado localmente e não fica exposto
publicamente para não consumir a cota gratuita.

## Como funciona

Uma pergunta entra pela API (ou pela página de chat), o laço do agente
decide qual ferramenta chamar, busca nos documentos e só responde se
houver trecho que sustente a resposta, citando o `chunk_id` dele. As
travas de citação e recusa ficam no laço, fora do provedor: mesmo que
um modelo tente citar um trecho que não veio da busca, a resposta é
barrada. Cada resposta devolve também o rastro em
`ferramentas_chamadas`, mostrando o que foi chamado e com quais
argumentos.

Exemplo: "qual o horário de atendimento da secretaria?" → o agente
chama `buscar_documentos`, encontra o trecho no comunicado fictício e
responde citando `[comunicado-secretaria.md#0]`. "Quem ganhou o
campeonato de futebol?" → sem base nos documentos, a resposta é
"não sei".

## As partes do projeto

- **`app/main.py`** — API FastAPI. Expõe `/health` (status e modo),
  `/documentos` (lista a base), `POST /perguntas` (resposta, fontes e
  rastro das ferramentas) e a página de chat na raiz. Carrega o `.env`
  local automaticamente, sem sobrescrever variáveis do ambiente.
- **`app/pagina.py`** — página de chat servida pela própria API:
  histórico da conversa, fontes citadas e aviso do modo em uso. É a
  interface da demo pública.
- **`app/agente.py`** — o laço do agente e o registro de ferramentas
  com schemas JSON. Decide as chamadas (teto de 4 passos), aplica as
  travas de citação/recusa e transforma erro do provedor em recusa
  limpa com o erro registrado no rastro.
- **`app/tools.py`** — as três ferramentas que o agente pode chamar:
  `buscar_documentos` (busca por trecho, ignorando acentos),
  `ler_trecho` (lê um chunk pelo ID) e `listar_documentos`.
- **`app/ingestao.py`** — leitura de `.md`, `.txt` e `.pdf` e
  chunking (800 caracteres, 120 de overlap) com metadados de posição,
  para a citação ser verificável no texto original; em PDF, o chunk
  guarda também a página.
- **`app/citacoes.py`** — extração das citações `[chunk_id]` do texto
  final, aceitando variantes de delimitadores que modelos reais usam
  (ex.: `【chunk_id】`), para a trava validar o que foi citado.
- **`app/provedor_llm.py`** — adaptador de provedor real no formato
  OpenAI chat completions, configurável por variável de ambiente
  (base_url, chave, modelo). Padrão pensado para a Groq gratuita
  (`openai/gpt-oss-20b`); OpenAI ou xAI entram trocando três
  variáveis. Em HTTP 429, espera o `retry-after` e tenta de novo;
  a mensagem de erro do provedor vai para o rastro.
- **Provedor mock** (padrão) — simula o protocolo de tool calling de
  forma determinística e extrativa: a resposta é montada do trecho
  encontrado, sem geração de linguagem. Serve para testes, evals e
  demo rodarem sem chave nem custo — e é rotulado como mock em todo
  lugar, sem fingir ser um LLM.
- **`mcp_server/`** — servidor MCP (SDK oficial Python, transporte
  stdio) que expõe as mesmas três ferramentas para clientes MCP,
  reaproveitando o registro de `app/agente.py` sem duplicar lógica.
- **`evals/`** — suíte de avaliação: 9 casos em `perguntas.jsonl`
  (6 responder com citação + 3 recusar sem base) e o runner
  `rodar_evals.py`, que mede acerto, citação correta, recusa correta
  e latência, gerando relatório `.md`/`.json`. Erro do provedor
  (ex.: cota esgotada) nunca conta como acerto.
- **`data/exemplos/`** — base de demonstração com documentos
  fictícios (comunicado de secretaria, regras de biblioteca e um
  edital em PDF gerado por `scripts/gerar_exemplo_pdf.py`, não
  versionado). Nenhum documento real entra no repositório.
- **`tests/`** — 40 testes pytest: ingestão, ferramentas, laço e
  travas (inclusive com provedor malcomportado tentando citar trecho
  inventado), API, MCP, provedor real com transporte falso e a suíte
  de evals em mock, que roda também no CI.
- **`Dockerfile` / `docker-compose.yml` / `render.yaml`** — imagem
  Docker da API (porta via `PORT`, PDF de exemplo gerado no build),
  compose para rodar local e declaração do serviço gratuito no
  Render com health check em `/health`.

## Como rodar

Com Docker:

```bash
cp .env.example .env
docker compose up --build
curl http://localhost:8000/health
```

Sem Docker:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python scripts/gerar_exemplo_pdf.py  # gera o PDF fictício de exemplo
uvicorn app.main:app --reload
pytest
```

Para usar um provedor real em vez do mock, preencha no `.env` local
(nunca versionado):

```bash
DOCAGENTE_PROVEDOR=llm
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_API_KEY=sua-chave
LLM_MODELO=openai/gpt-oss-20b
```

## Evals e comparação de modelos

`python -m evals.rodar_evals` roda os 9 casos em mock, sem chave nem
custo: 100% de acerto, citação e recusa — o mock é extrativo, então
isso mede o laço e as travas, não qualidade de LLM. Com `--llm
--modelo <modelo>`, roda no provedor real e gera um relatório por
modelo.

Comparação na Groq gratuita (24/12/2026, relatórios em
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

## Regras do projeto

- Nenhuma chave de API no repositório; a chave vive só no `.env` local.
- Mock é o padrão: testes, evals e demo rodam sem custo nem chave.
- Sem base nos documentos, o agente responde que não sabe — sem inventar.
- Documentos de exemplo são fictícios.
