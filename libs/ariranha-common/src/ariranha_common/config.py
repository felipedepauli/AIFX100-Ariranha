"""Configuracao centralizada do Ariranha.

Todo modulo importa: from ariranha_common.config import settings
"""

from __future__ import annotations

from pydantic_settings import BaseSettings


class AriranhaSettings(BaseSettings):
    """Configuracao carregada de variaveis de ambiente com prefixo ARIRANHA_."""

    model_config = {"env_prefix": "ARIRANHA_"}

    # Ambiente
    env: str = "development"
    debug: bool = False
    log_level: str = "INFO"

    # Neo4j
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "changeme"  # noqa: S105
    neo4j_database: str = "neo4j"

    # PostgreSQL
    postgres_uri: str = "postgresql+asyncpg://ariranha:changeme@localhost:5432/ariranha_ops"

    # OpenSearch
    opensearch_uri: str = "http://localhost:9200"

    # Redis
    redis_uri: str = "redis://localhost:6379/0"

    # APIs externas
    transparencia_api_key: str = ""
    openai_api_key: str = ""
    openai_model: str = "gpt-5-nano"

    # Seguranca
    cpf_salt: str = "CONFIGURE-ME"
    fernet_key: str = "CONFIGURE-ME"

    # S3
    s3_bucket: str = "ariranha-data-lake"
    s3_endpoint: str | None = None
    s3_access_key: str = ""
    s3_secret_key: str = ""

    @property
    def is_production(self) -> bool:
        """Retorna True se o ambiente e producao."""
        return self.env == "production"


settings = AriranhaSettings()
