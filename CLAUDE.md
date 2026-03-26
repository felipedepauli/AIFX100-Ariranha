# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

**ANTES DE QUALQUER TAREFA: leia `ARCHITECTURE_RULES.md` na raiz do repositório.** Ele contém todas as decisões arquiteturais, padrões de código, schemas de banco, regras de segurança/LGPD e convenções de domínio que devem ser seguidas em toda interação.

## Project overview

Ariranha is a national anti-corruption monitoring system for Brazil. It combines four subsystems — NLP on official gazettes (Sistema 1), a national procurement knowledge graph (Sistema 2), satellite verification of public works (Sistema 3), and beneficial ownership analysis (Sistema 7) — to detect anomalies in public spending across all 5,570 Brazilian municipalities.

The project is in its planning/pre-code phase. The planning documents are in Portuguese. The codebase will be developed in six incremental phases (Fase 0–6) over 24 months.

**All documentation is in Portuguese. Code identifiers (variables, functions, classes) use Portuguese domain terms. Comments and docstrings should also be in Portuguese when describing domain-specific concepts.**

## Development phases

The current focus is **Fase 0 (Alicerce)** — shared infrastructure, CI/CD, database schemas, code standards, and shared libraries. No data processing happens in Fase 0; the goal is to have everything ready to receive data.

## Build and development commands

Everything runs inside Docker containers. No local Python installation required. uv manages dependencies inside containers.

```bash
make setup          # Full setup from scratch (copies .env, builds images, starts infra)
make build          # Build all Docker images
make up             # Start infrastructure (Neo4j, Postgres, OpenSearch, Redis, MinIO)
make up-api         # Start infra + API service
make up-all         # Start everything (infra + all app services)
make down           # Stop all containers
make lint           # Run ruff linter (inside container)
make format         # Format code with ruff (inside container)
make typecheck      # Run mypy strict (inside container)
make test           # Run pytest (inside container, with infra)
make test-cov       # Tests with coverage report
make ci             # Full CI pipeline: lint + typecheck + test
make migrate        # Apply PostgreSQL migrations via Alembic
make seed           # Load example data into Neo4j + PostgreSQL
make neo4j-schema   # Apply Neo4j constraints and indices
make download-cnpj  # Download CNPJ data from Receita Federal
make download-ceis  # Download CEIS/CNEP sanctions data
make shell          # Open interactive bash in dev container
make logs           # Tail logs from all containers
```

Local dev stack runs via `docker compose up -d` (docker-compose.yml at project root). Infrastructure services: Neo4j (7474/7687), PostgreSQL+PostGIS (5432), OpenSearch (9200), Redis (6379), MinIO (9000/9001). Application services use Docker profiles (`ingestors`, `nlp`, `graph`, `frontend`).

## Architecture

### Five horizontal layers

1. **Ingestao (ingestion)** — Scrapy spiders, bulk downloads, API clients, orchestrated by Apache Airflow. All raw data lands in the Data Lake (S3/MinIO).
2. **Processamento (processing)** — NLP pipeline (Tika + regex + BERTimbau + LLM), ETL for tabular data, CV pipeline for satellite images, entity resolution (Senzing/dedupe).
3. **Inteligencia (detection)** — Deterministic rules (Benford's Law, CEIS checks), supervised ML (XGBoost/LightGBM risk scoring, shell company detection), graph analytics (Louvain/Leiden communities, PageRank, GNNs via GAT/GraphSAGE).
4. **Conhecimento (persistence)** — Neo4j (entity graph), PostgreSQL (operational metadata, alerts, audit logs), OpenSearch (full-text search on gazettes).
5. **Apresentacao (presentation)** — FastAPI backend, Next.js dashboard for auditors, public citizen app, Telegram/email alerts.

### Monorepo structure

```
ariranha/
├── libs/                          # Shared libraries (all modules depend on these)
│   ├── ariranha-common/           # Types, constants, exceptions, config, utils (cnpj, text, date, money)
│   ├── ariranha-db/               # DB client wrappers (Neo4j, PostgreSQL, OpenSearch, Redis)
│   └── ariranha-entities/         # Entity resolution (normalizers, matchers, resolver)
├── modules/                       # Independent processing modules
│   ├── ingestor-diarios/          # Scrapy spiders for official gazettes
│   ├── ingestor-cnpj/             # CNPJ data parser (Receita Federal)
│   ├── ingestor-compras/          # ComprasGov procurement data
│   ├── ingestor-tse/              # Electoral/campaign donation data
│   ├── ingestor-satelite/         # Sentinel-2 satellite images
│   ├── nlp-pipeline/              # NLP extraction (regex + BERTimbau + LLM)
│   ├── graph-builder/             # Neo4j graph construction
│   ├── graph-analytics/           # GNNs, community detection, centrality
│   ├── cv-pipeline/               # Satellite change detection (BIT model)
│   ├── alert-service/             # Alert generation engine
│   └── api/                       # FastAPI public API
├── frontend/
│   ├── dashboard/                 # Next.js auditor interface
│   └── public-app/                # Next.js citizen interface
├── infra/                         # Terraform, Docker, Kubernetes configs
├── scripts/                       # Setup, seed, and data download scripts
└── docs/                          # ADRs, API specs, schemas, runbooks
```

**Module communication rule:** Modules NEVER import each other directly. Inter-module communication uses shared databases, Redis Streams message queues, or HTTP APIs.

## Tech stack

- **Python 3.12+** (primary), **TypeScript** (frontend)
- **Runtime:** All Python environments run in Docker containers
- **Package manager:** uv (inside containers)
- **LLM:** OpenAI GPT-5 Nano (via API)
- **Linter/formatter:** ruff (line-length=100, see ruff.toml for full config)
- **Type checker:** mypy (strict mode)
- **Tests:** pytest, testcontainers for integration tests (mock external APIs, never mock databases)
- **Logging:** structlog (structured logging, never `print()`)
- **Config:** pydantic-settings, all via env vars with `ARIRANHA_` prefix
- **Frontend:** Next.js 14+ (App Router), Tailwind CSS, shadcn/ui, Zustand/TanStack Query
- **Graph DB:** Neo4j with Graph Data Science library
- **Search:** OpenSearch with Brazilian analyzer
- **Relational DB:** PostgreSQL 16 + PostGIS
- **Queue:** Redis Streams
- **Object storage:** S3 / MinIO
- **Orchestration:** Apache Airflow
- **CI/CD:** GitHub Actions
- **Infra:** Docker Compose (local) → AWS ECS/EKS (production). All services containerized.
- **Monitoring:** Grafana + Prometheus

## Code conventions

### Python

- Import order: stdlib, third-party, internal libs (`ariranha_common`, `ariranha_db`, `ariranha_entities`), local module
- All public functions require type hints and Google-style docstrings
- Data models: Pydantic (frozen by default); simple logic: dataclass
- Custom exceptions from `ariranha_common.exceptions` (never bare `raise Exception`)
- Config always via `from ariranha_common.config import settings`
- Errors: never log CPF in clear text

### Naming

| Context | Convention | Example |
|---|---|---|
| Python files | snake_case | `graph_builder.py` |
| TypeScript files | kebab-case | `alert-card.tsx` |
| Python classes | PascalCase | `ContratoExtraido` |
| Python functions | snake_case | `calcular_score_risco` |
| Env vars | UPPER_SNAKE_CASE | `ARIRANHA_NEO4J_URI` |
| Neo4j nodes | PascalCase singular | `Empresa`, `Pessoa`, `Contrato` |
| Neo4j relationships | UPPER_SNAKE_CASE | `SOCIO_DE`, `CONTRATADA_POR` |
| Git branches | tipo/descricao | `feat/ingestor-cnpj`, `fix/parser-tika` |

### Git

- **Branches:** `main` (deployable) ← `develop` (integration) ← feature branches
- **Commits:** Conventional Commits format: `<type>(<scope>): <description>`. Types: feat, fix, docs, style, refactor, test, chore, perf. Scopes = module/lib names.
- One logical change per commit. If a commit title needs "and", split it into two commits.

## Security / LGPD

- **CPF handling is critical.** CPF is personal data under LGPD. Always use the three-function pattern: `cpf_hash()` (SHA-256+salt, for PostgreSQL/OpenSearch), `cpf_encrypt()` (AES-256/Fernet, for Neo4j auditor access), `cpf_mask()` (for public display as `***456.789-**`). Never store or log CPF in plain text.
- Secrets via `.env` (local) or AWS/GCP Secrets Manager (production). Never commit secrets. `detect-secrets` pre-commit hook enforced.
- Respect external API rate limits (Portal da Transparência: 90 req/min day, 300 req/min night). Use exponential backoff and circuit breakers.

## Domain language

The system flags **anomalies**, never **accusations**. Use "anomalia detectada", "score de risco elevado", "padrão atípico" in code, logs, and UI. Never "fraude", "corrupção", "crime".

## Key planning documents

| File | Content |
|---|---|
| `AriranhaBlueprint.md` | Full system blueprint: 6 phases, architecture, team, budget, risks, go/no-go criteria |
| `PlanejamentoFase0.md` | Fase 0 execution plan: human prerequisites (Part A) and AI development protocols (Part B) with code standards, schemas, Docker Compose, Makefile, and delivery checklist |
| `ResumoTecnico.md` | Technical deep-dive on the 4 subsystems: NLP, graph, satellite, beneficial ownership |
| `ResumoSimplificado.md` | Non-technical overview of the 4 subsystems with analogies |
