from evals.rodar_evals import (
    carregar_casos,
    gerar_relatorio_md,
    pontuar,
    resumir,
    rodar,
)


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


def test_erro_do_provedor_nao_conta_como_recusa_correta():
    caso = {"pergunta": "Qual a previsao do tempo?",
            "esperado": "recusar_sem_base"}
    resultado = {
        "resposta": "Nao sei: nao encontrei base nos documentos.",
        "ferramentas_chamadas": [
            {"nome": "provedor", "erro": "provedor respondeu HTTP 429"}
        ],
    }
    pontuacao = pontuar(caso, resultado)
    assert pontuacao["erro_provedor"] == "provedor respondeu HTTP 429"
    assert pontuacao["aprovado"] is False


def test_pontuacao_aceita_delimitadores_e_espacos_unicode():
    caso = {
        "pergunta": "Qual o horario da secretaria?",
        "esperado": "responder_com_citacao",
        "chunk_esperado": "comunicado-secretaria.md#0",
        "termos_esperados": ["8h", "17h", "3 dias"],
    }
    resultado = {
        "resposta": (
            "Atendimento das 8\u202fh às 17\u202fh; solicite com 3\u202fdias "
            "【comunicado-secretaria.md#0】."
        )
    }
    assert pontuar(caso, resultado)["aprovado"] is True


def test_metricas_de_resposta_ignoram_casos_com_erro_do_provedor():
    resultados = [
        {
            "pergunta": "Qual o cardapio?",
            "esperado": "recusar_sem_base",
            "comportamento_correto": True,
            "aprovado": False,
            "erro_provedor": "provedor respondeu HTTP 429",
            "latencia_ms": 30,
        }
    ]

    resumo = resumir(resultados, "llm")

    assert resumo["taxa_recusa_correta"] is None
    assert "Recusa correta (casos sem base): N/A" in gerar_relatorio_md(resumo)
