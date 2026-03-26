"""Aplica constraints e indices no Neo4j.

Uso: uv run python scripts/apply-neo4j-schema.py
"""

from __future__ import annotations

import asyncio

import structlog

from ariranha_common.logging import configurar_logging
from ariranha_db.neo4j_client import Neo4jClient

logger = structlog.get_logger(__name__)

CONSTRAINTS = [
    "CREATE CONSTRAINT empresa_cnpj IF NOT EXISTS FOR (e:Empresa) REQUIRE e.cnpj IS UNIQUE",
    "CREATE CONSTRAINT pessoa_id IF NOT EXISTS FOR (p:Pessoa) REQUIRE p.id_pessoa IS UNIQUE",
    "CREATE CONSTRAINT contrato_id IF NOT EXISTS FOR (c:Contrato) REQUIRE c.id_contrato IS UNIQUE",
    "CREATE CONSTRAINT licitacao_id IF NOT EXISTS FOR (l:Licitacao) REQUIRE l.id_licitacao IS UNIQUE",
    "CREATE CONSTRAINT orgao_codigo IF NOT EXISTS FOR (o:OrgaoPublico) REQUIRE o.codigo IS UNIQUE",
    "CREATE CONSTRAINT candidato_id IF NOT EXISTS FOR (ca:Candidato) REQUIRE ca.id_tse IS UNIQUE",
    "CREATE CONSTRAINT sancao_id IF NOT EXISTS FOR (s:Sancao) REQUIRE s.id_sancao IS UNIQUE",
    "CREATE CONSTRAINT obra_id IF NOT EXISTS FOR (ob:Obra) REQUIRE ob.id_obra IS UNIQUE",
    "CREATE CONSTRAINT alerta_id IF NOT EXISTS FOR (al:Alerta) REQUIRE al.id_alerta IS UNIQUE",
]

INDEXES = [
    "CREATE INDEX empresa_razao IF NOT EXISTS FOR (e:Empresa) ON (e.razao_social)",
    "CREATE INDEX empresa_municipio IF NOT EXISTS FOR (e:Empresa) ON (e.municipio_ibge)",
    "CREATE INDEX empresa_uf IF NOT EXISTS FOR (e:Empresa) ON (e.uf)",
    "CREATE INDEX empresa_cnae IF NOT EXISTS FOR (e:Empresa) ON (e.cnae_principal)",
    "CREATE INDEX pessoa_nome IF NOT EXISTS FOR (p:Pessoa) ON (p.nome_normalizado)",
    "CREATE INDEX contrato_municipio IF NOT EXISTS FOR (c:Contrato) ON (c.municipio_ibge)",
    "CREATE INDEX alerta_score IF NOT EXISTS FOR (al:Alerta) ON (al.score)",
    "CREATE INDEX alerta_municipio IF NOT EXISTS FOR (al:Alerta) ON (al.municipio_ibge)",
]


async def main() -> None:
    configurar_logging()

    async with Neo4jClient() as neo4j:
        logger.info("aplicando_schema_neo4j")

        for stmt in CONSTRAINTS:
            await neo4j.execute_query(stmt)
            logger.info("constraint_criada", stmt=stmt[:60])

        for stmt in INDEXES:
            await neo4j.execute_query(stmt)
            logger.info("indice_criado", stmt=stmt[:60])

        logger.info("schema_neo4j_aplicado", constraints=len(CONSTRAINTS), indices=len(INDEXES))


if __name__ == "__main__":
    asyncio.run(main())
