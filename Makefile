.PHONY: help setup build up down up-api up-all lint format typecheck test test-cov migrate seed neo4j-schema ci shell logs clean

# Container de dev para executar comandos Python
DEV_RUN = docker compose run --rm --no-deps dev

help:  ## Mostra esta ajuda
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ---- SETUP ----
setup:  ## Configura ambiente de desenvolvimento do zero
	@echo "Configurando Ariranha..."
	cp -n .env.example .env || true
	$(MAKE) build
	$(MAKE) up
	@echo "Ambiente pronto. Execute 'make seed' para dados de exemplo."

build:  ## Constroi todas as imagens Docker
	docker compose --profile app --profile dev build

up:  ## Sobe infraestrutura (Neo4j, Postgres, OpenSearch, Redis, MinIO)
	docker compose up -d neo4j postgres opensearch redis minio
	@echo "Aguardando servicos ficarem saudaveis..."

down:  ## Para todos os containers
	docker compose --profile app --profile dev down

up-api:  ## Sobe infraestrutura + API
	$(MAKE) up
	docker compose --profile app up -d api

up-all:  ## Sobe todos os servicos
	docker compose --profile app --profile dev up -d

logs:  ## Mostra logs de todos os containers
	docker compose logs -f

# ---- QUALIDADE (executam dentro do container) ----
lint:  ## Executa linter em todo o codigo Python
	$(DEV_RUN) uv run ruff check libs/ modules/

format:  ## Formata todo o codigo Python
	$(DEV_RUN) uv run ruff format libs/ modules/
	$(DEV_RUN) uv run ruff check --fix libs/ modules/

typecheck:  ## Executa verificacao de tipos
	$(DEV_RUN) uv run mypy libs/ modules/

test:  ## Executa todos os testes
	$(DEV_RUN) uv run pytest -x --tb=short

test-cov:  ## Testes com cobertura
	$(DEV_RUN) uv run pytest --cov=libs --cov=modules --cov-report=html

# ---- BANCO DE DADOS ----
migrate:  ## Aplica migracoes do PostgreSQL
	$(DEV_RUN) uv run alembic upgrade head

seed:  ## Popula bancos com dados de exemplo para desenvolvimento
	$(DEV_RUN) uv run python scripts/seed-neo4j.py
	$(DEV_RUN) uv run python scripts/seed-postgres.py
	@echo "Dados de exemplo carregados."

neo4j-schema:  ## Aplica constraints e indices no Neo4j
	$(DEV_RUN) uv run python scripts/apply-neo4j-schema.py

# ---- CI ----
ci:  ## Executa pipeline completo de CI (lint + typecheck + test)
	$(MAKE) lint
	$(MAKE) typecheck
	$(MAKE) test

# ---- LIMPEZA ----
clean:  ## Remove arquivos temporarios e caches locais
	rm -rf .venv .pytest_cache .ruff_cache .mypy_cache htmlcov .coverage
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "Limpeza concluida."

# ---- SHELL ----
shell:  ## Abre shell interativo no container de dev
	docker compose run --rm dev bash
