"""Testes para ariranha_common.utils.cpf."""

import pytest
from conftest import CPF_FORMATADO, CPF_INVALIDO, CPF_VALIDO

from ariranha_common.exceptions import AriranhaCPFInvalidoError
from ariranha_common.utils.cpf import (
    cpf_decrypt,
    cpf_encrypt,
    cpf_hash,
    cpf_mask,
    limpar_cpf,
    validar_cpf,
)


class TestLimparCpf:
    def test_limpar_cpf_sem_pontuacao(self) -> None:
        assert limpar_cpf(CPF_VALIDO) == CPF_VALIDO

    def test_limpar_cpf_com_pontuacao(self) -> None:
        assert limpar_cpf(CPF_FORMATADO) == CPF_VALIDO

    def test_limpar_cpf_curto_levanta_erro(self) -> None:
        with pytest.raises(AriranhaCPFInvalidoError):
            limpar_cpf("123")


class TestValidarCpf:
    def test_cpf_valido(self) -> None:
        assert validar_cpf(CPF_VALIDO) is True

    def test_cpf_formatado_valido(self) -> None:
        assert validar_cpf(CPF_FORMATADO) is True

    def test_cpf_todos_iguais(self) -> None:
        assert validar_cpf(CPF_INVALIDO) is False

    def test_cpf_curto(self) -> None:
        assert validar_cpf("123") is False


class TestCpfHash:
    def test_hash_determinista(self, salt: str) -> None:
        h1 = cpf_hash(CPF_VALIDO, salt)
        h2 = cpf_hash(CPF_VALIDO, salt)
        assert h1 == h2

    def test_hash_com_e_sem_pontuacao_retorna_mesmo(self, salt: str) -> None:
        h1 = cpf_hash(CPF_VALIDO, salt)
        h2 = cpf_hash(CPF_FORMATADO, salt)
        assert h1 == h2

    def test_hash_diferente_com_salt_diferente(self) -> None:
        h1 = cpf_hash(CPF_VALIDO, "salt1")
        h2 = cpf_hash(CPF_VALIDO, "salt2")
        assert h1 != h2


class TestCpfEncryptDecrypt:
    def test_encrypt_decrypt_roundtrip(self, fernet_key: str) -> None:
        encrypted = cpf_encrypt(CPF_VALIDO, fernet_key)
        decrypted = cpf_decrypt(encrypted, fernet_key)
        assert decrypted == CPF_VALIDO

    def test_encrypted_diferente_do_original(self, fernet_key: str) -> None:
        encrypted = cpf_encrypt(CPF_VALIDO, fernet_key)
        assert encrypted != CPF_VALIDO


class TestCpfMask:
    def test_mask_formato_correto(self) -> None:
        assert cpf_mask(CPF_VALIDO) == "***982.247-**"

    def test_mask_com_pontuacao(self) -> None:
        assert cpf_mask(CPF_FORMATADO) == "***982.247-**"
