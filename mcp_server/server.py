"""Servidor MCP do DocAgente (semana 3).

Expoe as MESMAS ferramentas do agente (buscar_documentos,
listar_documentos, ler_trecho) via protocolo MCP, reaproveitando o
registro em app/agente.py - nenhuma logica duplicada. Transporte stdio,
o padrao para clientes MCP locais.

Uso: python -m mcp_server.server
"""
from mcp.server.mcpserver import MCPServer

from app.agente import FERRAMENTAS

servidor = MCPServer(
    name="docagente",
    instructions=(
        "Ferramentas de busca sobre a base de documentos do DocAgente. "
        "Cite sempre o chunk_id devolvido pela busca."
    ),
)


def _registrar() -> None:
    # Assinaturas tipadas para o SDK gerar o schema; a execucao vai
    # direto para a funcao do registro compartilhado com a API.
    def buscar_documentos(consulta: str) -> list[dict]:
        return FERRAMENTAS["buscar_documentos"].funcao(consulta=consulta)

    def listar_documentos() -> list[str]:
        return FERRAMENTAS["listar_documentos"].funcao()

    def ler_trecho(documento: str) -> dict:
        return FERRAMENTAS["ler_trecho"].funcao(documento=documento)

    for funcao in (buscar_documentos, listar_documentos, ler_trecho):
        ferramenta = FERRAMENTAS[funcao.__name__]
        servidor.add_tool(
            funcao, name=ferramenta.nome, description=ferramenta.descricao
        )


_registrar()


def main() -> None:
    servidor.run(transport="stdio")


if __name__ == "__main__":
    main()
