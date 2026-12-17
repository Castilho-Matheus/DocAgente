"""Ferramentas do agente: funcoes puras e testaveis.

Semana 1: busca textual simples sobre os documentos de exemplo.
Depois: chunking + indice (BM25 ou embeddings locais), documentando a escolha.
"""
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "exemplos"


def listar_documentos(data_dir: Path = DATA_DIR) -> list[str]:
    if not data_dir.exists():
        return []
    return sorted(p.name for p in data_dir.glob("*.md"))


def ler_trecho(documento: str, data_dir: Path = DATA_DIR) -> str | None:
    caminho = (data_dir / documento).resolve()
    if data_dir.resolve() not in caminho.parents or not caminho.is_file():
        return None
    return caminho.read_text(encoding="utf-8")


def buscar_documentos(consulta: str, data_dir: Path = DATA_DIR) -> list[dict]:
    """Busca simples por termos; retorna documento, trecho e pontuacao."""
    termos = [t.lower() for t in consulta.split() if len(t) > 2]
    resultados = []
    for nome in listar_documentos(data_dir):
        texto = ler_trecho(nome, data_dir) or ""
        pontos = sum(texto.lower().count(t) for t in termos)
        if pontos:
            resultados.append({"documento": nome, "trecho": texto[:400], "pontos": pontos})
    return sorted(resultados, key=lambda r: r["pontos"], reverse=True)
