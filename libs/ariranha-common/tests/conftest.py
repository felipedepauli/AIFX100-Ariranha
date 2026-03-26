"""Fixtures compartilhadas para testes do ariranha-common."""

import pytest
from cryptography.fernet import Fernet

CNPJ_VALIDO = "11222333000181"
CNPJ_FORMATADO = "11.222.333/0001-81"
CNPJ_INVALIDO = "00000000000000"
CNPJ_DIGITO_ERRADO = "11222333000182"

CPF_VALIDO = "52998224725"
CPF_FORMATADO = "529.982.247-25"
CPF_INVALIDO = "00000000000"

SALT_TESTE = "salt-de-teste-para-hash"


@pytest.fixture
def fernet_key() -> str:
    """Gera chave Fernet para testes."""
    return Fernet.generate_key().decode()


@pytest.fixture
def salt() -> str:
    """Salt fixo para testes."""
    return SALT_TESTE
