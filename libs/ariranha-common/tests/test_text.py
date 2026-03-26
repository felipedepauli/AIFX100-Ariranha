"""Testes para ariranha_common.utils.text."""

from ariranha_common.utils.text import (
    normalizar_nome,
    normalizar_razao_social,
    remover_diacriticos,
)


class TestRemoverDiacriticos:
    def test_remove_acentos(self) -> None:
        assert remover_diacriticos("São Paulo") == "Sao Paulo"

    def test_remove_cedilha(self) -> None:
        assert remover_diacriticos("Açúcar") == "Acucar"

    def test_texto_sem_acentos(self) -> None:
        assert remover_diacriticos("Teste") == "Teste"


class TestNormalizarNome:
    def test_normaliza_uppercase_sem_acentos(self) -> None:
        assert normalizar_nome("João da Silva") == "JOAO SILVA"

    def test_remove_particulas(self) -> None:
        assert normalizar_nome("Maria das Dores de Souza") == "MARIA DORES SOUZA"

    def test_remove_espacos_extras(self) -> None:
        assert normalizar_nome("  José   dos   Santos  ") == "JOSE SANTOS"

    def test_remove_pontuacao(self) -> None:
        assert normalizar_nome("Sr. José da Silva Jr.") == "SR JOSE SILVA JR"


class TestNormalizarRazaoSocial:
    def test_remove_ltda(self) -> None:
        assert normalizar_razao_social("Construtora Alpha Ltda") == "CONSTRUTORA ALPHA"

    def test_remove_me(self) -> None:
        assert normalizar_razao_social("Comércio Beta ME") == "COMERCIO BETA"

    def test_remove_sa(self) -> None:
        assert normalizar_razao_social("Empresa Gamma S A") == "EMPRESA GAMMA"

    def test_remove_eireli(self) -> None:
        assert normalizar_razao_social("Delta Serviços EIRELI") == "DELTA SERVICOS"
