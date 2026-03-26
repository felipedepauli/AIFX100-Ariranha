"""Utilidades para parsing de valores monetarios em formato brasileiro."""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation


def parse_valor_br(texto: str) -> Decimal | None:
    """Parseia valor monetario em formato brasileiro.

    Formatos suportados:
    - R$ 1.234.567,89
    - R$1234567,89
    - 1.234.567,89
    - 1234567.89 (formato americano)
    - 89500,00
    - 89.500,00

    Args:
        texto: String contendo um valor monetario.

    Returns:
        Valor como Decimal ou None se nao conseguir parsear.
    """
    texto = texto.strip()

    # Remover prefixo R$
    texto = re.sub(r"R\$\s*", "", texto)

    # Remover espacos e parenteses
    texto = texto.replace(" ", "").strip("()")

    if not texto:
        return None

    # Detectar formato brasileiro (ponto como milhar, virgula como decimal)
    # vs formato americano (virgula como milhar, ponto como decimal)
    if "," in texto:
        # Formato brasileiro: 1.234.567,89
        # Remover pontos de milhar, trocar virgula por ponto
        texto = texto.replace(".", "").replace(",", ".")
    elif texto.count(".") > 1:
        # Multiplos pontos = milhar em formato americano: 1.234.567
        texto = texto.replace(".", "")

    try:
        valor = Decimal(texto)
        return valor if valor >= 0 else None
    except InvalidOperation:
        return None
