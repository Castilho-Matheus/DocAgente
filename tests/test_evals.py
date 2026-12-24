from evals.rodar_evals import carregar_casos, pontuar, resumir, rodar


def test_suite_mock_aprova_todos_os_casos():
    resultados = rodar(carregar_casos())
    resumo = resumir(resultados, "mock")
    assert resumo["total_casos"] == 9
    assert resumo["aprovados"] == 9
    assert resumo["taxa_citacao_correta"] == 1.0
    assert resumo["taxa_recusa_correta"] == 1.0


def test_pontuacao_reprova_caso_errado():
    caso = {
        "pergunta": "Qual o horario da secretaria?",
        "esperado": "responder_com_citacao",
        "chunk_esperado": "comunicado-secretaria.md#0",
        "termos_esperados": ["8h"],
    }
    errado = {"resposta": "Abre as 9h [documento-inventado.md#0]."}
    assert pontuar(caso, errado)["aprovado"] is False


def test_pontuacao_aceita_citacao_com_colchetes_unicode():
    caso = {
        "pergunta": "Qual o horario da secretaria?",
        "esperado": "responder_com_citacao",
        "chunk_esperado": "comunicado-secretaria.md#0",
        "termos_esperados": ["8h"],
    }
    resultado = {
        "resposta": "Abre as 8h 【comunicado-secretaria.md#0】."
    }
    assert pontuar(caso, resultado)["aprovado"] is True


def test_pontuacao_normaliza_espacos_unicode_em_numeros_e_unidades():
    caso = {
        "pergunta": "Qual o horario da secretaria?",
        "esperado": "responder_com_citacao",
        "chunk_esperado": "comunicado-secretaria.md#0",
        "termos_esperados": ["8h", "17h", "3 dias"],
    }
    resultado = {
        "resposta": (
            "Atendimento das 8\u202fh às 17\u202fh. "
            "Solicite com 3\u202fdias 【comunicado-secretaria.md#0】."
        )
    }
    assert pontuar(caso, resultado)["aprovado"] is True
