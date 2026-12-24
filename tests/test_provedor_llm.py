import httpx

from app.agente import NAO_SEI, executar_agente
from app.provedor_llm import ProvedorCompativelOpenAI


def _provedor(handler):
    cliente = httpx.Client(transport=httpx.MockTransport(handler))
    return ProvedorCompativelOpenAI(chave="chave-de-teste", cliente=cliente)


def _resposta_tool_call():
    return httpx.Response(200, json={"choices": [{"message": {
        "content": None,
        "tool_calls": [{"id": "call_1", "type": "function", "function": {
            "name": "buscar_documentos",
            "arguments": "{\"consulta\": \"horario secretaria\"}"}}],
    }}]})


def _resposta_texto(texto):
    return httpx.Response(200, json={"choices": [{"message": {"content": texto}}]})


def test_traduz_chamada_e_resposta_com_citacao_valida():
    chamadas = []

    def handler(request):
        chamadas.append(request)
        if len(chamadas) == 1:
            return _resposta_tool_call()
        return _resposta_texto(
            "O atendimento e das 8h as 17h [comunicado-secretaria.md#0].")

    r = executar_agente("horario da secretaria?", provedor=_provedor(handler))
    assert "8h as 17h" in r["resposta"]
    assert r["ferramentas_chamadas"][0]["nome"] == "buscar_documentos"
    assert len(chamadas) == 2


def test_citacao_com_colchetes_unicode_e_validada():
    chamadas = []

    def handler(request):
        chamadas.append(request)
        if len(chamadas) == 1:
            return _resposta_tool_call()
        return _resposta_texto(
            "O atendimento e das 8h as 17h "
            "【comunicado-secretaria.md#0】.")

    r = executar_agente("horario da secretaria?", provedor=_provedor(handler))
    assert "8h as 17h" in r["resposta"]
    assert r["fontes"][0]["chunk_id"] == "comunicado-secretaria.md#0"


def test_citacao_inventada_do_llm_e_rejeitada():
    estado = {"n": 0}

    def handler(request):
        estado["n"] += 1
        if estado["n"] == 1:
            return _resposta_tool_call()
        return _resposta_texto("Resposta inventada [documento-falso.md#7].")

    r = executar_agente("horario?", provedor=_provedor(handler))
    assert r["resposta"] == NAO_SEI


def test_erro_429_vira_recusa_limpa_com_erro_no_rastro():
    r = executar_agente(
        "horario?",
        provedor=_provedor(lambda request: httpx.Response(429, json={}, headers={"retry-after": "0"})),
    )
    assert r["resposta"] == NAO_SEI
    assert "429" in r["ferramentas_chamadas"][0]["erro"]


def test_timeout_vira_recusa_limpa():
    def handler(request):
        raise httpx.ReadTimeout("timeout", request=request)

    r = executar_agente("horario?", provedor=_provedor(handler))
    assert r["resposta"] == NAO_SEI
    assert "erro" in r["ferramentas_chamadas"][0]


def test_sem_chave_recusa_sem_chamar_rede():
    provedor = ProvedorCompativelOpenAI(chave="")
    r = executar_agente("horario?", provedor=provedor)
    assert r["resposta"] == NAO_SEI
    assert "LLM_API_KEY" in r["ferramentas_chamadas"][0]["erro"]


def test_429_espera_retry_after_e_tenta_de_novo(monkeypatch):
    import app.provedor_llm as modulo
    esperas = []
    monkeypatch.setattr(modulo.time, "sleep", esperas.append)
    chamadas = {"n": 0}

    def handler(request):
        chamadas["n"] += 1
        if chamadas["n"] == 1:
            return httpx.Response(429, json={}, headers={"retry-after": "7"})
        return _resposta_tool_call()

    provedor = _provedor(handler)
    decisao = provedor.decidir(
        [{"papel": "usuario", "conteudo": "horario?"}], []
    )
    assert decisao["tipo"] == "chamada_ferramenta"
    assert esperas == [7.0]


def test_erro_http_inclui_mensagem_do_provedor():
    provedor = _provedor(lambda request: httpx.Response(
        400, json={"error": {"message": "tool call invalida"}}))
    r = executar_agente("qual o horario da secretaria?", provedor=provedor)
    assert "HTTP 400: tool call invalida" in r["ferramentas_chamadas"][0]["erro"]
