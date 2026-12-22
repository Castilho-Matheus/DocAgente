from fastapi.testclient import TestClient

from app.agente import NAO_SEI, executar_agente, schemas_das_ferramentas
from app.main import app

client = TestClient(app)


def test_laco_busca_e_responde_citando_chunk_real():
    r = executar_agente("qual o horario de atendimento da secretaria?")
    assert r["fontes"] and r["fontes"][0]["chunk_id"] in r["resposta"]
    assert "comunicado-secretaria.md" in r["resposta"]
    assert r["ferramentas_chamadas"][0]["nome"] == "buscar_documentos"
    assert r["ferramentas_chamadas"][0]["resultados"] >= 1


def test_sem_base_recusa_com_rastro_da_busca_vazia():
    r = executar_agente("qual a previsao do tempo amanha?")
    assert r["resposta"] == NAO_SEI
    assert r["fontes"] == []
    assert r["ferramentas_chamadas"][0]["resultados"] == 0


class ProvedorCitacaoInventada:
    def decidir(self, mensagens, ferramentas):
        if not any(m["papel"] == "ferramenta" for m in mensagens):
            return {"tipo": "chamada_ferramenta", "nome": "buscar_documentos",
                    "argumentos": {"consulta": "secretaria"}}
        return {"tipo": "resposta", "texto": "Resposta inventada.",
                "citacoes": ["documento-que-nao-existe.md#99"]}


def test_citacao_fora_das_fontes_e_rejeitada():
    r = executar_agente("secretaria", provedor=ProvedorCitacaoInventada())
    assert r["resposta"] == NAO_SEI


class ProvedorFerramentaDesconhecida:
    def decidir(self, mensagens, ferramentas):
        return {"tipo": "chamada_ferramenta", "nome": "apagar_tudo",
                "argumentos": {}}


def test_ferramenta_desconhecida_e_teto_de_passos():
    r = executar_agente("oi", provedor=ProvedorFerramentaDesconhecida(), max_passos=3)
    assert r["resposta"] == NAO_SEI
    assert len(r["ferramentas_chamadas"]) == 3
    assert all("erro" in passo for passo in r["ferramentas_chamadas"])


class ProvedorArgumentoInvalido:
    def decidir(self, mensagens, ferramentas):
        if len(mensagens) == 1:
            return {"tipo": "chamada_ferramenta", "nome": "buscar_documentos",
                    "argumentos": {}}
        return {"tipo": "resposta", "texto": "ok", "citacoes": []}


def test_argumento_invalido_vira_erro_no_rastro():
    r = executar_agente("oi", provedor=ProvedorArgumentoInvalido())
    assert "erro" in r["ferramentas_chamadas"][0]
    assert r["resposta"] == NAO_SEI  # sem fontes, trava segura a resposta


def test_registro_tem_as_tres_ferramentas_com_schema():
    nomes = {s["nome"] for s in schemas_das_ferramentas()}
    assert nomes == {"buscar_documentos", "listar_documentos", "ler_trecho"}


def test_api_devolve_rastro_e_modo(monkeypatch):
    monkeypatch.setenv("DOCAGENTE_PROVEDOR", "mock")
    r = client.post("/perguntas", json={"texto": "horario da secretaria"})
    corpo = r.json()
    assert corpo["modo"] == "mock"
    assert corpo["ferramentas_chamadas"][0]["nome"] == "buscar_documentos"
    assert corpo["fontes"]


def test_pagina_chat_servida_na_raiz():
    r = client.get("/")
    assert r.status_code == 200
    assert "DocAgente" in r.text
    assert "/perguntas" in r.text
