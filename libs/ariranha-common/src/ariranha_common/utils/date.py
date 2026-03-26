"""Utilidades para parsing de datas em formatos brasileiros."""

from __future__ import annotations

import re
from datetime import date

# Meses por extenso em portugues
_MESES: dict[str, int] = {
    "janeiro": 1, "fevereiro": 2, "marco": 3, "abril": 4,
    "maio": 5, "junho": 6, "julho": 7, "agosto": 8,
    "setembro": 9, "outubro": 10, "novembro": 11, "dezembro": 12,
}

# Regex para formatos comuns
_RE_DMY_BARRA = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")
_RE_DMY_PONTO = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{4})")
_RE_ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
_RE_EXTENSO = re.compile(
    r"(\d{1,2})\s+de\s+(\w+)\s+de\s+(\d{4})", re.IGNORECASE
)


def parse_data_br(texto: str) -> date | None:
    """Tenta parsear uma data em formato brasileiro.

    Formatos suportados:
    - DD/MM/YYYY
    - DD.MM.YYYY
    - YYYY-MM-DD (ISO)
    - "15 de março de 2026" (extenso)

    Args:
        texto: String contendo uma data.

    Returns:
        Objeto date ou None se nao conseguir parsear.
    """
    texto = texto.strip()

    # ISO
    m = _RE_ISO.search(texto)
    if m:
        return _safe_date(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    # DD/MM/YYYY
    m = _RE_DMY_BARRA.search(texto)
    if m:
        return _safe_date(int(m.group(3)), int(m.group(2)), int(m.group(1)))

    # DD.MM.YYYY
    m = _RE_DMY_PONTO.search(texto)
    if m:
        return _safe_date(int(m.group(3)), int(m.group(2)), int(m.group(1)))

    # Extenso
    m = _RE_EXTENSO.search(texto)
    if m:
        dia = int(m.group(1))
        mes_texto = m.group(2).lower()
        # Remover acentos para matching
        mes_texto = mes_texto.replace("ç", "c")
        ano = int(m.group(3))
        mes = _MESES.get(mes_texto)
        if mes:
            return _safe_date(ano, mes, dia)

    return None


def _safe_date(ano: int, mes: int, dia: int) -> date | None:
    try:
        return date(ano, mes, dia)
    except ValueError:
        return None
