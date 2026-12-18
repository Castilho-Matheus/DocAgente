"""API FastAPI do DocAgente: perguntas passam pelo laco do agente."""
import os

from fastapi import FastAPI
from pydantic import BaseModel

from app.agente import executar_agente
from app.tools import listar_documentos

app = FastAPI(title="DocAgente", version="0.2.0")


def modo() -> str:
    # Provedor real entra atras da mesma interface; hoje so o mock existe.
    return os.getenv("LLM_PROVIDER", "mock")


class Pergunta(BaseModel):
    texto: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "modo": modo()}


@app.get("/documentos")
def documentos() -> dict:
    return {"documentos": listar_documentos()}


@app.post("/perguntas")
def perguntas(pergunta: Pergunta) -> dict:
    resultado = executar_agente(pergunta.texto)
    return {**resultado, "modo": modo()}
