"""Cliente OpenSearch com retry."""

from __future__ import annotations

from typing import Any

import structlog
from opensearchpy import AsyncOpenSearch

from ariranha_common.config import settings
from ariranha_common.exceptions import AriranhaConexaoError

logger = structlog.get_logger(__name__)


class OpenSearchClient:
    """Wrapper async para OpenSearch com retry."""

    def __init__(self, uri: str | None = None) -> None:
        self._uri = uri or settings.opensearch_uri
        self._client: AsyncOpenSearch | None = None

    async def connect(self) -> None:
        """Cria cliente OpenSearch."""
        self._client = AsyncOpenSearch(
            hosts=[self._uri],
            use_ssl=False,
            verify_certs=False,
            timeout=30,
            max_retries=3,
            retry_on_timeout=True,
        )
        logger.info("opensearch_conectado", uri=self._uri)

    async def close(self) -> None:
        """Fecha cliente."""
        if self._client:
            await self._client.close()
            self._client = None
            logger.info("opensearch_desconectado")

    @property
    def client(self) -> AsyncOpenSearch:
        """Retorna cliente, levantando erro se nao conectado."""
        if self._client is None:
            raise AriranhaConexaoError("OpenSearch nao conectado. Chame connect() primeiro.")
        return self._client

    async def index_document(
        self,
        index: str,
        document: dict[str, Any],
        doc_id: str | None = None,
    ) -> dict[str, Any]:
        """Indexa um documento."""
        result: dict[str, Any] = await self.client.index(
            index=index,
            body=document,
            id=doc_id,
        )
        return result

    async def search(
        self,
        index: str,
        query: dict[str, Any],
        size: int = 10,
    ) -> dict[str, Any]:
        """Busca documentos."""
        result: dict[str, Any] = await self.client.search(
            index=index,
            body={"query": query, "size": size},
        )
        return result

    async def health_check(self) -> bool:
        """Verifica se o OpenSearch esta acessivel."""
        try:
            info: dict[str, Any] = await self.client.info()
            return "version" in info
        except Exception:
            return False

    async def __aenter__(self) -> OpenSearchClient:
        await self.connect()
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.close()
