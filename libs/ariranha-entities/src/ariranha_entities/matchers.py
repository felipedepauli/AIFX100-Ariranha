"""Matchers para entity resolution: exato e fuzzy."""

from __future__ import annotations

from difflib import SequenceMatcher

from .normalizers import (
    normalizar_entidade_empresa,
    normalizar_entidade_pessoa,
    normalizar_identificador_cnpj,
)


def match_cnpj(cnpj_a: str, cnpj_b: str) -> bool:
    """Verifica se dois CNPJs sao iguais apos normalizacao.

    Args:
        cnpj_a: Primeiro CNPJ.
        cnpj_b: Segundo CNPJ.

    Returns:
        True se os CNPJs sao equivalentes.
    """
    a = normalizar_identificador_cnpj(cnpj_a)
    b = normalizar_identificador_cnpj(cnpj_b)
    if a is None or b is None:
        return False
    return a == b


def similaridade_nome(nome_a: str, nome_b: str) -> float:
    """Calcula similaridade entre dois nomes normalizados.

    Args:
        nome_a: Primeiro nome.
        nome_b: Segundo nome.

    Returns:
        Score de similaridade entre 0.0 e 1.0.
    """
    a = normalizar_entidade_pessoa(nome_a)
    b = normalizar_entidade_pessoa(nome_b)
    return SequenceMatcher(None, a, b).ratio()


def similaridade_empresa(razao_a: str, razao_b: str) -> float:
    """Calcula similaridade entre duas razoes sociais normalizadas.

    Args:
        razao_a: Primeira razao social.
        razao_b: Segunda razao social.

    Returns:
        Score de similaridade entre 0.0 e 1.0.
    """
    a = normalizar_entidade_empresa(razao_a)
    b = normalizar_entidade_empresa(razao_b)
    return SequenceMatcher(None, a, b).ratio()


def match_fuzzy_nome(nome_a: str, nome_b: str, threshold: float = 0.85) -> bool:
    """Verifica se dois nomes sao provavelmente a mesma pessoa.

    Args:
        nome_a: Primeiro nome.
        nome_b: Segundo nome.
        threshold: Limiar de similaridade (default 0.85).

    Returns:
        True se a similaridade excede o limiar.
    """
    return similaridade_nome(nome_a, nome_b) >= threshold
