"""Ferramentas do agente: funcoes puras e testaveis.

Semana 1: ingestao de .md/.txt/.pdf com chunking (app/ingestao.py) e
busca por termos pontuando por chunk, devolvendo o trecho que casou com
metadados para citacao. Depois: BM25 ou embeddings, quando as evals
mostrarem onde a busca por termos falha.
"""
import unicodedata
from pathlib import Path

from app.ingestao import dividir_em_chunks, extrair_paginas_pdf

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "exemplos"
EXTENSOES = (".md", ".txt", ".pdf")


def _normalizar(texto: str) -> str:
    """Minusculas sem acentos, para 'horario' casar com 'horario' acentuado."""
    sem_acento = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in sem_acento if not unicodedata.combining(c)).lower()


def listar_documentos(data_dir: Path = DATA_DIR) -> list[str]:
    if not data_dir.exists():
        return []
    return sorted(
        p.name for p in data_dir.iterdir() if p.suffix.lower() in EXTENSOES
    )


def _caminho_seguro(documento: str, data_dir: Path) -> Path | None:
    caminho = (data_dir / documento).resolve()
    if data_dir.resolve() not in caminho.parents or not caminho.is_file():
        return None
    return caminho


def ler_trecho(documento: str, data_dir: Path = DATA_DIR) -> str | None:
    """Texto completo do documento; em PDF, paginas unidas por linha em branco."""
    caminho = _caminho_seguro(documento, data_dir)
    if caminho is None:
        return None
    if caminho.suffix.lower() == ".pdf":
        return "\n\n".join(extrair_paginas_pdf(caminho))
    return caminho.read_text(encoding="utf-8")


def _chunks_do_documento(nome: str, data_dir: Path) -> list[dict]:
    """Chunks do documento; em PDF, chunking por pagina com metadado `pagina`."""
    caminho = _caminho_seguro(nome, data_dir)
    if caminho is None:
        return []
    if caminho.suffix.lower() == ".pdf":
        chunks = []
        for numero, texto_pagina in enumerate(extrair_paginas_pdf(caminho), start=1):
            for chunk in dividir_em_chunks(texto_pagina, documento=nome):
                chunk = {**chunk, "pagina": numero,
                         "id": f"{nome}#p{numero}-{chunk['indice']}"}
                chunks.append(chunk)
        return chunks
    texto = caminho.read_text(encoding="utf-8")
    return [{**c, "pagina": None} for c in dividir_em_chunks(texto, documento=nome)]


def buscar_documentos(consulta: str, data_dir: Path = DATA_DIR) -> list[dict]:
    """Busca por termos sobre chunks; retorna o trecho que casou, com citacao."""
    termos = [_normalizar(t) for t in consulta.split() if len(t) > 2]
    resultados = []
    for nome in listar_documentos(data_dir):
        for chunk in _chunks_do_documento(nome, data_dir):
            alvo = _normalizar(chunk["texto"])
            pontos = sum(alvo.count(t) for t in termos)
            if pontos:
                resultados.append(
                    {
                        "documento": nome,
                        "chunk_id": chunk["id"],
                        "indice": chunk["indice"],
                        "inicio": chunk["inicio"],
                        "pagina": chunk["pagina"],
                        "trecho": chunk["texto"],
                        "pontos": pontos,
                    }
                )
    return sorted(resultados, key=lambda r: r["pontos"], reverse=True)
