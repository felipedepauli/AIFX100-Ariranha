"""Cliente PostgreSQL async com SQLAlchemy."""

from __future__ import annotations

import structlog
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from ariranha_common.config import settings
from ariranha_common.exceptions import AriranhaConexaoError

logger = structlog.get_logger(__name__)


class PostgresClient:
    """Wrapper async para PostgreSQL com SQLAlchemy."""

    def __init__(self, uri: str | None = None) -> None:
        self._uri = uri or settings.postgres_uri
        self._engine: AsyncEngine | None = None
        self._session_factory: sessionmaker | None = None  # type: ignore[type-arg]

    async def connect(self) -> None:
        """Cria engine e session factory."""
        self._engine = create_async_engine(
            self._uri,
            echo=settings.debug,
            pool_size=5,
            max_overflow=10,
        )
        self._session_factory = sessionmaker(
            self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )
        logger.info("postgres_conectado", uri=self._uri.split("@")[-1])

    async def close(self) -> None:
        """Fecha engine."""
        if self._engine:
            await self._engine.dispose()
            self._engine = None
            logger.info("postgres_desconectado")

    @property
    def engine(self) -> AsyncEngine:
        """Retorna engine, levantando erro se nao conectado."""
        if self._engine is None:
            raise AriranhaConexaoError("PostgreSQL nao conectado. Chame connect() primeiro.")
        return self._engine

    def session(self) -> AsyncSession:
        """Cria uma nova sessao async."""
        if self._session_factory is None:
            raise AriranhaConexaoError("PostgreSQL nao conectado. Chame connect() primeiro.")
        return self._session_factory()

    async def health_check(self) -> bool:
        """Verifica se o PostgreSQL esta acessivel."""
        try:
            async with self.engine.connect() as conn:
                await conn.execute(
                    __import__("sqlalchemy").text("SELECT 1")
                )
            return True
        except Exception:
            return False

    async def __aenter__(self) -> PostgresClient:
        await self.connect()
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.close()
