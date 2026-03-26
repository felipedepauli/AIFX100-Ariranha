"""Tipos Pydantic compartilhados por todos os modulos do Ariranha."""

from __future__ import annotations

import enum
import re
from typing import Annotated

from pydantic import AfterValidator, BaseModel


def _validar_cnpj(valor: str) -> str:
    """Valida formato de CNPJ (14 digitos, sem pontuacao)."""
    limpo = re.sub(r"[.\-/]", "", valor)
    if not re.fullmatch(r"\d{14}", limpo):
        msg = f"CNPJ invalido: {valor}"
        raise ValueError(msg)
    return limpo


def _validar_cpf(valor: str) -> str:
    """Valida formato de CPF (11 digitos, sem pontuacao)."""
    limpo = re.sub(r"[.\-]", "", valor)
    if not re.fullmatch(r"\d{11}", limpo):
        msg = f"CPF invalido: {valor}"
        raise ValueError(msg)
    return limpo


def _validar_score(valor: int) -> int:
    """Valida que score esta entre 0 e 100."""
    if not 0 <= valor <= 100:
        msg = f"Score deve ser 0-100, recebeu {valor}"
        raise ValueError(msg)
    return valor


CNPJ = Annotated[str, AfterValidator(_validar_cnpj)]
CPF = Annotated[str, AfterValidator(_validar_cpf)]
AlertScore = Annotated[int, AfterValidator(_validar_score)]


class TipoAlerta(enum.StrEnum):
    """Tipos de alerta detectaveis pelo sistema."""

    EMPRESA_CEIS = "empresa_ceis"
    EMPRESA_RECEM_CRIADA = "empresa_recem_criada"
    SOCIO_SERVIDOR = "socio_servidor"
    SOBREPRECO = "sobrepreco"
    FRACIONAMENTO = "fracionamento"
    ENDERECO_RESIDENCIAL = "endereco_residencial"
    ZERO_FUNCIONARIOS = "zero_funcionarios"
    CONFLITO_INTERESSE = "conflito_interesse"
    CONLUIO_LICITACAO = "conluio_licitacao"
    OBRA_NAO_DETECTADA = "obra_nao_detectada"
    CADEIA_PROPRIETARIA_PROFUNDA = "cadeia_proprietaria_profunda"
    PROPRIEDADE_CIRCULAR = "propriedade_circular"
    OUTRO = "outro"


class StatusAlerta(enum.StrEnum):
    """Status do ciclo de vida de um alerta."""

    NOVO = "novo"
    EM_ANALISE = "em_analise"
    CONFIRMADO = "confirmado"
    DESCARTADO = "descartado"
    ARQUIVADO = "arquivado"


class TipoAto(enum.StrEnum):
    """Tipos de atos extraidos de diarios oficiais."""

    DISPENSA_LICITACAO = "dispensa_licitacao"
    INEXIGIBILIDADE = "inexigibilidade"
    PREGAO = "pregao"
    CONCORRENCIA = "concorrencia"
    TOMADA_PRECOS = "tomada_precos"
    CONVITE = "convite"
    CONTRATO = "contrato"
    ADITIVO = "aditivo"
    NOMEACAO = "nomeacao"
    EXONERACAO = "exoneracao"
    OUTRO = "outro"


class ModalidadeLicitacao(enum.StrEnum):
    """Modalidades de licitacao conforme Lei 14.133/2021."""

    PREGAO = "pregao"
    CONCORRENCIA = "concorrencia"
    CONCURSO = "concurso"
    LEILAO = "leilao"
    DIALOGO_COMPETITIVO = "dialogo_competitivo"
    DISPENSA = "dispensa"
    INEXIGIBILIDADE = "inexigibilidade"


class Alerta(BaseModel):
    """Modelo de alerta gerado pelo sistema."""

    model_config = {"frozen": True}

    tipo: TipoAlerta
    score: int
    titulo: str
    descricao: str
    municipio_ibge: str | None = None
    uf: str | None = None
    entidades_cnpj: list[str] = []
    fonte_modulo: str = ""
    status: StatusAlerta = StatusAlerta.NOVO
