"""Popula Neo4j com dados ficticios para desenvolvimento.

Uso: uv run python scripts/seed-neo4j.py
"""

from __future__ import annotations

import asyncio

import structlog

from ariranha_common.logging import configurar_logging
from ariranha_db.neo4j_client import Neo4jClient

logger = structlog.get_logger(__name__)

EMPRESAS = [
    {"cnpj": "11222333000181", "razao": "CONSTRUTORA ALPHA LTDA", "cnae": "4120400", "uf": "PR", "mun": "4106902", "capital": 500000},
    {"cnpj": "22333444000192", "razao": "DISTRIBUIDORA BETA ME", "cnae": "4649408", "uf": "PR", "mun": "4106902", "capital": 50000},
    {"cnpj": "33444555000103", "razao": "SERVICOS GAMMA EIRELI", "cnae": "8121400", "uf": "PR", "mun": "4106902", "capital": 100000},
    {"cnpj": "44555666000114", "razao": "TECNOLOGIA DELTA LTDA", "cnae": "6201501", "uf": "PR", "mun": "4106902", "capital": 200000},
    {"cnpj": "55666777000125", "razao": "ENGENHARIA EPSILON SA", "cnae": "7112000", "uf": "PR", "mun": "4106902", "capital": 1000000},
]

PESSOAS = [
    {"id": "hash_pessoa_001", "nome": "MARIA SILVA TESTE", "nome_norm": "MARIA SILVA TESTE"},
    {"id": "hash_pessoa_002", "nome": "JOSE SANTOS TESTE", "nome_norm": "JOSE SANTOS TESTE"},
    {"id": "hash_pessoa_003", "nome": "ANA OLIVEIRA TESTE", "nome_norm": "ANA OLIVEIRA TESTE"},
    {"id": "hash_pessoa_004", "nome": "CARLOS SOUZA TESTE", "nome_norm": "CARLOS SOUZA TESTE"},
    {"id": "hash_pessoa_005", "nome": "PEDRO COSTA TESTE", "nome_norm": "PEDRO COSTA TESTE"},
]

SOCIOS = [
    ("hash_pessoa_001", "11222333000181", "49"),  # Maria e socia-admin da Alpha
    ("hash_pessoa_002", "11222333000181", "22"),  # Jose e socio da Alpha
    ("hash_pessoa_002", "22333444000192", "49"),  # Jose e socio-admin da Beta (socio em comum!)
    ("hash_pessoa_003", "33444555000103", "49"),  # Ana e socia-admin da Gamma
    ("hash_pessoa_004", "44555666000114", "49"),  # Carlos e socio-admin da Delta
    ("hash_pessoa_005", "55666777000125", "49"),  # Pedro e socio-admin da Epsilon
    ("hash_pessoa_001", "55666777000125", "22"),  # Maria tambem e socia da Epsilon
]


async def main() -> None:
    configurar_logging()

    async with Neo4jClient() as neo4j:
        logger.info("seed_neo4j_iniciando")

        # Limpar dados existentes
        await neo4j.execute_query("MATCH (n) DETACH DELETE n")

        # Criar empresas
        for e in EMPRESAS:
            await neo4j.execute_query(
                """
                CREATE (e:Empresa {
                    cnpj: $cnpj, razao_social: $razao, cnae_principal: $cnae,
                    uf: $uf, municipio_ibge: $mun, capital_social: $capital,
                    situacao_cadastral: 'ATIVA', porte: 'DEMAIS',
                    fonte: 'seed', atualizado_em: datetime()
                })
                """,
                e,
            )

        # Criar pessoas
        for p in PESSOAS:
            await neo4j.execute_query(
                """
                CREATE (p:Pessoa {
                    id_pessoa: $id, nome: $nome, nome_normalizado: $nome_norm,
                    tipo: 'PF', fonte: 'seed', atualizado_em: datetime()
                })
                """,
                p,
            )

        # Criar relacoes SOCIO_DE
        for pessoa_id, cnpj, qual in SOCIOS:
            await neo4j.execute_query(
                """
                MATCH (p:Pessoa {id_pessoa: $pessoa_id})
                MATCH (e:Empresa {cnpj: $cnpj})
                CREATE (p)-[:SOCIO_DE {qualificacao: $qual, data_entrada: date('2020-01-15')}]->(e)
                """,
                {"pessoa_id": pessoa_id, "cnpj": cnpj, "qual": qual},
            )

        logger.info(
            "seed_neo4j_concluido",
            empresas=len(EMPRESAS),
            pessoas=len(PESSOAS),
            relacoes=len(SOCIOS),
        )


if __name__ == "__main__":
    asyncio.run(main())
