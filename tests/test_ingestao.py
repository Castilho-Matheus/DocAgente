from app.ingestao import dividir_em_chunks
from app.tools import buscar_documentos, listar_documentos


def test_texto_curto_um_chunk_identico():
    texto = "Um paragrafo curto."
    chunks = dividir_em_chunks(texto, documento="doc.md")
    assert len(chunks) == 1
    assert chunks[0]["texto"] == texto
    assert chunks[0]["id"] == "doc.md#0"
    assert chunks[0]["inicio"] == 0


def test_texto_vazio_sem_chunks():
    assert dividir_em_chunks("") == []


def test_texto_longo_respeita_tamanho_e_overlap():
    paragrafo = " ".join(f"palavra{i}" for i in range(60)) + "."
    texto = "\n\n".join([paragrafo] * 6)
    chunks = dividir_em_chunks(texto, documento="doc.md", tamanho=300, overlap=60)
    assert len(chunks) > 1
    assert all(len(c["texto"]) <= 300 for c in chunks)
    # Overlap: o inicio do chunk seguinte cai dentro do chunk anterior.
    for anterior, seguinte in zip(chunks, chunks[1:]):
        assert seguinte["inicio"] < anterior["inicio"] + len(anterior["texto"])


def test_metadados_conferem_com_texto_original():
    texto = "\n\n".join(
        " ".join(f"termo{i}" for i in range(50)) + "." for _ in range(5)
    )
    for chunk in dividir_em_chunks(texto, documento="doc.md", tamanho=250, overlap=50):
        inicio = chunk["inicio"]
        assert texto[inicio : inicio + len(chunk["texto"])] == chunk["texto"]


def test_nenhum_chunk_comeca_no_meio_de_palavra():
    texto = " ".join(f"palavra{i}" for i in range(300))
    for chunk in dividir_em_chunks(texto, tamanho=200, overlap=40):
        assert chunk["texto"].split()[0].startswith("palavra")


def test_busca_discrimina_entre_documentos():
    assert "regras-biblioteca.md" in listar_documentos()
    resultados = buscar_documentos("emprestimo livros biblioteca multa atraso")
    assert resultados and resultados[0]["documento"] == "regras-biblioteca.md"
    assert resultados[0]["chunk_id"].startswith("regras-biblioteca.md#")


def test_busca_sem_base_continua_vazia():
    assert buscar_documentos("previsao tempo amanha") == []
