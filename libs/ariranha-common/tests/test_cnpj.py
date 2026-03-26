"""Testes para ariranha_common.utils.cnpj."""

import pytest
from conftest import CNPJ_DIGITO_ERRADO, CNPJ_FORMATADO, CNPJ_INVALIDO, CNPJ_VALIDO

from ariranha_common.exceptions import AriranhaCNPJInvalidoError
from ariranha_common.utils.cnpj import (
    extrair_cnpj_basico,
    formatar_cnpj,
    limpar_cnpj,
    validar_cnpj,
)


class TestLimparCnpj:
    def test_limpar_cnpj_sem_pontuacao(self) -> None:
        assert limpar_cnpj(CNPJ_VALIDO) == CNPJ_VALIDO

    def test_limpar_cnpj_com_pontuacao(self) -> None:
        assert limpar_cnpj(CNPJ_FORMATADO) == CNPJ_VALIDO

    def test_limpar_cnpj_com_espacos(self) -> None:
        assert limpar_cnpj(f"  {CNPJ_VALIDO}  ") == CNPJ_VALIDO

    def test_limpar_cnpj_curto_levanta_erro(self) -> None:
        with pytest.raises(AriranhaCNPJInvalidoError):
            limpar_cnpj("1234")

    def test_limpar_cnpj_com_letras_levanta_erro(self) -> None:
        with pytest.raises(AriranhaCNPJInvalidoError):
            limpar_cnpj("1122233300AB81")


class TestFormatarCnpj:
    def test_formatar_cnpj_valido(self) -> None:
        assert formatar_cnpj(CNPJ_VALIDO) == CNPJ_FORMATADO

    def test_formatar_cnpj_ja_formatado(self) -> None:
        assert formatar_cnpj(CNPJ_FORMATADO) == CNPJ_FORMATADO


class TestValidarCnpj:
    def test_cnpj_valido(self) -> None:
        assert validar_cnpj(CNPJ_VALIDO) is True

    def test_cnpj_formatado_valido(self) -> None:
        assert validar_cnpj(CNPJ_FORMATADO) is True

    def test_cnpj_digito_errado(self) -> None:
        assert validar_cnpj(CNPJ_DIGITO_ERRADO) is False

    def test_cnpj_todos_iguais(self) -> None:
        assert validar_cnpj("11111111111111") is False

    def test_cnpj_invalido(self) -> None:
        assert validar_cnpj(CNPJ_INVALIDO) is False

    def test_cnpj_curto(self) -> None:
        assert validar_cnpj("123") is False


class TestExtrairCnpjBasico:
    def test_extrair_basico(self) -> None:
        assert extrair_cnpj_basico(CNPJ_VALIDO) == "11222333"
