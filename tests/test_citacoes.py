from app.citacoes import extrair_citacoes


def test_extrai_citacoes_com_varios_delimitadores():
    chunk_id = "comunicado-secretaria.md#0"
    pares = (
        ("[", "]"),
        ("［", "］"),
        ("【", "】"),
        ("〔", "〕"),
        ("⟦", "⟧"),
        ("〖", "〗"),
        ("〘", "〙"),
        ("〚", "〛"),
        ("(", ")"),
        ("{", "}"),
        ("〈", "〉"),
        ("《", "》"),
        ("「", "」"),
        ("『", "』"),
        ("⟨", "⟩"),
        ("⟪", "⟫"),
    )

    for abertura, fechamento in pares:
        assert extrair_citacoes(f"Resposta {abertura}{chunk_id}{fechamento}.") == [
            chunk_id
        ]


def test_nao_extrai_citacao_com_delimitadores_despareados():
    assert extrair_citacoes("Resposta 【comunicado-secretaria.md#0].") == []
