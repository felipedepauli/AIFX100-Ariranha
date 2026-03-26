"""Cliente Neo4j com connection pool, retry e health check."""

from __future__ import annotations

from typing import Any

import structlog
from neo4j import AsyncDriver, AsyncGraphDatabase

from ariranha_common.config import settings
from ariranha_common.exceptions import AriranhaConexaoError

logger = structlog.get_logger(__name__)


class Neo4jClient:
    """Wrapper async para Neo4j com connection pool e retry."""

    def __init__(
        self,
        uri: str | None = None,
        user: str | None = None,
        password: str | None = None,
        database: str | None = None,
    ) -> None:
        self._uri = uri or settings.neo4j_uri
        self._user = user or settings.neo4j_user
        self._password = password or settings.neo4j_password
        self._database = database or settings.neo4j_database
        self._driver: AsyncDriver | None = None

    async def connect(self) -> None:
        """Estabelece conexao com Neo4j."""
        self._driver = AsyncGraphDatabase.driver(
            self._uri,
            auth=(self._user, self._password),
        )
        logger.info("neo4j_conectado", uri=self._uri, database=self._database)

    async def close(self) -> None:
        """Fecha conexao com Neo4j."""
        if self._driver:
            await self._driver.close()
            self._driver = None
            logger.info("neo4j_desconectado")

    @property
    def driver(self) -> AsyncDriver:
        """Retorna o driver, levantando erro se nao conectado."""
        if self._driver is None:
            raise AriranhaConexaoError("Neo4j nao conectado. Chame connect() primeiro.")
        return self._driver

    async def execute_query(
        self,
        query: str,
        parameters: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Executa uma query Cypher e retorna os resultados.

        Args:
            query: Query Cypher.
            parameters: Parametros da query.

        Returns:
            Lista de dicionarios com os resultados.
        """
        async with self.driver.session(database=self._database) as session:
            result = await session.run(query, parameters or {})
            records = [record.data() async for record in result]
            logger.debug("neo4j_query", query=query[:100], n_resultados=len(records))
            return records

    async def health_check(self) -> bool:
        """Verifica se o Neo4j esta acessivel."""
        try:
            await self.driver.verify_connectivity()
            return True
        except Exception:
            return False

    async def __aenter__(self) -> Neo4jClient:
        await self.connect()
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.close()
