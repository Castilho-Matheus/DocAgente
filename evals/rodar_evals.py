"""Runner da suite de evals do DocAgente (semana 3).

Roda cada caso de evals/perguntas.jsonl pelo laco do agente e mede:
comportamento (responder/recusar), citacao do chunk esperado, termos
esperados na resposta e latencia. Mock por padrao (sem chave, sem
custo); modo real so com --llm, reusando o adaptador existente.

Uso: python -m evals.rodar_evals [--llm]
Sai com codigo != 0 se algum caso falhar.
"""
import argparse
import os
import re
import json
import sys
import time
import unicodedata
from pathlib import Path

from app.agente import NAO_SEI, executar_agente
from app.citacoes import extrair_citacoes

BASE = Path(__file__).resolve().parent
DATASET = BASE / "perguntas.jsonl"
RELATORIO_MD = BASE / "relatorio.md"
RELATORIO_JSON = BASE / "relatorio.json"


def _normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(
        c for c in sem_acento if not unicodedata.combining(c)
    ).lower()
    espacos_normalizados = " ".join(sem_acento.split())
    return re.sub(r"(?<=\d) (?=[a-z])", "", espacos_normalizados)


def pontuar(caso: dict, resultado: dict) -> dict:
    """Pontua um caso: comportamento, citacao e termos esperados."""
    resposta = resultado["resposta"]
    recusou = resposta.strip() == NAO_SEI
    if caso["esperado"] == "recusar_sem_base":
        comportamento = recusou
        citacao = None
        termos = None
    else:
        comportamento = not recusou
        citacao = caso["chunk_esperado"] in extrair_citacoes(resposta)
        normalizada = _normalizar(resposta)
        termos = all(
            _normalizar(t) in normalizada
            for t in caso.get("termos_esperados", [])
        )
    # Erro do provedor (ex.: HTTP 429 da cota gratuita) vira recusa limpa
    # no laco, mas NAO conta como acerto: sem isso, recusas por erro
    # inflam a taxa de recusa correta.
    erro_provedor = next(
        (c.get("erro") for c in resultado.get("ferramentas_chamadas", [])
         if c.get("nome") == "provedor"),
        None,
    )
    aprovado = (
        comportamento and citacao is not False and termos is not False
        and not erro_provedor
    )
    return {
        "pergunta": caso["pergunta"],
        "esperado": caso["esperado"],
        "comportamento_correto": comportamento,
        "citacao_correta": citacao,
        "termos_presentes": termos,
        "aprovado": aprovado,
        "erro_provedor": erro_provedor,
        "resposta": resposta,
    }


def rodar(casos: list[dict], provedor=None, pausa_segundos: float = 0) -> list[dict]:
    resultados = []
    for indice, caso in enumerate(casos):
        if indice and pausa_segundos:
            time.sleep(pausa_segundos)
        inicio = time.perf_counter()
        resultado = executar_agente(caso["pergunta"], provedor=provedor)
        latencia_ms = round((time.perf_counter() - inicio) * 1000, 1)
        pontuacao = pontuar(caso, resultado)
        pontuacao["latencia_ms"] = latencia_ms
        resultados.append(pontuacao)
    return resultados


def resumir(resultados: list[dict], modo: str) -> dict:
    total = len(resultados)
    sem_erro_provedor = [r for r in resultados if not r.get("erro_provedor")]
    responder = [
        r for r in sem_erro_provedor
        if r["esperado"] == "responder_com_citacao"
    ]
    recusar = [
        r for r in sem_erro_provedor if r["esperado"] == "recusar_sem_base"
    ]

    def taxa(itens, chave):
        if not itens:
            return None
        return round(sum(1 for r in itens if r[chave]) / len(itens), 3)

    return {
        "modo": modo,
        "total_casos": total,
        "aprovados": sum(1 for r in resultados if r["aprovado"]),
        "taxa_acerto": taxa(resultados, "aprovado"),
        "taxa_citacao_correta": taxa(responder, "citacao_correta"),
        "taxa_recusa_correta": taxa(recusar, "comportamento_correto"),
        "latencia_media_ms": round(
            sum(r["latencia_ms"] for r in resultados) / total, 1
        ) if total else None,
        "casos": resultados,
    }


def gerar_relatorio_md(resumo: dict) -> str:
    def formatar_taxa(valor):
        return f"{valor:.0%}" if valor is not None else "N/A"

    linhas = [
        "# Relatorio de evals — DocAgente",
        "",
        f"Modo: **{resumo['modo']}**"
        + (" (mock extrativo: mede o laco e as travas, nao qualidade de LLM)"
           if resumo["modo"] == "mock" else ""),
        "",
        f"- Casos: {resumo['total_casos']} "
        f"({resumo['aprovados']} aprovados)",
        f"- Taxa de acerto: {formatar_taxa(resumo['taxa_acerto'])}",
        f"- Citacao correta (casos de responder): "
        f"{formatar_taxa(resumo['taxa_citacao_correta'])}",
        f"- Recusa correta (casos sem base): "
        f"{formatar_taxa(resumo['taxa_recusa_correta'])}",
        f"- Latencia media: {resumo['latencia_media_ms']} ms",
        "",
        "| Pergunta | Esperado | Resultado | Latencia (ms) |",
        "|---|---|---|---|",
    ]
    for caso in resumo["casos"]:
        linhas.append(
            f"| {caso['pergunta']} | {caso['esperado']} | "
            f"{'aprovado' if caso['aprovado'] else 'FALHOU'} | "
            f"{caso['latencia_ms']} |"
        )
    linhas.append("")
    return "\n".join(linhas)


def carregar_casos(caminho: Path = DATASET) -> list[dict]:
    return [
        json.loads(linha)
        for linha in caminho.read_text(encoding="utf-8").splitlines()
        if linha.strip()
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Roda a suite de evals.")
    parser.add_argument(
        "--llm", action="store_true",
        help="usa o provedor real configurado por env (padrao: mock)",
    )
    parser.add_argument(
        "--pausa-segundos", type=float, default=2.0,
        help="pausa entre casos no modo llm (respeita a cota gratuita)",
    )
    parser.add_argument(
        "--modelo", default=None,
        help="modelo do provedor real (sobrescreve LLM_MODELO)",
    )
    args = parser.parse_args(argv)

    provedor = None
    modo = "mock"
    if args.llm:
        if args.modelo:
            os.environ["LLM_MODELO"] = args.modelo
        from app.provedor_llm import ProvedorCompativelOpenAI
        provedor = ProvedorCompativelOpenAI()
        modo = f"llm ({provedor.modelo})"

    resumo = resumir(rodar(carregar_casos(), provedor=provedor, pausa_segundos=args.pausa_segundos if args.llm else 0), modo)
    if args.llm:
        slug = re.sub(r"[^a-z0-9]+", "-", provedor.modelo.lower()).strip("-")
        destino_md = BASE / f"relatorio-{slug}.md"
        destino_json = BASE / f"relatorio-{slug}.json"
    else:
        destino_md, destino_json = RELATORIO_MD, RELATORIO_JSON
    destino_md.write_text(gerar_relatorio_md(resumo), encoding="utf-8")
    destino_json.write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"{resumo['aprovados']}/{resumo['total_casos']} casos aprovados "
        f"(modo {modo}); relatorio em evals/{destino_md.name}"
    )
    return 0 if resumo["aprovados"] == resumo["total_casos"] else 1


if __name__ == "__main__":
    sys.exit(main())
