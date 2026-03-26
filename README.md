# Ariranha

**Sistema Nacional de Monitoramento Anticorrupcao**

Ariranha e um sistema open-source que combina quatro subsistemas — NLP em diarios oficiais, grafo de conhecimento de compras publicas, verificacao satelital de obras e analise de beneficiarios finais — para detectar anomalias em gastos publicos nos 5.570 municipios brasileiros.

> O sistema sinaliza **anomalias**, nunca acusacoes. Toda linguagem usa termos como "anomalia detectada", "score de risco elevado" e "padrao atipico".

---

## Indice

- [Visao geral](#visao-geral)
- [Subsistemas](#subsistemas)
- [Arquitetura](#arquitetura)
- [Stack tecnologico](#stack-tecnologico)
- [Estrutura do monorepo](#estrutura-do-monorepo)
- [Pre-requisitos](#pre-requisitos)
- [Como rodar](#como-rodar)
- [Comandos uteis](#comandos-uteis)
- [Variaveis de ambiente](#variaveis-de-ambiente)
- [Fases do projeto](#fases-do-projeto)
- [Seguranca e LGPD](#seguranca-e-lgpd)
- [Contribuindo](#contribuindo)
- [Licenca](#licenca)

---

## Visao geral

O Brasil possui mais de 5.500 municipios publicando diarios oficiais diariamente, 44 milhoes de empresas registradas e bilhoes de reais em contratos publicos. A fiscalizacao manual nao escala. O Ariranha automatiza a deteccao de padroes atipicos cruzando dados publicos abertos com tecnicas de NLP, grafos de conhecimento, redes neurais em grafos (GNNs) e imagens de satelite.

### Como os subsistemas se conectam

1. **Sistema 1** encontra um contrato no diario oficial: *"Dispensa no 47, R$ 890 mil, Construtora Alpha, quadra esportiva"*
2. **Sistema 7** descobre: *"O dono real da Alpha e sobrinho do secretario de obras"*
3. **Sistema 2** mostra: *"Alpha participa de cluster com 4 empresas que vencem 90% das licitacoes do municipio"*
4. **Sistema 3** verifica: *"Imagem satelital mostra que o terreno continua vazio apos 8 meses"*
5. **Resultado**: Dossie completo com evidencias cruzadas para investigadores

---

## Subsistemas

### Sistema 1 — Leitor de Diarios Oficiais (NLP)

Pipeline automatizado para coletar, extrair e cruzar informacoes de diarios oficiais municipais.

| Etapa | Descricao | Tecnologia |
|-------|-----------|------------|
| Coleta | Spiders visitam sites municipais diariamente | Scrapy |
| Extracao de texto | Converte PDFs em texto indexavel | Apache Tika + OpenSearch |
| Processamento IA | Extrai entidades (CNPJ, valores, objetos) | Regex + BERTimbau + GPT-5 Nano |
| Cruzamento | Verifica CNPJ no CEIS, doacoes TSE, etc. | Neo4j + PostgreSQL |

**Status:** em desenvolvimento (Fase 1)

### Sistema 2 — Grafo de Compras Publicas

Mapeia 44M de empresas, 27M de socios, contratos, doacoes e sancoes como uma rede conectada em Neo4j. Utiliza GNNs (GraphSAGE, GAT) para detectar carteis com 80-91% de acuracia.

**Status:** planejado (Fase 2)

### Sistema 3 — Verificacao Satelital de Obras

Detecta "obras fantasma" comparando imagens Sentinel-2 (gratuitas, resolucao 10m, revisita a cada 5 dias) antes e depois do periodo contratado, usando o modelo BIT (Bitemporal Image Transformer, F1~0.91).

**Status:** planejado (Fase 5)

### Sistema 7 — Beneficiarios Finais

Descobre quem realmente controla uma empresa percorrendo cadeias de propriedade atraves de empresas de fachada. Detecta shell companies (criacao recente, zero funcionarios, capital minimo, endereco residencial).

**Status:** planejado (Fase 2)

---

## Arquitetura

O sistema esta organizado em cinco camadas horizontais:

```
Fontes de Dados
      |
      v
 +-----------+     +----------------+     +----------------+
 | INGESTAO  | --> |  DATA LAKE     | --> | PROCESSAMENTO  |
 | Scrapy    |     |  S3 / MinIO    |     | NLP, ETL, CV   |
 | Airflow   |     |                |     | Entity Resolut.|
 +-----------+     +----------------+     +----------------+
                                                  |
                                                  v
                   +----------------+     +----------------+
                   | APRESENTACAO   | <-- | CONHECIMENTO   |
                   | FastAPI        |     | Neo4j (grafo)  |
                   | Next.js        |     | PostgreSQL     |
                   | Alertas        |     | OpenSearch     |
                   +----------------+     +----------------+
                          ^
                          |
                   +----------------+
                   | INTELIGENCIA   |
                   | Regras determ. |
                   | ML (XGBoost)   |
                   | GNNs (GAT)     |
                   +----------------+
```

**Regra fundamental:** Modulos NUNCA importam uns aos outros diretamente. Comunicacao entre modulos acontece via bancos de dados compartilhados, filas Redis Streams ou APIs HTTP.

---

## Stack tecnologico

| Componente | Tecnologia |
|---|---|
| Linguagem principal | Python 3.12+ |
| Frontend | TypeScript, Next.js 14+, Tailwind CSS, shadcn/ui |
| Grafo | Neo4j 5 + Graph Data Science |
| Banco relacional | PostgreSQL 16 + PostGIS |
| Busca textual | OpenSearch 2.12 |
| Fila de mensagens | Redis 7 (Streams) |
| Data lake | S3 / MinIO |
| Orquestracao | Apache Airflow |
| NLP | BERTimbau + GPT-5 Nano (OpenAI) |
| GNN | PyTorch Geometric (GraphSAGE, GAT) |
| Satelite | Sentinel-2 + BIT (change detection) |
| Gerenciador de pacotes | uv |
| Linter/formatter | ruff |
| Type checker | mypy (strict) |
| Testes | pytest + testcontainers |
| Logging | structlog |
| CI/CD | GitHub Actions |
| Infra local | Docker Compose |
| Infra producao | AWS ECS/EKS |

---

## Estrutura do monorepo

```
ariranha/
├── libs/                              # Bibliotecas compartilhadas
│   ├── ariranha-common/               # Tipos, config, excecoes, utils (CPF, CNPJ, datas, dinheiro)
│   ├── ariranha-db/                   # Clientes de banco (Neo4j, PostgreSQL, OpenSearch, Redis)
│   └── ariranha-entities/             # Resolucao de entidades (normalizacao, matching, dedup)
│
├── modules/                           # Modulos independentes
│   ├── api/                           # FastAPI (backend publico)
│   ├── alert-service/                 # Motor de geracao de alertas
│   ├── graph-builder/                 # Construcao do grafo Neo4j
│   ├── ingestor-cnpj/                 # Parser de dados da Receita Federal
│   ├── ingestor-diarios/              # Spiders para diarios oficiais
│   └── nlp-pipeline/                  # Extracao NLP (regex + BERTimbau + LLM)
│
├── frontend/
│   └── dashboard/                     # Interface Next.js para auditores (a fazer)
│
├── infra/                             # Dockerfiles, Terraform, K8s
├── scripts/                           # Setup, seed, download de dados
├── docs/                              # ADRs, specs, runbooks
│
├── docker-compose.yml                 # Stack local completa
├── Makefile                           # Atalhos para todos os comandos
├── pyproject.toml                     # Workspace raiz (uv)
└── ruff.toml                          # Configuracao do linter
```

---

## Pre-requisitos

- **Docker** e **Docker Compose** (v2+)
- **Make** (para atalhos)
- ~4 GB de RAM livres (Neo4j + PostgreSQL + OpenSearch)

Nao e necessario instalar Python localmente — tudo roda dentro de containers.

---

## Como rodar

### 1. Clone o repositorio

```bash
git clone https://github.com/seu-org/ariranha.git
cd ariranha
```

### 2. Setup completo

```bash
make setup
```

Isso copia `.env.example` para `.env`, builda as imagens Docker e sobe a infraestrutura.

### 3. Aplique schemas e dados de exemplo

```bash
make neo4j-schema   # Constraints e indices no Neo4j
make migrate        # Migracoes do PostgreSQL
make seed           # Dados de exemplo
```

### 4. Suba a API

```bash
make up-api
```

A API estara disponivel em `http://localhost:8000` (a fazer: endpoints).

### 5. Verifique os servicos

| Servico | URL | Credenciais |
|---|---|---|
| Neo4j Browser | http://localhost:7474 | neo4j / (ver .env) |
| OpenSearch | http://localhost:9200 | — |
| MinIO Console | http://localhost:9001 | minioadmin / minioadmin |
| PostgreSQL | localhost:15432 | ariranha / (ver .env) |
| Redis | localhost:16379 | — |
| API | http://localhost:8000 | — |

---

## Comandos uteis

```bash
# --- Setup e containers ---
make setup          # Configura tudo do zero
make build          # Rebuilda imagens Docker
make up             # Sobe infraestrutura
make up-api         # Infra + API
make up-all         # Todos os servicos
make down           # Para tudo
make logs           # Tail de logs

# --- Qualidade de codigo ---
make lint           # Ruff linter
make format         # Formata com ruff
make typecheck      # mypy strict
make test           # pytest
make test-cov       # Testes com cobertura HTML
make ci             # Pipeline completo: lint + typecheck + test

# --- Banco de dados ---
make migrate        # Migracoes PostgreSQL (Alembic)
make seed           # Dados de exemplo
make neo4j-schema   # Constraints e indices Neo4j

# --- Utilidades ---
make shell          # Shell interativo no container dev
make clean          # Remove .venv, caches, __pycache__
make help           # Lista todos os comandos
```

---

## Variaveis de ambiente

Copie `.env.example` para `.env` e preencha os valores:

| Variavel | Descricao |
|---|---|
| `ARIRANHA_ENV` | Ambiente: `development`, `staging`, `production` |
| `ARIRANHA_DEBUG` | Modo debug (`true`/`false`) |
| `ARIRANHA_LOG_LEVEL` | Nivel de log: `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `ARIRANHA_NEO4J_URI` | URI do Neo4j (ex: `bolt://neo4j:7687`) |
| `ARIRANHA_NEO4J_PASSWORD` | Senha do Neo4j |
| `ARIRANHA_POSTGRES_URI` | Connection string do PostgreSQL |
| `ARIRANHA_OPENSEARCH_URI` | URI do OpenSearch |
| `ARIRANHA_REDIS_URI` | URI do Redis |
| `ARIRANHA_TRANSPARENCIA_API_KEY` | Chave da API do Portal da Transparencia |
| `ARIRANHA_OPENAI_API_KEY` | Chave da API OpenAI (para GPT-5 Nano) |
| `ARIRANHA_CPF_SALT` | Salt aleatorio de 32 bytes para hash de CPF |
| `ARIRANHA_FERNET_KEY` | Chave Fernet para criptografia de CPF |
| `ARIRANHA_S3_ENDPOINT` | Endpoint S3/MinIO |
| `ARIRANHA_S3_ACCESS_KEY` | Chave de acesso S3/MinIO |
| `ARIRANHA_S3_SECRET_KEY` | Chave secreta S3/MinIO |

> **NUNCA** commite o arquivo `.env`. Apenas o `.env.example` vai para o repositorio.

---

## Fases do projeto

O Ariranha e desenvolvido em seis fases incrementais. Cada fase entrega um produto funcional independente.

| Fase | Nome | Foco | Duracao | Status |
|------|------|------|---------|--------|
| 0 | **Alicerce** | Infraestrutura, schemas, CI/CD, libs compartilhadas | Meses 1-3 | em andamento |
| 1 | **Filhote** | NLP em 1 municipio piloto (>=85% extracao) | Meses 2-8 | a fazer |
| 2 | **Toca** | Grafo de 44M empresas + beneficiarios finais | Meses 4-12 | a fazer |
| 3 | **Cardume** | Escalar NLP para 200+ municipios | Meses 8-15 | a fazer |
| 4 | **Caca** | Grafo completo + GNNs para deteccao de carteis | Meses 12-20 | a fazer |
| 5 | **Olho** | Verificacao satelital de obras | Meses 14-22 | a fazer |
| 6 | **Matilha** | Integracao total + dashboard + app cidadao | Meses 20-24 | a fazer |

> As fases se sobrepoe — a Fase 2 inicia antes da Fase 1 terminar. Consulte `AriranhaBlueprint.md` para detalhes completos.

---

## Seguranca e LGPD

### Classificacao de dados

| Nivel | Exemplos | Tratamento |
|---|---|---|
| **PUBLICO** | CNPJ, razao social, licitacoes | Acesso livre |
| **SENSIVEL** | CPF, nomes de pessoas, enderecos | Criptografado em repouso, acesso autenticado |
| **RESTRITO** | Chaves de API, credenciais de banco | Apenas secrets manager |

### Tratamento de CPF

O CPF e dado pessoal protegido pela LGPD. O sistema usa tres funcoes obrigatorias:

| Funcao | Uso | Onde |
|---|---|---|
| `cpf_hash()` | SHA-256 + salt | PostgreSQL, OpenSearch (busca/dedup) |
| `cpf_encrypt()` | AES-256 / Fernet | Neo4j (acesso auditado, role "auditor") |
| `cpf_mask()` | `***456.789-**` | Interface publica |

**CPF nunca e armazenado ou logado em texto claro.**

### Segredos

- Local: arquivo `.env` (no `.gitignore`)
- Producao: AWS Secrets Manager / GCP Secret Manager
- Pre-commit hook `detect-secrets` bloqueia commits com segredos

---

## Contribuindo

1. Crie uma branch a partir de `develop`: `git checkout -b feat/minha-feature`
2. Siga as convencoes de commit: `feat(modulo): descricao`, `fix(modulo): descricao`
3. Rode `make ci` antes de abrir PR
4. Um commit = uma mudanca logica. Se o titulo precisa de "e", divida em dois commits.

Consulte `ARCHITECTURE_RULES.md` para todas as convencoes de codigo, naming e padroes obrigatorios.

---

## Licenca

(a definir)

---

## Documentacao adicional

| Documento | Conteudo |
|---|---|
| `AriranhaBlueprint.md` | Blueprint completo: 6 fases, arquitetura, equipe, orcamento, riscos |
| `PlanejamentoFase0.md` | Plano de execucao da Fase 0 com checklist de entrega |
| `ResumoTecnico.md` | Aprofundamento tecnico dos 4 subsistemas |
| `ResumoSimplificado.md` | Visao nao-tecnica dos 4 subsistemas |
| `ARCHITECTURE_RULES.md` | Regras arquiteturais, schemas de banco, convencoes de codigo |
| `SECURITY.md` | Politica de seguranca e classificacao de dados |
