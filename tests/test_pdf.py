import pytest

from app.ingestao import extrair_paginas_pdf
from app.tools import DATA_DIR, buscar_documentos, ler_trecho, listar_documentos


def test_pdf_de_exemplo_listado_e_extraido():
    assert "edital-bolsa.pdf" in listar_documentos()
    paginas = extrair_paginas_pdf(DATA_DIR / "edital-bolsa.pdf")
    assert len(paginas) == 1
    assert "bolsa de estudos" in paginas[0]


def test_busca_encontra_chunk_de_pdf_com_pagina():
    resultados = buscar_documentos("inscricoes bolsa estudos janeiro")
    assert resultados and resultados[0]["documento"] == "edital-bolsa.pdf"
    assert resultados[0]["pagina"] == 1
    assert resultados[0]["chunk_id"].startswith("edital-bolsa.pdf#p1-")


def test_ler_trecho_de_pdf_devolve_texto():
    texto = ler_trecho("edital-bolsa.pdf")
    assert texto and "resultado da selecao" in texto


def test_pdf_invalido_levanta_erro_visivel(tmp_path):
    falso = tmp_path / "falso.pdf"
    falso.write_bytes(b"isto nao e um pdf")
    with pytest.raises(ValueError):
        extrair_paginas_pdf(falso)
