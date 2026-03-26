"""Pipeline de entity resolution.

Combina matching exato (CNPJ/CPF) com fuzzy (nome + localidade)
para determinar se duas entidades sao a mesma.
"""

from __future__ import annotations

from dataclasses import dataclass

from .matchers import match_cnpj, similaridade_empresa, similaridade_nome


@dataclass(frozen=True)
class MatchResult:
    """Resultado de uma tentativa de matching."""

    matched: bool
    score: float
    metodo: str


def resolver_empresa(
    cnpj_a: str | None,
    razao_a: str,
    cnpj_b: str | None,
    razao_b: str,
    *,
    threshold_fuzzy: float = 0.85,
) -> MatchResult:
    """Tenta resolver se duas empresas sao a mesma entidade.

    Prioriza matching exato por CNPJ; se nao disponivel, usa fuzzy por nome.

    Args:
        cnpj_a: CNPJ da primeira empresa (pode ser None).
        razao_a: Razao social da primeira empresa.
        cnpj_b: CNPJ da segunda empresa (pode ser None).
        razao_b: Razao social da segunda empresa.
        threshold_fuzzy: Limiar para matching fuzzy.

    Returns:
        MatchResult com status, score e metodo usado.
    """
    # Matching exato por CNPJ
    if cnpj_a and cnpj_b:
        matched = match_cnpj(cnpj_a, cnpj_b)
        return MatchResult(matched=matched, score=1.0 if matched else 0.0, metodo="cnpj_exato")

    # Fuzzy por razao social
    score = similaridade_empresa(razao_a, razao_b)
    return MatchResult(
        matched=score >= threshold_fuzzy,
        score=score,
        metodo="fuzzy_razao_social",
    )


def resolver_pessoa(
    nome_a: str,
    nome_b: str,
    *,
    threshold_fuzzy: float = 0.85,
) -> MatchResult:
    """Tenta resolver se duas pessoas sao a mesma entidade via nome.

    Args:
        nome_a: Nome da primeira pessoa.
        nome_b: Nome da segunda pessoa.
        threshold_fuzzy: Limiar para matching fuzzy.

    Returns:
        MatchResult com status, score e metodo usado.
    """
    score = similaridade_nome(nome_a, nome_b)
    return MatchResult(
        matched=score >= threshold_fuzzy,
        score=score,
        metodo="fuzzy_nome",
    )
