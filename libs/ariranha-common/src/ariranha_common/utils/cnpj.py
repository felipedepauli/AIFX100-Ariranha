"""Utilidades para CNPJ: validacao, formatacao e digito verificador."""

from __future__ import annotations

import re

from ariranha_common.exceptions import AriranhaCNPJInvalidoError


def limpar_cnpj(cnpj: str) -> str:
    """Remove pontuacao de um CNPJ, retornando apenas digitos.

    Args:
        cnpj: CNPJ com ou sem pontuacao.

    Returns:
        String com 14 digitos.

    Raises:
        AriranhaCNPJInvalidoError: Se o resultado nao tiver 14 digitos.
    """
    limpo = re.sub(r"[.\-/]", "", cnpj.strip())
    if not re.fullmatch(r"\d{14}", limpo):
        raise AriranhaCNPJInvalidoError(cnpj)
    return limpo


def formatar_cnpj(cnpj: str) -> str:
    """Formata CNPJ com pontuacao: XX.XXX.XXX/XXXX-XX.

    Args:
        cnpj: CNPJ com 14 digitos (com ou sem pontuacao).

    Returns:
        CNPJ formatado.
    """
    limpo = limpar_cnpj(cnpj)
    return f"{limpo[:2]}.{limpo[2:5]}.{limpo[5:8]}/{limpo[8:12]}-{limpo[12:]}"


def _calcular_digito(cnpj_parcial: str, pesos: list[int]) -> int:
    soma = sum(int(d) * p for d, p in zip(cnpj_parcial, pesos, strict=False))
    resto = soma % 11
    return 0 if resto < 2 else 11 - resto


def validar_cnpj(cnpj: str) -> bool:
    """Valida CNPJ incluindo digitos verificadores.

    Args:
        cnpj: CNPJ com ou sem pontuacao.

    Returns:
        True se o CNPJ e valido.
    """
    try:
        limpo = limpar_cnpj(cnpj)
    except AriranhaCNPJInvalidoError:
        return False

    # Rejeitar CNPJs com todos os digitos iguais
    if len(set(limpo)) == 1:
        return False

    pesos_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    pesos_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]

    d1 = _calcular_digito(limpo[:12], pesos_1)
    d2 = _calcular_digito(limpo[:13], pesos_2)

    return limpo[12] == str(d1) and limpo[13] == str(d2)


def extrair_cnpj_basico(cnpj: str) -> str:
    """Extrai os 8 primeiros digitos (CNPJ basico) que identificam a empresa.

    Args:
        cnpj: CNPJ com 14 digitos.

    Returns:
        Os 8 primeiros digitos.
    """
    return limpar_cnpj(cnpj)[:8]
