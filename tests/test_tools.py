from app.tools import buscar_documentos, ler_trecho, listar_documentos


def test_lista_documentos_de_exemplo():
    assert "comunicado-secretaria.md" in listar_documentos()


def test_busca_encontra_termo():
    resultados = buscar_documentos("horario atendimento secretaria")
    assert resultados and resultados[0]["documento"] == "comunicado-secretaria.md"


def test_busca_sem_base_retorna_vazio():
    assert buscar_documentos("previsao tempo amanha") == []


def test_ler_trecho_bloqueia_fora_da_pasta():
    assert ler_trecho("../README.md") is None
