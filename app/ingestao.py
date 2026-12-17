"""Ingestao de documentos de texto: chunking puro e testavel.

Semana 1: apenas .md/.txt (PDF fica para a sessao seguinte). Cada chunk
carrega documento, indice e posicao inicial no texto original, para a
citacao ser verificavel: texto[inicio:inicio+len(chunk)] == chunk.
IDs sao deterministicos ("documento#indice"), sem UUID aleatorio, para
testes e evals terem saida estavel.
"""


def _ponto_de_quebra(texto: str, inicio: int, fim: int) -> int:
    """Escolhe onde cortar a janela [inicio, fim): paragrafo, frase, espaco."""
    janela = texto[inicio:fim]
    minimo = len(janela) // 2  # nao aceita quebra na primeira metade
    for separador in ("\n\n", ". ", "! ", "? ", "\n", " "):
        pos = janela.rfind(separador)
        if pos >= minimo:
            return inicio + pos + len(separador)
    return fim


def dividir_em_chunks(
    texto: str, documento: str = "", tamanho: int = 800, overlap: int = 120
) -> list[dict]:
    """Divide o texto em chunks de ate `tamanho` caracteres, com overlap.

    Quebra preferindo fim de paragrafo, depois fim de frase, depois espaco;
    nunca corta no meio de uma palavra se houver alternativa na janela.
    """
    if tamanho <= 0 or not 0 <= overlap < tamanho:
        raise ValueError("tamanho deve ser positivo e overlap menor que tamanho")
    if not texto:
        return []

    chunks = []
    inicio = 0
    while inicio < len(texto):
        # Pula espacos iniciais ajustando a posicao, sem quebrar o metadado.
        while inicio < len(texto) and texto[inicio] in " \t\n":
            inicio += 1
        if inicio >= len(texto):
            break
        fim = min(inicio + tamanho, len(texto))
        if fim < len(texto):
            fim = _ponto_de_quebra(texto, inicio, fim)
        trecho = texto[inicio:fim].rstrip()
        if trecho:
            indice = len(chunks)
            chunks.append(
                {
                    "id": f"{documento}#{indice}" if documento else str(indice),
                    "documento": documento,
                    "indice": indice,
                    "inicio": inicio,
                    "texto": trecho,
                }
            )
        if fim >= len(texto):
            break
        # Proximo chunk comeca `overlap` caracteres antes do fim, alinhado
        # ao inicio de uma palavra para nao comecar no meio dela.
        proximo = max(fim - overlap, inicio + 1)
        espaco = texto.find(" ", proximo, fim)
        if espaco != -1:
            proximo = espaco + 1
        inicio = proximo
    return chunks
