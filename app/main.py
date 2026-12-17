"""API FastAPI minima do DocAgente (esqueleto da semana 1)."""
from fastapi import FastAPI
from pydantic import BaseModel

from app.tools import buscar_documentos, listar_documentos

app = FastAPI(title="DocAgente", version="0.1.0")


class Pergunta(BaseModel):
    texto: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "modo": "mock"}


@app.get("/documentos")
def documentos() -> dict:
    return {"documentos": listar_documentos()}


@app.post("/perguntas")
def perguntas(pergunta: Pergunta) -> dict:
    fontes = buscar_documentos(pergunta.texto)
    if not fontes:
        # Trava deterministica: sem base, nao inventa.
        return {"resposta": "Nao sei: nao encontrei base nos documentos.", "fontes": []}
    return {
        "resposta": "Resposta em modo mock a partir das fontes encontradas.",
        "fontes": fontes,
    }
