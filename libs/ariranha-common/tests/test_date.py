"""Testes para ariranha_common.utils.date."""

from datetime import date

from ariranha_common.utils.date import parse_data_br


class TestParseDataBr:
    def test_formato_barra(self) -> None:
        assert parse_data_br("15/05/2026") == date(2026, 5, 15)

    def test_formato_ponto(self) -> None:
        assert parse_data_br("15.05.2026") == date(2026, 5, 15)

    def test_formato_iso(self) -> None:
        assert parse_data_br("2026-05-15") == date(2026, 5, 15)

    def test_formato_extenso(self) -> None:
        assert parse_data_br("15 de maio de 2026") == date(2026, 5, 15)

    def test_formato_extenso_marco(self) -> None:
        assert parse_data_br("1 de marco de 2026") == date(2026, 3, 1)

    def test_data_invalida_retorna_none(self) -> None:
        assert parse_data_br("32/13/2026") is None

    def test_texto_vazio_retorna_none(self) -> None:
        assert parse_data_br("") is None

    def test_texto_sem_data_retorna_none(self) -> None:
        assert parse_data_br("nenhuma data aqui") is None
