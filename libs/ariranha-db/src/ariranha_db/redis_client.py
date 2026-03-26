"""Cliente Redis com retry."""

from __future__ import annotations

import structlog
from redis.asyncio import Redis

from ariranha_common.config import settings
from ariranha_common.exceptions import AriranhaConexaoError

logger = structlog.get_logger(__name__)


class RedisClient:
    """Wrapper async para Redis."""

    def __init__(self, uri: str | None = None) -> None:
        self._uri = uri or settings.redis_uri
        self._client: Redis | None = None  # type: ignore[type-arg]

    async def connect(self) -> None:
        """Cria cliente Redis."""
        self._client = Redis.from_url(
            self._uri,
            decode_responses=True,
            retry_on_timeout=True,
        )
        logger.info("redis_conectado", uri=self._uri)

    async def close(self) -> None:
        """Fecha cliente."""
        if self._client:
            await self._client.aclose()
            self._client = None
            logger.info("redis_desconectado")

    @property
    def client(self) -> Redis:  # type: ignore[type-arg]
        """Retorna cliente, levantando erro se nao conectado."""
        if self._client is None:
            raise AriranhaConexaoError("Redis nao conectado. Chame connect() primeiro.")
        return self._client

    async def health_check(self) -> bool:
        """Verifica se o Redis esta acessivel."""
        try:
            return await self.client.ping()
        except Exception:
            return False

    async def __aenter__(self) -> RedisClient:
        await self.connect()
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.close()
