"""API FastAPI do DocAgente: perguntas passam pelo laco do agente."""
import os
from pathlib import Path


def _carregar_env() -> None:
    """Carrega o .env local (se existir) sem sobrescrever o ambiente."""
    arquivo = Path(__file__).resolve().parent.parent / ".env"
    if not arquivo.is_file():
        return
    for linha in arquivo.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if linha and not linha.startswith("#") and "=" in linha:
            chave, valor = linha.split("=", 1)
            os.environ.setdefault(chave.strip(), valor.strip())


_carregar_env()

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from app.agente import executar_agente
from app.pagina import PAGINA_CHAT
from app.tools import listar_documentos

app = FastAPI(title="DocAgente", version="0.2.0")


def modo() -> str:
    return os.getenv("DOCAGENTE_PROVEDOR", os.getenv("LLM_PROVIDER", "mock"))


def _provedor():
    if modo() == "llm":
        from app.provedor_llm import ProvedorCompativelOpenAI

        return ProvedorCompativelOpenAI()
    return None  # mock deterministico, padrao sem custo


class Pergunta(BaseModel):
    texto: str


@app.get("/", response_class=HTMLResponse)
def pagina_chat() -> str:
    return PAGINA_CHAT


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "modo": modo()}


@app.get("/documentos")
def documentos() -> dict:
    return {"documentos": listar_documentos()}


@app.post("/perguntas")
def perguntas(pergunta: Pergunta) -> dict:
    resultado = executar_agente(pergunta.texto, provedor=_provedor())
    return {**resultado, "modo": modo()}
