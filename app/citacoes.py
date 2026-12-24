"""Extracao de citacoes de chunks em diferentes estilos de delimitadores."""
import re

_PARES_DELIMITADORES = (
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
_CARACTERES_DELIMITADORES = re.escape(
    "".join(caractere for par in _PARES_DELIMITADORES for caractere in par)
)
_ID_CHUNK = rf"[^{_CARACTERES_DELIMITADORES}]+#[^{_CARACTERES_DELIMITADORES}]+"
_PADROES_CITACAO = [
    re.compile(rf"{re.escape(abertura)}({_ID_CHUNK}){re.escape(fechamento)}")
    for abertura, fechamento in _PARES_DELIMITADORES
]


def extrair_citacoes(texto: str) -> list[str]:
    """Retorna IDs de chunk citados entre delimitadores pareados conhecidos."""
    encontradas = (
        (match.start(), match.group(1))
        for padrao in _PADROES_CITACAO
        for match in padrao.finditer(texto)
    )
    return [citacao for _, citacao in sorted(encontradas)]
