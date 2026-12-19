"""Laco do agente: registro de ferramentas, provedor e travas.

Semana 2 (parte 1): o provedor e um mock deterministico que simula o
protocolo de tool calling (pede a ferramenta, recebe o resultado, responde
a partir dele), mas a resposta e EXTRATIVA - montada do trecho encontrado,
sem geracao de linguagem. O provedor real de LLM entra depois como
adaptador atras da mesma interface; "agente com LLM" so vira verdade
quando ele estiver no ar e avaliado.

As travas ficam FORA do provedor, no laco:
- sem fontes na busca, a resposta e "nao sei", mesmo que o provedor tente
  responder;
- citacao so vale se o chunk_id estiver entre os resultados que as
  ferramentas realmente devolveram naquela execucao.
"""
from dataclasses import dataclass
from typing import Callable, Protocol

from app import tools

NAO_SEI = "Nao sei: nao encontrei base nos documentos."


class ErroProvedor(Exception):
    """Falha do provedor (rede, HTTP, chave ausente): vira recusa limpa."""


@dataclass
class Ferramenta:
    nome: str
    descricao: str
    parametros: dict  # JSON Schema dos parametros (reaproveitado no MCP)
    funcao: Callable


def _buscar(consulta: str) -> list[dict]:
    return tools.buscar_documentos(consulta)


def _listar() -> list[str]:
    return tools.listar_documentos()


def _ler(documento: str) -> dict:
    return {"documento": documento, "texto": tools.ler_trecho(documento)}


FERRAMENTAS: dict[str, Ferramenta] = {
    f.nome: f
    for f in [
        Ferramenta(
            nome="buscar_documentos",
            descricao="Busca trechos relevantes nos documentos para uma consulta.",
            parametros={
                "type": "object",
                "properties": {"consulta": {"type": "string"}},
                "required": ["consulta"],
            },
            funcao=_buscar,
        ),
        Ferramenta(
            nome="listar_documentos",
            descricao="Lista os documentos disponiveis na base.",
            parametros={"type": "object", "properties": {}},
            funcao=_listar,
        ),
        Ferramenta(
            nome="ler_trecho",
            descricao="Le o texto completo de um documento da base.",
            parametros={
                "type": "object",
                "properties": {"documento": {"type": "string"}},
                "required": ["documento"],
            },
            funcao=_ler,
        ),
    ]
}


def schemas_das_ferramentas() -> list[dict]:
    return [
        {"nome": f.nome, "descricao": f.descricao, "parametros": f.parametros}
        for f in FERRAMENTAS.values()
    ]


class Provedor(Protocol):
    """Interface do provedor: mensagens + schemas -> chamada ou resposta."""

    def decidir(self, mensagens: list[dict], ferramentas: list[dict]) -> dict:
        ...


class ProvedorMock:
    """Mock deterministico e extrativo: busca primeiro, cita o melhor trecho."""

    def decidir(self, mensagens: list[dict], ferramentas: list[dict]) -> dict:
        resultados = [m for m in mensagens if m["papel"] == "ferramenta"]
        if not resultados:
            pergunta = mensagens[-1]["conteudo"]
            return {
                "tipo": "chamada_ferramenta",
                "id": "chamada-0",
                "nome": "buscar_documentos",
                "argumentos": {"consulta": pergunta},
            }
        fontes = resultados[-1].get("resultado") or []
        if not fontes:
            return {"tipo": "resposta", "texto": NAO_SEI, "citacoes": []}
        melhor = fontes[0]
        trecho = " ".join(melhor["trecho"].split())
        return {
            "tipo": "resposta",
            "texto": f"Segundo {melhor['documento']} [{melhor['chunk_id']}]: {trecho}",
            "citacoes": [melhor["chunk_id"]],
        }


def _validar_argumentos(ferramenta: Ferramenta, argumentos: dict) -> str | None:
    for campo in ferramenta.parametros.get("required", []):
        if not isinstance(argumentos.get(campo), str) or not argumentos[campo]:
            return f"argumento obrigatorio ausente ou invalido: {campo}"
    return None


def executar_agente(
    pergunta: str, provedor: Provedor | None = None, max_passos: int = 4
) -> dict:
    """Roda o laco do agente e devolve resposta, fontes e rastro."""
    provedor = provedor or ProvedorMock()
    mensagens = [{"papel": "usuario", "conteudo": pergunta}]
    rastro: list[dict] = []
    fontes: list[dict] = []

    for _ in range(max_passos):
        try:
            decisao = provedor.decidir(mensagens, schemas_das_ferramentas())
        except ErroProvedor as erro:
            rastro.append({"nome": "provedor", "erro": str(erro)})
            return {"resposta": NAO_SEI, "fontes": fontes,
                    "ferramentas_chamadas": rastro}

        if decisao.get("tipo") == "resposta":
            citacoes = decisao.get("citacoes") or []
            ids_validos = {f["chunk_id"] for f in fontes}
            citacoes_validas = [c for c in citacoes if c in ids_validos]
            # Travas: sem fontes, ou citando so o que nao veio da busca,
            # a resposta do provedor nao sai.
            if not fontes or (citacoes and not citacoes_validas):
                return {"resposta": NAO_SEI, "fontes": fontes,
                        "ferramentas_chamadas": rastro}
            return {"resposta": decisao.get("texto", NAO_SEI), "fontes": fontes,
                    "ferramentas_chamadas": rastro}

        nome = decisao.get("nome", "")
        argumentos = decisao.get("argumentos") or {}
        chamada_id = decisao.get("id", f"chamada-{len(rastro)}")
        mensagens.append({"papel": "assistente_chamada", "id": chamada_id,
                          "nome": nome, "argumentos": argumentos})
        ferramenta = FERRAMENTAS.get(nome)
        if ferramenta is None:
            rastro.append({"nome": nome, "argumentos": argumentos,
                           "erro": "ferramenta desconhecida"})
            mensagens.append({"papel": "ferramenta", "id": chamada_id, "nome": nome,
                              "resultado": None, "erro": "ferramenta desconhecida"})
            continue
        erro = _validar_argumentos(ferramenta, argumentos)
        if erro:
            rastro.append({"nome": nome, "argumentos": argumentos, "erro": erro})
            mensagens.append({"papel": "ferramenta", "id": chamada_id, "nome": nome,
                              "resultado": None, "erro": erro})
            continue
        resultado = ferramenta.funcao(**argumentos)
        if nome == "buscar_documentos":
            fontes = resultado
        rastro.append({
            "nome": nome,
            "argumentos": argumentos,
            "resultados": len(resultado) if isinstance(resultado, list) else 1,
        })
        mensagens.append({"papel": "ferramenta", "id": chamada_id, "nome": nome,
                          "resultado": resultado})

    # Teto de passos atingido: recusa em vez de travar ou inventar.
    return {"resposta": NAO_SEI, "fontes": fontes, "ferramentas_chamadas": rastro}
