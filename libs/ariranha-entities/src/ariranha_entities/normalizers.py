"""Normalizadores para entity resolution em portugues brasileiro.

Reutiliza funcoes de ariranha_common.utils.text e adiciona
normalizacoes especificas para resolucao de entidades.
"""

from __future__ import annotations

from ariranha_common.utils.cnpj import limpar_cnpj
from ariranha_common.utils.cpf import limpar_cpf
from ariranha_common.utils.text import normalizar_nome, normalizar_razao_social


def normalizar_entidade_empresa(razao_social: str) -> str:
    """Normaliza nome de empresa para matching.

    Args:
        razao_social: Razao social original.

    Returns:
        Razao social normalizada (uppercase, sem acentos, sem sufixos).
    """
    return normalizar_razao_social(razao_social)


def normalizar_entidade_pessoa(nome: str) -> str:
    """Normaliza nome de pessoa para matching.

    Args:
        nome: Nome original.

    Returns:
        Nome normalizado (uppercase, sem acentos, sem particulas).
    """
    return normalizar_nome(nome)


def normalizar_identificador_cnpj(cnpj: str) -> str | None:
    """Normaliza CNPJ para matching exato.

    Args:
        cnpj: CNPJ com ou sem pontuacao.

    Returns:
        CNPJ limpo com 14 digitos, ou None se invalido.
    """
    try:
        return limpar_cnpj(cnpj)
    except Exception:
        return None


def normalizar_identificador_cpf(cpf: str) -> str | None:
    """Normaliza CPF para matching exato.

    Args:
        cpf: CPF com ou sem pontuacao.

    Returns:
        CPF limpo com 11 digitos, ou None se invalido.
    """
    try:
        return limpar_cpf(cpf)
    except Exception:
        return None
