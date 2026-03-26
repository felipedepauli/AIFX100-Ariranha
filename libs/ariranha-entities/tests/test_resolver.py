"""Testes para entity resolution."""

from ariranha_entities.matchers import match_cnpj, match_fuzzy_nome, similaridade_empresa
from ariranha_entities.resolver import resolver_empresa, resolver_pessoa


class TestMatchCnpj:
    def test_cnpjs_iguais(self) -> None:
        assert match_cnpj("11222333000181", "11.222.333/0001-81") is True

    def test_cnpjs_diferentes(self) -> None:
        assert match_cnpj("11222333000181", "99888777000166") is False

    def test_cnpj_invalido(self) -> None:
        assert match_cnpj("123", "11222333000181") is False


class TestMatchFuzzyNome:
    def test_nomes_iguais(self) -> None:
        assert match_fuzzy_nome("Joao da Silva", "João da Silva") is True

    def test_nomes_diferentes(self) -> None:
        assert match_fuzzy_nome("Joao da Silva", "Maria dos Santos") is False

    def test_nomes_similares(self) -> None:
        assert match_fuzzy_nome("Jose Antonio Silva", "José Antônio da Silva") is True


class TestSimilaridadeEmpresa:
    def test_mesma_empresa_ltda_vs_sem(self) -> None:
        score = similaridade_empresa("Construtora Alpha Ltda", "CONSTRUTORA ALPHA")
        assert score > 0.9

    def test_empresas_diferentes(self) -> None:
        score = similaridade_empresa("Construtora Alpha", "Distribuidora Beta")
        assert score < 0.6


class TestResolverEmpresa:
    def test_match_por_cnpj_exato(self) -> None:
        result = resolver_empresa(
            "11222333000181", "Alpha Ltda",
            "11.222.333/0001-81", "ALPHA",
        )
        assert result.matched is True
        assert result.metodo == "cnpj_exato"
        assert result.score == 1.0

    def test_cnpj_diferente(self) -> None:
        result = resolver_empresa(
            "11222333000181", "Alpha",
            "99888777000166", "Alpha",
        )
        assert result.matched is False
        assert result.metodo == "cnpj_exato"

    def test_sem_cnpj_usa_fuzzy(self) -> None:
        result = resolver_empresa(
            None, "Construtora Alpha Ltda",
            None, "CONSTRUTORA ALPHA",
        )
        assert result.matched is True
        assert result.metodo == "fuzzy_razao_social"


class TestResolverPessoa:
    def test_nomes_similares(self) -> None:
        result = resolver_pessoa("João da Silva Neto", "Joao Silva Neto")
        assert result.matched is True
        assert result.metodo == "fuzzy_nome"

    def test_nomes_diferentes(self) -> None:
        result = resolver_pessoa("João da Silva", "Maria Santos")
        assert result.matched is False
