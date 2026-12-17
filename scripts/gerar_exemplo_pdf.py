"""Gera o PDF ficticio de exemplo (data/exemplos/edital-bolsa.pdf).

O PDF nao e versionado: este script e a fonte, transparente e revisavel.
Rode antes dos testes: python scripts/gerar_exemplo_pdf.py
"""
from pathlib import Path

LINHAS = [
    "Edital ficticio - Bolsa de estudos",
    "Documento de exemplo, inventado para este prototipo.",
    "As inscricoes para a bolsa de estudos vao ate 30 de janeiro.",
    "O resultado da selecao sai em 15 de fevereiro.",
]


def pdf_simples(linhas: list[str]) -> bytes:
    conteudo = "BT /F1 12 Tf 50 800 Td " + " ".join(
        f"({linha}) Tj 0 -18 Td " for linha in linhas) + "ET"
    objetos = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n%s\nendstream" % (len(conteudo), conteudo.encode()),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    saida = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objetos, start=1):
        offsets.append(len(saida))
        saida += b"%d 0 obj\n%s\nendobj\n" % (i, obj)
    xref = len(saida)
    saida += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objetos) + 1)
    for off in offsets:
        saida += b"%010d 00000 n \n" % off
    saida += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF" % (
        len(objetos) + 1, xref)
    return bytes(saida)


if __name__ == "__main__":
    destino = Path(__file__).resolve().parent.parent / "data/exemplos/edital-bolsa.pdf"
    destino.write_bytes(pdf_simples(LINHAS))
    print(f"gerado: {destino}")
