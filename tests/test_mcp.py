import asyncio

from mcp_server.server import servidor


def test_mcp_expoe_as_tres_ferramentas_do_registro():
    ferramentas = asyncio.run(servidor.list_tools())
    assert {f.name for f in ferramentas} == {
        "buscar_documentos", "listar_documentos", "ler_trecho"
    }


def test_mcp_busca_devolve_chunk_citavel():
    resultado = asyncio.run(
        servidor.call_tool(
            "buscar_documentos", {"consulta": "horario da secretaria"}
        )
    )
    dados = resultado.structured_content["result"]
    assert dados[0]["chunk_id"] == "comunicado-secretaria.md#0"
