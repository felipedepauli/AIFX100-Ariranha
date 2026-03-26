"""Utilidades para CPF: hash, encrypt, mask e validacao.

REGRAS DE SEGURANCA (LGPD):
- cpf_hash() → SHA-256 + salt → para PostgreSQL, OpenSearch (busca, dedup)
- cpf_encrypt() → AES-256/Fernet → para Neo4j (acesso auditor autenticado)
- cpf_mask() → ***456.789-** → para interface publica, logs
- NUNCA armazene ou logue CPF em texto claro.
"""

from __future__ import annotations

import hashlib
import re

from cryptography.fernet import Fernet

from ariranha_common.exceptions import AriranhaCPFInvalidoError


def limpar_cpf(cpf: str) -> str:
    """Remove pontuacao e mascaramento de um CPF.

    Args:
        cpf: CPF com ou sem pontuacao, possivelmente com mascaramento parcial.

    Returns:
        String com 11 digitos.

    Raises:
        AriranhaCPFInvalidoError: Se o resultado nao tiver 11 digitos.
    """
    limpo = re.sub(r"[.\-*]", "", cpf.strip())
    if not re.fullmatch(r"\d{11}", limpo):
        raise AriranhaCPFInvalidoError(cpf)
    return limpo


def validar_cpf(cpf: str) -> bool:
    """Valida CPF incluindo digitos verificadores.

    Args:
        cpf: CPF com ou sem pontuacao.

    Returns:
        True se o CPF e valido.
    """
    try:
        limpo = limpar_cpf(cpf)
    except AriranhaCPFInvalidoError:
        return False

    if len(set(limpo)) == 1:
        return False

    for i in range(9, 11):
        soma = sum(int(limpo[j]) * ((i + 1) - j) for j in range(i))
        resto = soma % 11
        digito = 0 if resto < 2 else 11 - resto
        if int(limpo[i]) != digito:
            return False
    return True


def cpf_hash(cpf: str, salt: str) -> str:
    """Gera hash irreversivel de CPF para busca e deduplicacao.

    Args:
        cpf: CPF em qualquer formato.
        salt: Salt fixo do ambiente (ARIRANHA_CPF_SALT).

    Returns:
        Hash SHA-256 hexadecimal.
    """
    limpo = limpar_cpf(cpf)
    return hashlib.sha256(salt.encode() + limpo.encode()).hexdigest()


def cpf_encrypt(cpf: str, fernet_key: str) -> str:
    """Encripta CPF de forma reversivel para armazenamento no Neo4j.

    Args:
        cpf: CPF em qualquer formato.
        fernet_key: Chave Fernet do ambiente (ARIRANHA_FERNET_KEY).

    Returns:
        CPF encriptado (Fernet token).
    """
    limpo = limpar_cpf(cpf)
    f = Fernet(fernet_key.encode())
    return f.encrypt(limpo.encode()).decode()


def cpf_decrypt(cpf_encrypted: str, fernet_key: str) -> str:
    """Descriptografa CPF. Requer role 'auditor'. Toda chamada deve ser logada.

    Args:
        cpf_encrypted: Token Fernet do CPF encriptado.
        fernet_key: Chave Fernet do ambiente.

    Returns:
        CPF em 11 digitos sem pontuacao.
    """
    f = Fernet(fernet_key.encode())
    return f.decrypt(cpf_encrypted.encode()).decode()


def cpf_mask(cpf: str) -> str:
    """Mascara CPF para exibicao publica: ***456.789-**.

    Args:
        cpf: CPF em qualquer formato.

    Returns:
        CPF mascarado.
    """
    limpo = limpar_cpf(cpf)
    return f"***{limpo[3:6]}.{limpo[6:9]}-**"
