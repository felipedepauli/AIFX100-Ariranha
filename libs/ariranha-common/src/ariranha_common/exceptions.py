"""Excecoes customizadas do Ariranha.

Toda excecao do sistema herda de AriranhaError.
Nunca use `raise Exception(...)` — sempre use uma excecao deste modulo.
"""


class AriranhaError(Exception):
    """Excecao base do Ariranha."""


class AriranhaValidacaoError(AriranhaError):
    """Erro de validacao de dados."""


class AriranhaCNPJInvalidoError(AriranhaValidacaoError):
    """CNPJ com formato ou digito verificador invalido."""

    def __init__(self, cnpj: str) -> None:
        self.cnpj = cnpj
        super().__init__(f"CNPJ invalido: {cnpj}")


class AriranhaCPFInvalidoError(AriranhaValidacaoError):
    """CPF com formato ou digito verificador invalido."""

    def __init__(self, cpf: str) -> None:
        self.cpf = cpf
        super().__init__(f"CPF invalido: {cpf}")


class AriranhaEntidadeNaoEncontradaError(AriranhaError):
    """Entidade nao encontrada no grafo ou banco."""

    def __init__(self, tipo: str, identificador: str) -> None:
        self.tipo = tipo
        self.identificador = identificador
        super().__init__(f"{tipo} nao encontrado(a): {identificador}")


class AriranhaConexaoError(AriranhaError):
    """Erro de conexao com servico externo (banco, API)."""


class AriranhaAPIExternaError(AriranhaError):
    """Erro ao chamar API externa (Portal Transparencia, OpenAI, etc)."""

    def __init__(self, servico: str, status_code: int | None = None, detalhe: str = "") -> None:
        self.servico = servico
        self.status_code = status_code
        msg = f"Erro na API {servico}"
        if status_code:
            msg += f" (HTTP {status_code})"
        if detalhe:
            msg += f": {detalhe}"
        super().__init__(msg)
