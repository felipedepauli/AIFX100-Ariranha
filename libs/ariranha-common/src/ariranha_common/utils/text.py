"""Utilidades para normalizacao de texto em portugues brasileiro."""

from __future__ import annotations

import re
import unicodedata

# Particulas portuguesas a remover/ignorar em comparacoes
_PARTICULAS = {"da", "de", "do", "das", "des", "dos", "e"}


def remover_diacriticos(texto: str) -> str:
    """Remove acentos e diacriticos de texto.

    Args:
        texto: Texto em portugues.

    Returns:
        Texto sem acentos (ex: "São Paulo" → "Sao Paulo").
    """
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def normalizar_nome(nome: str) -> str:
    """Normaliza nome para comparacao: uppercase, sem acentos, sem particulas.

    Args:
        nome: Nome de pessoa ou empresa.

    Returns:
        Nome normalizado (ex: "João da Silva Neto" → "JOAO SILVA NETO").
    """
    upper = remover_diacriticos(nome.strip().upper())
    # Remover pontuacao
    limpo = re.sub(r"[^\w\s]", "", upper)
    # Remover particulas
    palavras = [p for p in limpo.split() if p.lower() not in _PARTICULAS and p]
    return " ".join(palavras)


def normalizar_razao_social(razao: str) -> str:
    """Normaliza razao social de empresa para comparacao.

    Remove sufixos comuns (LTDA, ME, EPP, SA, EIRELI, etc).

    Args:
        razao: Razao social original.

    Returns:
        Razao social normalizada.
    """
    nome = normalizar_nome(razao)
    # Remover sufixos juridicos
    sufixos = [
        r"\bLTDA\b",
        r"\bME\b",
        r"\bEPP\b",
        r"\bEIRELI\b",
        r"\bS\s*A\b",
        r"\bS/A\b",
        r"\bSS\b",
        r"\bSC\b",
    ]
    for sufixo in sufixos:
        nome = re.sub(sufixo, "", nome)
    return re.sub(r"\s+", " ", nome).strip()
