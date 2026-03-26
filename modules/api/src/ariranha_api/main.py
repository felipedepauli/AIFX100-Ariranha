"""FastAPI application do Ariranha."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI

from ariranha_common.config import settings

app = FastAPI(
    title="Ariranha API",
    description="Sistema Nacional de Monitoramento Anticorrupcao",
    version="0.1.0",
)


@app.get("/health")
async def health_check() -> dict[str, Any]:
    """Verifica status da API e servicos dependentes."""
    return {
        "status": "ok",
        "version": "0.1.0",
        "environment": settings.env,
    }


@app.get("/api/v1/alertas")
async def listar_alertas() -> dict[str, Any]:
    """Lista alertas (placeholder)."""
    return {
        "alertas": [],
        "total": 0,
        "mensagem": "Endpoint placeholder — implementacao na Fase 1",
    }
