"""Adaptador de provedor real: API compativel com OpenAI (chat completions).

Um unico adaptador para o formato que varios provedores falam, com
base_url/chave/modelo por variavel de ambiente. Padrao pensado para a
Groq gratuita (openai/gpt-oss-20b); OpenAI ou xAI (Grok) entram trocando
tres variaveis, sem tocar em codigo. A chave fica so no .env local,
nunca versionada. O mock continua sendo o padrao (CI/evals sem custo).

As travas de citacao/recusa continuam fora daqui, no laco (app/agente.py):
este adaptador so traduz o protocolo e extrai as citacoes [chunk_id] do
texto final para o laco validar.
"""
import json
import os
import time

import httpx

from app.agente import ErroProvedor
from app.citacoes import extrair_citacoes

PROMPT_SISTEMA = (
    "Voce responde perguntas sobre documentos usando as ferramentas. "
    "Responda somente a partir dos trechos devolvidos pelas ferramentas, "
    "citando cada trecho usado com o chunk_id entre delimitadores, como "
    "[chunk_id] ou 【chunk_id】. Se as ferramentas "
    "nao trouxerem base suficiente, diga que nao sabe. Nunca invente "
    "citacoes nem informacao fora dos trechos."
)

class ProvedorCompativelOpenAI:
    def __init__(
        self,
        base_url: str | None = None,
        chave: str | None = None,
        modelo: str | None = None,
        cliente: httpx.Client | None = None,
    ):
        self.base_url = (base_url or os.getenv(
            "LLM_BASE_URL", "https://api.groq.com/openai/v1")).rstrip("/")
        self.chave = chave if chave is not None else os.getenv("LLM_API_KEY", "")
        self.modelo = modelo or os.getenv("LLM_MODELO", "openai/gpt-oss-20b")
        self.timeout = float(os.getenv("LLM_TIMEOUT_SEGUNDOS", "30"))
        self.max_tokens = int(os.getenv("LLM_MAX_TOKENS", "600"))
        self.max_tentativas_429 = int(os.getenv("LLM_MAX_TENTATIVAS_429", "3"))
        self._cliente = cliente or httpx.Client(timeout=self.timeout, trust_env=False)

    def _traduzir_mensagens(self, mensagens: list[dict]) -> list[dict]:
        traduzidas = [{"role": "system", "content": PROMPT_SISTEMA}]
        for m in mensagens:
            if m["papel"] == "usuario":
                traduzidas.append({"role": "user", "content": m["conteudo"]})
            elif m["papel"] == "assistente_chamada":
                traduzidas.append({
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [{
                        "id": m["id"],
                        "type": "function",
                        "function": {"name": m["nome"],
                                     "arguments": json.dumps(m["argumentos"])},
                    }],
                })
            elif m["papel"] == "ferramenta":
                conteudo = m.get("erro") or json.dumps(m["resultado"], ensure_ascii=False)
                traduzidas.append({
                    "role": "tool",
                    "tool_call_id": m.get("id", "chamada-0"),
                    "content": conteudo,
                })
        return traduzidas

    @staticmethod
    def _traduzir_ferramentas(ferramentas: list[dict]) -> list[dict]:
        return [{
            "type": "function",
            "function": {
                "name": f["nome"],
                "description": f["descricao"],
                "parameters": f["parametros"],
            },
        } for f in ferramentas]

    def decidir(self, mensagens: list[dict], ferramentas: list[dict]) -> dict:
        if not self.chave or self.chave == "COLE_A_CHAVE_AQUI":
            raise ErroProvedor("LLM_API_KEY nao configurada")
        # 429 (cota do plano gratuito, ex.: 10 req/min na Groq): espera o
        # retry-after do provedor e tenta de novo, com teto de tentativas.
        # Sem isso, uma suite de evals estoura o limite no meio e os casos
        # restantes viram recusa por erro, nao comportamento do modelo.
        for tentativa in range(self.max_tentativas_429 + 1):
            try:
                resposta = self._cliente.post(
                    f"{self.base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {self.chave}"},
                    json={
                        "model": self.modelo,
                        "temperature": 0,
                        "max_tokens": self.max_tokens,
                        "messages": self._traduzir_mensagens(mensagens),
                        "tools": self._traduzir_ferramentas(ferramentas),
                    },
                )
                if resposta.status_code == 429 and tentativa < self.max_tentativas_429:
                    espera = float(resposta.headers.get("retry-after") or 2 ** tentativa * 5)
                    time.sleep(min(espera, 65))
                    continue
                resposta.raise_for_status()
                dados = resposta.json()
                break
            except httpx.HTTPStatusError as erro:
                # Inclui a mensagem do provedor (sem a chave): um HTTP 400
                # sem o corpo e indepuravel no relatorio de evals.
                detalhe = ""
                try:
                    corpo = erro.response.json()
                    detalhe = str(
                        corpo.get("error", {}).get("message")
                        or corpo.get("message") or ""
                    )[:300]
                except Exception:
                    detalhe = erro.response.text[:300]
                raise ErroProvedor(
                    f"provedor respondeu HTTP {erro.response.status_code}"
                    + (f": {detalhe}" if detalhe else "")
                ) from erro
            except httpx.HTTPError as erro:
                raise ErroProvedor(
                    f"falha de rede/timeout com o provedor: {erro}"
                ) from erro

        mensagem = dados["choices"][0]["message"]
        chamadas = mensagem.get("tool_calls") or []
        if chamadas:
            chamada = chamadas[0]
            try:
                argumentos = json.loads(chamada["function"].get("arguments") or "{}")
            except json.JSONDecodeError:
                argumentos = {}
            return {
                "tipo": "chamada_ferramenta",
                "id": chamada.get("id", "chamada-0"),
                "nome": chamada["function"]["name"],
                "argumentos": argumentos,
            }
        texto = mensagem.get("content") or ""
        return {"tipo": "resposta", "texto": texto,
                "citacoes": extrair_citacoes(texto)}
