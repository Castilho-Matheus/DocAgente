# Servidor MCP (semana 3)

Expõe `buscar_documentos`, `ler_trecho` e `listar_documentos` via SDK
oficial de MCP em Python (transporte stdio), reaproveitando o registro
de ferramentas de `app/agente.py` — as mesmas ferramentas da API, sem
duplicar lógica.

Uso local:

```bash
python -m mcp_server.server
```

Clientes MCP (ex.: Claude Desktop, VS Code) apontam para esse comando
na pasta do projeto, com o ambiente virtual ativo.
