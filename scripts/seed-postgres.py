"""Popula PostgreSQL com schema e dados ficticios para desenvolvimento.

Uso: uv run python scripts/seed-postgres.py
"""

from __future__ import annotations

import asyncio

import structlog
from sqlalchemy import text

from ariranha_common.logging import configurar_logging
from ariranha_db.postgres_client import PostgresClient

logger = structlog.get_logger(__name__)

SCHEMA_SQL = """
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

DO $$ BEGIN
    CREATE TYPE tipo_alerta AS ENUM (
        'empresa_ceis', 'empresa_recem_criada', 'socio_servidor',
        'sobrepreco', 'fracionamento', 'endereco_residencial',
        'zero_funcionarios', 'conflito_interesse', 'conluio_licitacao',
        'obra_nao_detectada', 'cadeia_proprietaria_profunda',
        'propriedade_circular', 'outro'
    );
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

DO $$ BEGIN
    CREATE TYPE status_alerta AS ENUM (
        'novo', 'em_analise', 'confirmado', 'descartado', 'arquivado'
    );
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

CREATE TABLE IF NOT EXISTS alerta (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tipo            tipo_alerta NOT NULL,
    score           SMALLINT NOT NULL CHECK (score BETWEEN 0 AND 100),
    titulo          TEXT NOT NULL,
    descricao       TEXT NOT NULL,
    evidencias      JSONB NOT NULL DEFAULT '[]',
    entidades_cnpj  TEXT[] DEFAULT '{}',
    municipio_ibge  CHAR(7),
    uf              CHAR(2),
    fonte_modulo    TEXT NOT NULL,
    status          status_alerta NOT NULL DEFAULT 'novo',
    criado_em       TIMESTAMPTZ NOT NULL DEFAULT now(),
    atualizado_em   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_alerta_municipio ON alerta(municipio_ibge);
CREATE INDEX IF NOT EXISTS idx_alerta_score ON alerta(score DESC);
CREATE INDEX IF NOT EXISTS idx_alerta_status ON alerta(status);

CREATE TABLE IF NOT EXISTS diario_processado (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    municipio_ibge  CHAR(7) NOT NULL,
    data_publicacao DATE NOT NULL,
    url_original    TEXT NOT NULL,
    hash_conteudo   CHAR(64) NOT NULL,
    status          TEXT NOT NULL DEFAULT 'pendente',
    atos_extraidos  INTEGER DEFAULT 0,
    alertas_gerados INTEGER DEFAULT 0,
    erro            TEXT,
    iniciado_em     TIMESTAMPTZ,
    finalizado_em   TIMESTAMPTZ,
    criado_em       TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(municipio_ibge, data_publicacao, hash_conteudo)
);

CREATE TABLE IF NOT EXISTS log_auditoria (
    id              BIGSERIAL PRIMARY KEY,
    usuario_id      UUID,
    acao            TEXT NOT NULL,
    recurso         TEXT NOT NULL,
    ip_address      INET,
    user_agent      TEXT,
    detalhes        JSONB,
    criado_em       TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS municipio_monitorado (
    ibge_code       CHAR(7) PRIMARY KEY,
    nome            TEXT NOT NULL,
    uf              CHAR(2) NOT NULL,
    populacao       INTEGER,
    spider_status   TEXT DEFAULT 'desativado',
    spider_id       TEXT,
    ultima_coleta   TIMESTAMPTZ,
    total_diarios   INTEGER DEFAULT 0,
    ativado_em      TIMESTAMPTZ,
    criado_em       TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""

SEED_ALERTAS = """
INSERT INTO alerta (tipo, score, titulo, descricao, municipio_ibge, uf, fonte_modulo, entidades_cnpj) VALUES
('empresa_ceis', 95, 'Empresa sancionada contratada', 'A empresa CONSTRUTORA ALPHA LTDA (CNPJ 11.222.333/0001-81) consta no CEIS.', '4106902', 'PR', 'seed', '{11222333000181}'),
('empresa_recem_criada', 72, 'Empresa recem-criada contratada', 'A empresa DISTRIBUIDORA BETA ME foi criada ha menos de 6 meses.', '4106902', 'PR', 'seed', '{22333444000192}'),
('fracionamento', 68, 'Possivel fracionamento de compras', 'Multiplas dispensas de licitacao para a mesma empresa no mesmo mes.', '4106902', 'PR', 'seed', '{33444555000103}')
ON CONFLICT DO NOTHING;
"""

SEED_MUNICIPIO = """
INSERT INTO municipio_monitorado (ibge_code, nome, uf, populacao, spider_status) VALUES
('4106902', 'Curitiba', 'PR', 1963726, 'desativado')
ON CONFLICT DO NOTHING;
"""


async def main() -> None:
    configurar_logging()

    async with PostgresClient() as pg:
        logger.info("seed_postgres_iniciando")

        async with pg.engine.begin() as conn:
            # Aplicar schema
            for stmt in SCHEMA_SQL.split(";"):
                stmt = stmt.strip()
                if stmt:
                    await conn.execute(text(stmt))
            logger.info("schema_postgres_aplicado")

            # Inserir dados de seed
            await conn.execute(text(SEED_ALERTAS))
            await conn.execute(text(SEED_MUNICIPIO))
            logger.info("seed_postgres_concluido")


if __name__ == "__main__":
    asyncio.run(main())
