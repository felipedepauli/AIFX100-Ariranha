"""Configuracao de logging estruturado com structlog.

Uso:
    import structlog
    logger = structlog.get_logger(__name__)
    logger.info("contrato_extraido", cnpj=cnpj, valor=valor)
"""

from __future__ import annotations

import structlog


def configurar_logging(nivel: str = "INFO", json_output: bool = False) -> None:
    """Configura structlog para todo o sistema.

    Args:
        nivel: Nivel minimo de log (DEBUG, INFO, WARNING, ERROR).
        json_output: Se True, output em JSON (para producao). Se False, output colorido.
    """
    processadores: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.UnicodeDecoder(),
    ]

    if json_output:
        processadores.append(structlog.processors.JSONRenderer())
    else:
        processadores.append(structlog.dev.ConsoleRenderer())

    structlog.configure(
        processors=processadores,
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )
