"""Testes para ariranha_common.utils.money."""

from decimal import Decimal

from ariranha_common.utils.money import parse_valor_br


class TestParseValorBr:
    def test_formato_brasileiro_completo(self) -> None:
        assert parse_valor_br("R$ 1.234.567,89") == Decimal("1234567.89")

    def test_formato_brasileiro_sem_espaco(self) -> None:
        assert parse_valor_br("R$89.500,00") == Decimal("89500.00")

    def test_formato_brasileiro_simples(self) -> None:
        assert parse_valor_br("89500,00") == Decimal("89500.00")

    def test_formato_americano(self) -> None:
        assert parse_valor_br("89500.00") == Decimal("89500.00")

    def test_valor_com_ponto_milhar(self) -> None:
        assert parse_valor_br("1.234.567") == Decimal("1234567")

    def test_texto_vazio_retorna_none(self) -> None:
        assert parse_valor_br("") is None

    def test_texto_invalido_retorna_none(self) -> None:
        assert parse_valor_br("abc") is None

    def test_valor_zero(self) -> None:
        assert parse_valor_br("R$ 0,00") == Decimal("0.00")
