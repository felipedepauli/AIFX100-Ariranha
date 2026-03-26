# 🦦 ARIRANHA — FASE 0: ALICERCE
## Plano de execução completo para desenvolvimento assistido por IA

**Versão 1.0 — Março 2026**

---

## Como usar este documento

Este documento é dividido em duas partes. A **Parte A** é o que o humano (você) precisa fazer antes de qualquer linha de código. A **Parte B** é o que a IA precisa saber para desenvolver — inclui protocolos, padrões, templates e decisões de arquitetura que garantem desenvolvimento homogêneo ao longo de todas as fases.

A regra: **nenhum código é escrito antes de todos os itens da Parte A estarem completos e todos os documentos da Parte B estarem revisados e aprovados pelo humano.**

---

# PARTE A — O QUE O HUMANO FAZ

## A1. Contas e acessos a criar

Crie estas contas antes de iniciar o desenvolvimento. A IA não pode fazer isso por você — exigem verificação de identidade, cartão de crédito ou decisões de negócio.

### Obrigatórias (Semana 1)

| Serviço | URL | Por quê | Plano |
|---|---|---|---|
| GitHub | github.com | Repositório do código (privado) | Team ($4/user/mês) |
| OpenAI | platform.openai.com | API do GPT-5 Nano (LLM) | Pay-as-you-go (~$0,10/1M input tokens) |
| Copernicus Data Space | dataspace.copernicus.eu | Imagens Sentinel-2 (futuro) | Gratuito |
| Portal da Transparência | portaldatransparencia.gov.br/api-de-dados | API key para dados CGU | Gratuito |
| Docker Hub | hub.docker.com | Registry de containers | Free (1 repo privado) |

### Opcionais mas recomendadas (Semana 2)

| Serviço | URL | Por quê | Plano |
|---|---|---|---|
| Grafana Cloud | grafana.com | Monitoramento | Free (10K métricas) |
| Sentry | sentry.io | Tracking de erros | Free (5K eventos/mês) |
| HuggingFace | huggingface.co | Modelos NLP | Free |
| Neo4j AuraDB | neo4j.com/cloud/aura-free | Grafo managed (dev) | Free (1 instância) |

### Downloads a fazer (Semana 1)

| Dado | Fonte | Tamanho | Frequência |
|---|---|---|---|
| CNPJ da Receita Federal | dados.gov.br/dados/conjuntos-dados/cadastro-nacional-da-pessoa-juridica---cnpj | ~2,3 GB zip (~85 GB expandido) | Mensal |
| CEIS (empresas sancionadas) | portaldatransparencia.gov.br/download-de-dados/ceis | ~5 MB | Semanal |
| CNEP (empresas punidas) | portaldatransparencia.gov.br/download-de-dados/cnep | ~1 MB | Semanal |

---

## A2. Decisões que só o humano pode tomar

Antes de qualquer código, responda estas perguntas. A IA vai perguntar de novo se não estiverem respondidas.

### D1 — Cloud provider
**Opções:** AWS ou GCP.
**Recomendação:** AWS (mais madura em infra, mais opções de instância, região sa-east-1 em São Paulo).
**GCP vantagem:** Google Earth Engine nativo, BigQuery para analytics.
**Decisão:** Local containerizado (Docker Compose). Toda a infraestrutura roda localmente em containers, com arquitetura preparada para deploy em AWS (ECS/EKS) quando necessário. Sem custos de cloud na Fase 0.

### D2 — Repositório público ou privado?
**Público** = transparência radical, contribuições da comunidade, alinhado com princípios do projeto.
**Privado** = proteção de estratégia inicial, migrar para público depois.
**Decisão:** Privado. Proteção de estratégia inicial. Possível migração para público no futuro.

### D3 — Licença
**Decisão:** Licença fechada (proprietária) por enquanto. Possível abertura no futuro.

### D4 — Município-piloto
**Critérios:** Já coberto pelo Querido Diário, porte médio (100K–500K hab), boa digitalização, disponibilidade de dados para validação.
**Decisão:** Curitiba-PR. Capital do estado, boa infraestrutura digital, coberta pelo Querido Diário, grande volume de publicações para validação robusta do pipeline.

### D5 — Domínio e identidade
**Decisão:** ariranha.io (reservar para uso futuro). Sem domínio ativo por enquanto — o sistema opera localmente.

### D6 — Orçamento mensal de infraestrutura para Fase 0
**Decisão:** $0/mês em cloud — tudo roda localmente via Docker Compose. Custos limitados à API da OpenAI (GPT-5 Nano, ~$0,10/1M input tokens). O Docker Compose é projetado para ser portável: cada serviço em container isolado, pronto para migrar para AWS ECS/EKS quando necessário.

---

## A3. Checklist de prontidão

Marque cada item antes de liberar a IA para começar.

```
[ ] Docker e Docker Compose instalados na máquina local
[ ] Conta GitHub criada (repositório privado)
[ ] API key do Portal da Transparência obtida
[ ] Conta OpenAI criada com créditos (platform.openai.com)
[ ] Decisões D1–D6 documentadas neste arquivo
[ ] Base de CNPJ baixada (primeiro download)
[ ] CEIS e CNEP baixados
[ ] Pelo menos 10 edições do diário oficial de Curitiba-PR baixadas em PDF
[ ] Este documento revisado e aprovado
```

---

# PARTE B — O QUE A IA PRECISA SABER

## B0. Contexto do projeto

**Nome:** Ariranha — Sistema Nacional de Monitoramento Anticorrupção
**Missão:** Detectar anomalias e possíveis atividades de corrupção em gastos públicos brasileiros através de cruzamento automatizado de dados abertos.
**Escopo da Fase 0:** Montar a infraestrutura compartilhada, o repositório, os schemas de banco, os pipelines de CI/CD, e os documentos de padronização que todas as fases subsequentes vão usar. Nenhum dado é processado na Fase 0 — o objetivo é ter tudo pronto para receber dados.
**Linguagem primária:** Python 3.12+
**Linguagem secundária:** TypeScript (frontend e scripts de build)
**Duração:** 3 meses (12 semanas)
**Princípio fundamental:** "Construa os trilhos antes de construir o trem."

---

## B1. PROTOCOLO DE ARQUITETURA

### B1.1. Estrutura do monorepo

```
ariranha/
│
├── .github/
│   ├── workflows/
│   │   ├── ci.yml                    # Lint + testes em todo PR
│   │   ├── cd-staging.yml            # Deploy automático para staging
│   │   ├── cd-production.yml         # Deploy manual para produção
│   │   └── security-scan.yml         # Trivy + Bandit semanais
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   ├── feature_request.md
│   │   └── data_source_request.md
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── CODEOWNERS
│
├── docs/
│   ├── adr/                          # Architecture Decision Records
│   │   ├── 001-monorepo.md
│   │   ├── 002-neo4j.md
│   │   ├── 003-python312.md
│   │   └── template.md
│   ├── api/                          # Especificações OpenAPI
│   ├── schemas/                      # JSON Schemas de dados
│   ├── runbooks/                     # Guias operacionais
│   └── onboarding.md                 # Guia para novos devs/IAs
│
├── infra/
│   ├── terraform/
│   │   ├── environments/
│   │   │   ├── dev/
│   │   │   ├── staging/
│   │   │   └── production/
│   │   ├── modules/
│   │   │   ├── networking/
│   │   │   ├── database/
│   │   │   ├── storage/
│   │   │   └── compute/
│   │   └── main.tf
│   ├── docker/
│   │   ├── base-python/
│   │   │   └── Dockerfile            # Imagem base Python + uv compartilhada
│   │   └── base-node/
│   │       └── Dockerfile            # Imagem base Node compartilhada
│   └── k8s/
│       ├── base/                     # Kustomize base configs
│       └── overlays/
│           ├── dev/
│           ├── staging/
│           └── production/
│
├── libs/
│   ├── ariranha-common/              # Tipos, constantes, utils compartilhados
│   │   ├── pyproject.toml
│   │   ├── src/ariranha_common/
│   │   │   ├── __init__.py
│   │   │   ├── types.py              # Pydantic models compartilhados
│   │   │   ├── constants.py          # Constantes do domínio
│   │   │   ├── exceptions.py         # Exceções customizadas
│   │   │   ├── logging.py            # Config de logging padronizado
│   │   │   ├── config.py             # Carregamento de configuração
│   │   │   └── utils/
│   │   │       ├── cnpj.py           # Validação e formatação CNPJ/CPF
│   │   │       ├── text.py           # Normalização de texto PT-BR
│   │   │       ├── date.py           # Parsing de datas brasileiras
│   │   │       └── money.py          # Parsing de valores monetários BR
│   │   └── tests/
│   │
│   ├── ariranha-db/                  # Clientes de banco de dados
│   │   ├── pyproject.toml
│   │   ├── src/ariranha_db/
│   │   │   ├── neo4j_client.py       # Wrapper Neo4j com retry e pool
│   │   │   ├── opensearch_client.py  # Wrapper OpenSearch
│   │   │   ├── postgres_client.py    # Wrapper PostgreSQL (SQLAlchemy)
│   │   │   └── redis_client.py       # Wrapper Redis
│   │   └── tests/
│   │
│   └── ariranha-entities/            # Entity resolution
│       ├── pyproject.toml
│       ├── src/ariranha_entities/
│       │   ├── resolver.py           # Motor de resolução de entidades
│       │   ├── normalizers.py        # Normalização de nomes PT-BR
│       │   └── matchers.py           # Matching exato e fuzzy
│       └── tests/
│
├── modules/
│   ├── ingestor-diarios/             # Fase 1
│   ├── ingestor-cnpj/                # Fase 0/2
│   ├── ingestor-compras/             # Fase 4
│   ├── ingestor-tse/                 # Fase 4
│   ├── ingestor-satelite/            # Fase 5
│   ├── nlp-pipeline/                 # Fase 1/3
│   ├── graph-builder/                # Fase 0/2
│   ├── graph-analytics/              # Fase 4
│   ├── cv-pipeline/                  # Fase 5
│   ├── alert-service/                # Fase 1+
│   └── api/                          # Fase 1+
│
├── frontend/
│   ├── dashboard/                    # Next.js — interface de auditores
│   └── public-app/                   # Next.js — interface cidadã
│
├── scripts/
│   ├── setup-dev.sh                  # Configura ambiente de dev local
│   ├── seed-neo4j.sh                 # Popula Neo4j com dados de exemplo
│   ├── download-cnpj.sh              # Baixa dados CNPJ da Receita
│   └── download-ceis.sh              # Baixa dados CEIS/CNEP
│
├── docker-compose.yml                # Stack completa (infra + app), raiz do projeto
├── pyproject.toml                    # Workspace raiz (uv)
├── uv.lock                          # Lock file de dependências
├── .pre-commit-config.yaml
├── .env.example
├── Makefile                          # Atalhos (todos rodam via Docker)
├── README.md
├── CLAUDE.md                        # Guia para Claude Code
├── ARCHITECTURE_RULES.md            # Regras de arquitetura e código
└── SECURITY.md
```

### B1.2. Regra de dependência entre módulos

```
libs/ariranha-common     ← TODOS os módulos dependem deste
libs/ariranha-db         ← Módulos que acessam banco dependem deste
libs/ariranha-entities   ← Módulos que fazem entity resolution

Módulos NUNCA importam uns dos outros diretamente.
Comunicação entre módulos é SEMPRE via:
  1. Banco de dados compartilhado (Neo4j, PostgreSQL, OpenSearch)
  2. Fila de mensagens (Redis Streams)
  3. API HTTP (quando necessário)
```

### B1.3. Ambientes

| Ambiente | Propósito | Infra | Dados |
|---|---|---|---|
| local | Dev individual | docker-compose.dev.yml | Dados de exemplo (seed) |
| dev | Integração contínua | Kubernetes (namespace dev) | Amostra real (~1% dos dados) |
| staging | Pré-produção | Kubernetes (namespace staging) | Dados completos do município-piloto |
| production | Produção | Kubernetes (namespace prod) | Todos os dados |

---

## B2. PROTOCOLO DE PADRONIZAÇÃO DE CÓDIGO

### B2.1. Python — regras obrigatórias

```python
# ============================================================
# VERSÃO: Python 3.12+
# GERENCIADOR DE PACOTES: uv (https://github.com/astral-sh/uv)
# FORMATTER: ruff format (line-length = 100)
# LINTER: ruff check
# TYPE CHECKER: mypy (strict mode)
# TEST FRAMEWORK: pytest
# ============================================================

# --- IMPORTS: sempre nesta ordem, separados por linha em branco ---
# 1. Standard library
# 2. Terceiros
# 3. Libs internas (ariranha_common, ariranha_db, ariranha_entities)
# 4. Módulo local

import os
from datetime import datetime

import httpx
from pydantic import BaseModel

from ariranha_common.types import CNPJ, AlertScore
from ariranha_db.neo4j_client import Neo4jClient

from .extractors import RegexExtractor


# --- TODA função pública tem type hints e docstring ---
def calcular_score_risco(
    empresa_cnpj: CNPJ,
    indicadores: list[IndicadorRisco],
    *,                                    # Keyword-only após *
    peso_ceis: float = 1.0,
    peso_shell: float = 0.8,
) -> AlertScore:
    """Calcula o score consolidado de risco para uma empresa.

    O score vai de 0 (nenhum risco) a 100 (risco máximo).
    Usa média ponderada dos indicadores com pesos configuráveis.

    Args:
        empresa_cnpj: CNPJ da empresa a avaliar.
        indicadores: Lista de indicadores de risco já computados.
        peso_ceis: Peso do indicador CEIS (default 1.0).
        peso_shell: Peso do indicador de shell company (default 0.8).

    Returns:
        Score consolidado entre 0 e 100.

    Raises:
        EntidadeNaoEncontradaError: Se o CNPJ não existe no grafo.
    """
    ...


# --- CLASSES: Pydantic para dados, dataclass para lógica simples ---
class ContratoExtraido(BaseModel):
    """Contrato extraído de um diário oficial."""

    modelo_config = {"frozen": True}      # Imutável por padrão

    municipio_ibge: str
    data_publicacao: date
    tipo: TipoAto
    numero: str | None = None
    objeto: str
    valor: Decimal | None = None
    empresa_cnpj: CNPJ | None = None
    empresa_nome: str | None = None
    fundamento_legal: str | None = None
    orgao: str | None = None
    confianca: float                       # 0.0 a 1.0


# --- LOGGING: sempre estruturado, nunca print() ---
import structlog
logger = structlog.get_logger(__name__)

logger.info(
    "contrato_extraido",
    municipio=municipio_ibge,
    cnpj=empresa_cnpj,
    valor=float(valor),
    confianca=confianca,
)


# --- ERROS: exceções customizadas do ariranha_common ---
# NUNCA: raise Exception("algo deu errado")
# SEMPRE: raise AriranhaCNPJInvalidoError(cnpj=valor_recebido)


# --- CONFIGURAÇÃO: sempre via variáveis de ambiente ---
# NUNCA: hardcoded strings de conexão, API keys, URLs
# SEMPRE: from ariranha_common.config import settings
```

### B2.2. Configuração do ruff (ruff.toml)

```toml
line-length = 100
target-version = "py312"

[lint]
select = [
    "E",    # pycodestyle errors
    "W",    # pycodestyle warnings
    "F",    # pyflakes
    "I",    # isort
    "N",    # pep8-naming
    "UP",   # pyupgrade
    "B",    # flake8-bugbear
    "SIM",  # flake8-simplify
    "TCH",  # flake8-type-checking
    "RUF",  # ruff-specific
    "S",    # flake8-bandit (segurança)
    "PT",   # flake8-pytest-style
]
ignore = ["E501"]  # line length handled by formatter

[lint.isort]
known-first-party = ["ariranha_common", "ariranha_db", "ariranha_entities"]
```

### B2.3. TypeScript (frontend) — regras obrigatórias

```typescript
// Framework: Next.js 14+ (App Router)
// Styling: Tailwind CSS
// Componentes: shadcn/ui
// Estado: Zustand (simples) ou TanStack Query (server state)
// Formatter: Prettier
// Linter: ESLint (next/core-web-vitals + typescript)

// Regras:
// - Componentes em PascalCase, arquivos em kebab-case
// - Props sempre tipadas com interface, nunca `any`
// - Server Components por padrão, Client Components só quando necessário
// - Fetch de dados via Server Components ou TanStack Query
// - Internacionalização: português brasileiro como idioma único (por enquanto)
```

### B2.4. Nomenclatura universal

| Contexto | Convenção | Exemplo |
|---|---|---|
| Arquivos Python | snake_case | `graph_builder.py` |
| Arquivos TypeScript | kebab-case | `alert-card.tsx` |
| Classes Python | PascalCase | `ContratoExtraido` |
| Funções Python | snake_case | `calcular_score_risco` |
| Constantes Python | UPPER_SNAKE_CASE | `MAX_PROFUNDIDADE_UBO` |
| Variáveis de ambiente | UPPER_SNAKE_CASE com prefixo | `ARIRANHA_NEO4J_URI` |
| Tabelas PostgreSQL | snake_case singular | `alerta`, `diario_processado` |
| Nós Neo4j | PascalCase singular | `Empresa`, `Pessoa`, `Contrato` |
| Relações Neo4j | UPPER_SNAKE_CASE | `SOCIO_DE`, `CONTRATADA_POR` |
| Índices OpenSearch | kebab-case | `diarios-oficiais`, `alertas` |
| Filas Redis | kebab-case com prefixo | `ariranha:fila:nlp`, `ariranha:fila:alerta` |
| Branches Git | tipo/descricao-curta | `feat/ingestor-cnpj`, `fix/parser-tika` |
| Tags Git | semver | `v0.1.0`, `v0.2.0-beta.1` |

---

## B3. PROTOCOLO DE SEGURANÇA

### B3.1. Classificação de dados

| Classificação | Exemplos | Armazenamento | Acesso |
|---|---|---|---|
| PÚBLICO | CNPJ, razão social, dados de licitação, sanções | Qualquer | Qualquer |
| SENSÍVEL | CPF (mesmo parcial), nomes de pessoas físicas, endereços | Encriptado em repouso | Autenticado + autorizado |
| RESTRITO | API keys, tokens, credenciais de banco | Secrets manager (nunca no código) | Só infra/deploy |

### B3.2. Regras de segurança inegociáveis

```yaml
# 1. SEGREDOS
- Nunca commitar segredos no Git. Nunca. Nem em branches mortas.
- Usar .env.example com placeholders, .env real no .gitignore
- Em produção: AWS Secrets Manager ou GCP Secret Manager
- pre-commit hook com detect-secrets para bloquear commits com segredos

# 2. CPF / DADOS PESSOAIS
- CPF é SEMPRE armazenado como hash SHA-256 + salt no PostgreSQL e OpenSearch
- No Neo4j (grafo de auditoria), CPF é armazenado encriptado (AES-256)
- Acesso ao CPF descriptografado requer role "auditor" + log de acesso
- Interface pública NUNCA mostra CPF — apenas nome e CNPJ (dados públicos)
- Logs NUNCA contêm CPF em texto claro

# 3. APIs EXTERNAS
- Rate limiting respeitado SEMPRE (Portal Transparência: 90 req/min dia, 300 noite)
- Retry com exponential backoff (1s, 2s, 4s, 8s, max 60s)
- Circuit breaker: se API falha 5x consecutivas, parar por 5 minutos
- Cache agressivo: dados que mudam mensalmente (CNPJ) cachear por 30 dias
- User-Agent identificado: "Ariranha/1.0 (contato@ariranha.org.br)"

# 4. INFRAESTRUTURA
- Terraform state encriptado e com lock (S3 + DynamoDB ou Terraform Cloud)
- Containers rodam como non-root
- Network policies: módulos só acessam os bancos que precisam
- Backups diários automatizados para PostgreSQL e Neo4j
- TLS obrigatório em todas as conexões, inclusive entre serviços internos

# 5. DEPENDÊNCIAS
- Renovate ou Dependabot habilitado para atualização automática
- Trivy scan em todo build de container
- Bandit scan em todo PR Python
- Nenhuma dependência com CVE crítica não resolvida em produção
```

### B3.3. Tratamento de CPF — implementação de referência

```python
"""
Módulo de referência para tratamento LGPD-compliant de CPF.
Toda manipulação de CPF no sistema DEVE usar estas funções.
"""
import hashlib
import os
from functools import lru_cache

from cryptography.fernet import Fernet

# Salt fixo por ambiente (variável de ambiente, nunca hardcoded)
_CPF_SALT = os.environ["ARIRANHA_CPF_SALT"].encode()
_FERNET_KEY = os.environ["ARIRANHA_FERNET_KEY"].encode()


def cpf_hash(cpf: str) -> str:
    """Gera hash irreversível de CPF para busca e deduplicação.
    Usado em PostgreSQL e OpenSearch."""
    cpf_limpo = cpf.replace(".", "").replace("-", "").replace("*", "")
    return hashlib.sha256(_CPF_SALT + cpf_limpo.encode()).hexdigest()


def cpf_encrypt(cpf: str) -> str:
    """Encripta CPF de forma reversível para armazenamento no Neo4j.
    Só pode ser descriptografado por serviços autorizados."""
    f = Fernet(_FERNET_KEY)
    return f.encrypt(cpf.encode()).decode()


def cpf_decrypt(cpf_encrypted: str) -> str:
    """Descriptografa CPF. Requer role 'auditor'. Toda chamada é logada."""
    f = Fernet(_FERNET_KEY)
    return f.decrypt(cpf_encrypted.encode()).decode()


def cpf_mask(cpf: str) -> str:
    """Mascara CPF para exibição pública: ***456.789-**"""
    cpf_limpo = cpf.replace(".", "").replace("-", "")
    return f"***{cpf_limpo[3:6]}.{cpf_limpo[6:9]}-**"
```

---

## B4. PROTOCOLO DE BANCO DE DADOS

### B4.1. Neo4j — schema completo do grafo

```cypher
// ================================================================
// SCHEMA DO GRAFO ARIRANHA
// Versão: 1.0
// Última atualização: Fase 0
// ================================================================

// ----- CONSTRAINTS (unicidade + existência) -----

CREATE CONSTRAINT empresa_cnpj IF NOT EXISTS
  FOR (e:Empresa) REQUIRE e.cnpj IS UNIQUE;

CREATE CONSTRAINT pessoa_id IF NOT EXISTS
  FOR (p:Pessoa) REQUIRE p.id_pessoa IS UNIQUE;
  // id_pessoa = cpf_hash (nunca CPF em texto claro como constraint)

CREATE CONSTRAINT contrato_id IF NOT EXISTS
  FOR (c:Contrato) REQUIRE c.id_contrato IS UNIQUE;

CREATE CONSTRAINT licitacao_id IF NOT EXISTS
  FOR (l:Licitacao) REQUIRE l.id_licitacao IS UNIQUE;

CREATE CONSTRAINT orgao_codigo IF NOT EXISTS
  FOR (o:OrgaoPublico) REQUIRE o.codigo IS UNIQUE;

CREATE CONSTRAINT candidato_id IF NOT EXISTS
  FOR (ca:Candidato) REQUIRE ca.id_tse IS UNIQUE;

CREATE CONSTRAINT sancao_id IF NOT EXISTS
  FOR (s:Sancao) REQUIRE s.id_sancao IS UNIQUE;

CREATE CONSTRAINT obra_id IF NOT EXISTS
  FOR (ob:Obra) REQUIRE ob.id_obra IS UNIQUE;

CREATE CONSTRAINT alerta_id IF NOT EXISTS
  FOR (al:Alerta) REQUIRE al.id_alerta IS UNIQUE;


// ----- ÍNDICES DE BUSCA -----

CREATE INDEX empresa_razao IF NOT EXISTS FOR (e:Empresa) ON (e.razao_social);
CREATE INDEX empresa_municipio IF NOT EXISTS FOR (e:Empresa) ON (e.municipio_ibge);
CREATE INDEX empresa_uf IF NOT EXISTS FOR (e:Empresa) ON (e.uf);
CREATE INDEX empresa_cnae IF NOT EXISTS FOR (e:Empresa) ON (e.cnae_principal);
CREATE INDEX empresa_situacao IF NOT EXISTS FOR (e:Empresa) ON (e.situacao_cadastral);
CREATE INDEX pessoa_nome IF NOT EXISTS FOR (p:Pessoa) ON (p.nome_normalizado);
CREATE INDEX contrato_municipio IF NOT EXISTS FOR (c:Contrato) ON (c.municipio_ibge);
CREATE INDEX contrato_data IF NOT EXISTS FOR (c:Contrato) ON (c.data_assinatura);
CREATE INDEX licitacao_modalidade IF NOT EXISTS FOR (l:Licitacao) ON (l.modalidade);
CREATE INDEX alerta_score IF NOT EXISTS FOR (al:Alerta) ON (al.score);
CREATE INDEX alerta_municipio IF NOT EXISTS FOR (al:Alerta) ON (al.municipio_ibge);


// ----- PROPRIEDADES DOS NÓS -----

// Empresa (fonte: CNPJ Receita Federal)
// .cnpj              STRING  (formato: 12345678000199, sem pontuação)
// .razao_social      STRING
// .nome_fantasia     STRING?
// .natureza_juridica STRING  (código + descrição)
// .porte             STRING  (MEI, ME, EPP, DEMAIS)
// .situacao_cadastral STRING (ATIVA, BAIXADA, INAPTA, SUSPENSA, NULA)
// .data_abertura     DATE
// .cnae_principal    STRING  (código 7 dígitos)
// .municipio_ibge    STRING  (código IBGE 7 dígitos)
// .uf                STRING  (2 letras)
// .capital_social    FLOAT
// .endereco          STRING
// .cep               STRING
// .qtd_socios        INTEGER (computado)
// .shell_score       FLOAT?  (0-100, computado na Fase 2)
// .fonte             STRING  (ex: "cnpj_receita_202603")
// .atualizado_em     DATETIME

// Pessoa (fonte: QSA Receita Federal, mascarado)
// .id_pessoa         STRING  (cpf_hash — NUNCA CPF real)
// .cpf_encrypted     STRING? (AES-256, só para auditores)
// .nome              STRING
// .nome_normalizado  STRING  (sem diacríticos, uppercase)
// .tipo              STRING  (PF, PJ_EXTERIOR)
// .fonte             STRING
// .atualizado_em     DATETIME

// Contrato (fonte: ComprasGov, diários oficiais)
// .id_contrato       STRING  (identificador único composto)
// .numero            STRING?
// .objeto            STRING
// .valor             FLOAT
// .data_assinatura   DATE?
// .data_vigencia_fim DATE?
// .modalidade        STRING? (pregao, concorrencia, dispensa, etc)
// .municipio_ibge    STRING
// .fonte             STRING  (ex: "diario_oficial_maringa_20260515")
// .atualizado_em     DATETIME


// ----- TIPOS DE RELACIONAMENTO -----

// (Pessoa)-[:SOCIO_DE {qualificacao, data_entrada, percentual?}]->(Empresa)
// (Empresa)-[:SOCIO_DE {qualificacao, data_entrada}]->(Empresa)  // PJ sócia de PJ
// (Empresa)-[:BID_ON {valor_proposta, classificacao}]->(Licitacao)
// (Empresa)-[:CONTRATADA_EM {valor, data}]->(Contrato)
// (OrgaoPublico)-[:CELEBROU]->(Contrato)
// (OrgaoPublico)-[:PUBLICOU]->(Licitacao)
// (Licitacao)-[:RESULTOU_EM]->(Contrato)
// (Empresa|Pessoa)-[:DOOU_PARA {valor, ano_eleicao}]->(Candidato)
// (Empresa)-[:SANCIONADA {data_inicio, data_fim, motivo}]->(Sancao)
// (OrgaoPublico)-[:APLICOU]->(Sancao)
// (Contrato)-[:REFERE_SE_A]->(Obra)
// (Alerta)-[:ENVOLVE]->(Empresa|Pessoa|Contrato|Licitacao)
// (Alerta)-[:DETECTADO_EM]->(OrgaoPublico)
```

### B4.2. PostgreSQL — schema operacional

```sql
-- ================================================================
-- SCHEMA OPERACIONAL ARIRANHA
-- Banco: ariranha_ops
-- Propósito: metadados, alertas, usuários, logs de auditoria
-- O grafo de entidades vive no Neo4j, não aqui.
-- ================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "postgis";  -- para geoespacial

-- Enum de tipos de alerta
CREATE TYPE tipo_alerta AS ENUM (
    'empresa_ceis',
    'empresa_recem_criada',
    'socio_servidor',
    'sobrepreco',
    'fracionamento',
    'endereco_residencial',
    'zero_funcionarios',
    'conflito_interesse',
    'conluio_licitacao',
    'obra_nao_detectada',
    'cadeia_proprietaria_profunda',
    'propriedade_circular',
    'outro'
);

CREATE TYPE status_alerta AS ENUM (
    'novo',
    'em_analise',
    'confirmado',
    'descartado',
    'arquivado'
);

-- Tabela principal de alertas
CREATE TABLE alerta (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tipo            tipo_alerta NOT NULL,
    score           SMALLINT NOT NULL CHECK (score BETWEEN 0 AND 100),
    titulo          TEXT NOT NULL,
    descricao       TEXT NOT NULL,
    evidencias      JSONB NOT NULL DEFAULT '[]',
    entidades_cnpj  TEXT[] DEFAULT '{}',
    municipio_ibge  CHAR(7),
    uf              CHAR(2),
    fonte_modulo    TEXT NOT NULL,      -- ex: "nlp-pipeline", "graph-analytics"
    status          status_alerta NOT NULL DEFAULT 'novo',
    criado_em       TIMESTAMPTZ NOT NULL DEFAULT now(),
    atualizado_em   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_alerta_municipio ON alerta(municipio_ibge);
CREATE INDEX idx_alerta_score ON alerta(score DESC);
CREATE INDEX idx_alerta_status ON alerta(status);
CREATE INDEX idx_alerta_criado ON alerta(criado_em DESC);

-- Diários oficiais processados (controle de pipeline)
CREATE TABLE diario_processado (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    municipio_ibge  CHAR(7) NOT NULL,
    data_publicacao DATE NOT NULL,
    url_original    TEXT NOT NULL,
    hash_conteudo   CHAR(64) NOT NULL,  -- SHA-256 do PDF
    status          TEXT NOT NULL DEFAULT 'pendente',
    -- pendente -> baixado -> extraido -> processado -> cruzado -> finalizado
    atos_extraidos  INTEGER DEFAULT 0,
    alertas_gerados INTEGER DEFAULT 0,
    erro            TEXT,
    iniciado_em     TIMESTAMPTZ,
    finalizado_em   TIMESTAMPTZ,
    criado_em       TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(municipio_ibge, data_publicacao, hash_conteudo)
);

-- Log de auditoria (quem acessou dados sensíveis)
CREATE TABLE log_auditoria (
    id              BIGSERIAL PRIMARY KEY,
    usuario_id      UUID,
    acao            TEXT NOT NULL,       -- ex: "cpf_decrypt", "consulta_ubo"
    recurso         TEXT NOT NULL,       -- ex: "cnpj:12345678000199"
    ip_address      INET,
    user_agent      TEXT,
    detalhes        JSONB,
    criado_em       TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_log_usuario ON log_auditoria(usuario_id);
CREATE INDEX idx_log_criado ON log_auditoria(criado_em DESC);

-- Configuração de municípios monitorados
CREATE TABLE municipio_monitorado (
    ibge_code       CHAR(7) PRIMARY KEY,
    nome            TEXT NOT NULL,
    uf              CHAR(2) NOT NULL,
    populacao       INTEGER,
    spider_status   TEXT DEFAULT 'desativado',
    -- desativado -> configurando -> ativo -> pausado -> erro
    spider_id       TEXT,               -- ID do spider Scrapy
    ultima_coleta   TIMESTAMPTZ,
    total_diarios   INTEGER DEFAULT 0,
    ativado_em      TIMESTAMPTZ,
    criado_em       TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

### B4.3. OpenSearch — índices

```json
// Índice: diarios-oficiais
{
  "mappings": {
    "properties": {
      "municipio_ibge": { "type": "keyword" },
      "data_publicacao": { "type": "date" },
      "conteudo_texto": { "type": "text", "analyzer": "brazilian" },
      "url_original": { "type": "keyword" },
      "hash_conteudo": { "type": "keyword" },
      "atos_extraidos": {
        "type": "nested",
        "properties": {
          "tipo": { "type": "keyword" },
          "numero": { "type": "keyword" },
          "objeto": { "type": "text", "analyzer": "brazilian" },
          "valor": { "type": "float" },
          "empresa_cnpj": { "type": "keyword" },
          "empresa_nome": { "type": "text" }
        }
      }
    }
  }
}
```

---

## B5. PROTOCOLO DE TESTES

### B5.1. Pirâmide de testes

```
                    ╱╲
                   ╱  ╲           E2E (Playwright)
                  ╱ 5% ╲          ~10 testes por módulo
                 ╱──────╲         Roda em CI antes de deploy para staging
                ╱        ╲
               ╱   15%    ╲       Integração (pytest + testcontainers)
              ╱────────────╲      Neo4j, PostgreSQL, OpenSearch reais em container
             ╱              ╲     Roda em CI em todo PR
            ╱     80%        ╲    Unitários (pytest + mock)
           ╱──────────────────╲   Roda localmente e em CI
          ╱                    ╲  Cobertura mínima: 80% por módulo
         ╱────────────────────────╲
```

### B5.2. Convenções de testes

```python
# Estrutura de diretórios de teste espelha src/
# tests/
#   test_extractors.py        (testa extractors.py)
#   test_graph_builder.py     (testa graph_builder.py)
#   conftest.py               (fixtures compartilhadas)
#   fixtures/
#     diario_exemplo.pdf
#     diario_exemplo.txt
#     cnpj_amostra.csv

# Nomes de testes: test_<funcao>_<cenario>_<resultado_esperado>
def test_calcular_score_risco_empresa_no_ceis_retorna_score_alto():
    ...

def test_cpf_hash_com_pontuacao_e_sem_pontuacao_retorna_mesmo_hash():
    ...

def test_extrair_cnpj_de_texto_com_formato_invalido_retorna_none():
    ...

# FIXTURES: usar conftest.py do módulo, não repetir dados
# MOCKS: mockar APIs externas SEMPRE, bancos NUNCA (usar testcontainers)
# DADOS DE TESTE: nunca usar dados reais de pessoas — gerar dados fictícios
```

### B5.3. Dados de teste (fixtures)

```python
# libs/ariranha-common/tests/conftest.py
# Dados fictícios para testes — NUNCA dados reais

import pytest

CNPJ_VALIDO = "11222333000181"
CNPJ_INVALIDO = "00000000000000"
CPF_FICTICIO = "52998224725"     # CPF válido mas fictício (gerado)

EMPRESA_FIXTURE = {
    "cnpj": CNPJ_VALIDO,
    "razao_social": "CONSTRUTORA TESTE LTDA",
    "nome_fantasia": "TESTE CONSTRUÇÕES",
    "situacao_cadastral": "ATIVA",
    "data_abertura": "2020-01-15",
    "cnae_principal": "4120400",  # Construção de edifícios
    "municipio_ibge": "4115200",  # Maringá-PR
    "uf": "PR",
    "capital_social": 100000.00,
}

SOCIO_FIXTURE = {
    "nome": "MARIA DA SILVA TESTE",
    "cpf_masked": "***234.567-**",
    "qualificacao": "49",  # Sócio-Administrador
    "data_entrada": "2020-01-15",
}

DIARIO_TEXTO_FIXTURE = """
PREFEITURA MUNICIPAL DE TESTE
DIÁRIO OFICIAL - EDIÇÃO Nº 1234 - 15/05/2026

DISPENSA DE LICITAÇÃO Nº 047/2026
PROCESSO: 2026/05/00123
OBJETO: Aquisição de material de limpeza para as escolas municipais.
CONTRATADA: DISTRIBUIDORA TESTE LTDA - CNPJ 11.222.333/0001-81
VALOR GLOBAL: R$ 89.500,00 (oitenta e nove mil e quinhentos reais)
FUNDAMENTO LEGAL: Art. 75, inciso II, da Lei nº 14.133/2021
"""
```

---

## B6. PROTOCOLO DE GIT E VERSIONAMENTO

### B6.1. Estratégia de branches

```
main              ← Sempre deployável. Só recebe merges de release branches.
  │
  ├── develop     ← Branch de integração. PRs dos módulos vão para cá.
  │     │
  │     ├── feat/ingestor-cnpj          ← Feature branch
  │     ├── feat/nlp-regex-layer        ← Feature branch
  │     ├── fix/parser-tika-encoding    ← Bug fix
  │     ├── chore/upgrade-neo4j-5.x     ← Manutenção
  │     └── docs/adr-003-python312      ← Documentação
  │
  └── release/v0.1.0   ← Preparação de release (branch de main)
```

### B6.2. Convenção de commits (Conventional Commits)

```
<tipo>(<escopo>): <descrição curta>

[corpo opcional]

[footer opcional]

# Tipos permitidos:
feat     → Nova funcionalidade
fix      → Correção de bug
docs     → Documentação
style    → Formatação (sem mudança de lógica)
refactor → Refatoração (sem mudança de comportamento)
test     → Adição/correção de testes
chore    → Manutenção (deps, CI, configs)
perf     → Melhoria de performance

# Escopos = nome do módulo ou lib:
# common, db, entities, ingestor-cnpj, nlp-pipeline, graph-builder,
# alert-service, api, dashboard, infra

# Exemplos:
feat(ingestor-cnpj): adicionar parser de arquivo de sócios
fix(common): corrigir validação de CNPJ com dígito verificador errado
docs(adr): ADR-004 decisão sobre entity resolution
chore(infra): atualizar Terraform AWS provider para 5.x
test(nlp-pipeline): adicionar fixtures de diários de Maringá
```

### B6.3. Regras de Pull Request

```markdown
## Checklist de PR (template .github/PULL_REQUEST_TEMPLATE.md)

### Descrição
<!-- O que este PR faz e por quê -->

### Tipo de mudança
- [ ] feat: Nova funcionalidade
- [ ] fix: Correção de bug
- [ ] refactor: Refatoração
- [ ] docs: Documentação
- [ ] chore: Manutenção

### Checklist obrigatório
- [ ] Testes unitários adicionados/atualizados
- [ ] Testes passando localmente (`make test`)
- [ ] Linting passando (`make lint`)
- [ ] Type checking passando (`make typecheck`)
- [ ] Documentação atualizada (se aplicável)
- [ ] Nenhum segredo no código
- [ ] Nenhum dado pessoal real nos testes
- [ ] ADR criado (se decisão arquitetural nova)

### Como testar
<!-- Passos para um revisor testar esta mudança -->
```

---

## B7. PROTOCOLO DE CONFIGURAÇÃO E VARIÁVEIS DE AMBIENTE

### B7.1. Arquivo .env.example

```bash
# ================================================================
# ARIRANHA — Variáveis de Ambiente
# Copie para .env e preencha com valores reais.
# NUNCA commite o .env — apenas o .env.example.
# ================================================================

# --- Ambiente ---
ARIRANHA_ENV=development  # development | staging | production
ARIRANHA_DEBUG=true
ARIRANHA_LOG_LEVEL=INFO   # DEBUG | INFO | WARNING | ERROR

# --- Neo4j ---
ARIRANHA_NEO4J_URI=bolt://localhost:7687
ARIRANHA_NEO4J_USER=neo4j
ARIRANHA_NEO4J_PASSWORD=changeme
ARIRANHA_NEO4J_DATABASE=ariranha

# --- PostgreSQL ---
ARIRANHA_POSTGRES_URI=postgresql://ariranha:changeme@localhost:5432/ariranha_ops

# --- OpenSearch ---
ARIRANHA_OPENSEARCH_URI=http://localhost:9200

# --- Redis ---
ARIRANHA_REDIS_URI=redis://localhost:6379/0

# --- APIs externas ---
ARIRANHA_TRANSPARENCIA_API_KEY=sua-chave-aqui
ARIRANHA_OPENAI_API_KEY=sua-chave-aqui
ARIRANHA_OPENAI_MODEL=gpt-5-nano

# --- Segurança LGPD ---
ARIRANHA_CPF_SALT=gere-um-salt-aleatorio-de-32-bytes
ARIRANHA_FERNET_KEY=gere-com-cryptography.fernet.Fernet.generate_key()

# --- S3 / MinIO ---
ARIRANHA_S3_BUCKET=ariranha-data-lake
ARIRANHA_S3_ENDPOINT=http://localhost:9000  # MinIO local
ARIRANHA_S3_ACCESS_KEY=minioadmin
ARIRANHA_S3_SECRET_KEY=minioadmin
```

### B7.2. Carregamento de configuração (padrão)

```python
# libs/ariranha-common/src/ariranha_common/config.py
"""
Configuração centralizada do Ariranha.
Todo módulo importa: from ariranha_common.config import settings
"""
from pydantic_settings import BaseSettings


class AriranhaSettings(BaseSettings):
    """Configuração carregada de variáveis de ambiente."""

    model_config = {"env_prefix": "ARIRANHA_"}

    # Ambiente
    env: str = "development"
    debug: bool = False
    log_level: str = "INFO"

    # Neo4j
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "changeme"
    neo4j_database: str = "ariranha"

    # PostgreSQL
    postgres_uri: str = "postgresql://ariranha:changeme@localhost:5432/ariranha_ops"

    # OpenSearch
    opensearch_uri: str = "http://localhost:9200"

    # Redis
    redis_uri: str = "redis://localhost:6379/0"

    # APIs externas
    transparencia_api_key: str = ""
    openai_api_key: str = ""
    openai_model: str = "gpt-5-nano"

    # Segurança
    cpf_salt: str = "CONFIGURE-ME"
    fernet_key: str = "CONFIGURE-ME"

    # S3
    s3_bucket: str = "ariranha-data-lake"
    s3_endpoint: str | None = None
    s3_access_key: str = ""
    s3_secret_key: str = ""


settings = AriranhaSettings()
```

---

## B8. PROTOCOLO DE DOCUMENTAÇÃO

### B8.1. Architecture Decision Records (template)

```markdown
# ADR-NNN: Título da decisão

## Status
Proposta | Aceita | Substituída por ADR-XXX | Obsoleta

## Contexto
O que motiva esta decisão? Qual problema estamos resolvendo?

## Opções consideradas
1. **Opção A** — Descrição. Prós: ... Contras: ...
2. **Opção B** — Descrição. Prós: ... Contras: ...
3. **Opção C** — Descrição. Prós: ... Contras: ...

## Decisão
Escolhemos a Opção X porque...

## Consequências
### Positivas
- ...
### Negativas
- ...
### Riscos
- ...

## Referências
- Links para artigos, benchmarks, docs que influenciaram a decisão
```

### B8.2. ADRs que devem ser criados na Fase 0

| ADR | Título | Resumo |
|---|---|---|
| ADR-001 | Monorepo com módulos independentes | Por que monorepo e não polyrepo |
| ADR-002 | Neo4j como banco de grafos | Por que Neo4j e não TigerGraph/Neptune |
| ADR-003 | Python 3.12 como linguagem primária | Por que Python e não Go/Rust/Java |
| ADR-004 | Estratégia de tratamento de CPF | Hash + encrypt + mask para LGPD |
| ADR-005 | Apache Airflow para orquestração | Por que Airflow e não Prefect/Dagster |
| ADR-006 | BERTimbau para NER em português | Por que BERTimbau e não spaCy/Flair |
| ADR-007 | OpenAI GPT-5 Nano como LLM primário | Por que GPT-5 Nano e não Sabiá/Claude |
| ADR-008 | Licença fechada (proprietária) | Estratégia de proteção inicial |
| ADR-009 | Conventional Commits + SemVer | Padronização de versionamento |
| ADR-010 | Entity resolution com Senzing | Por que Senzing e não dedupe/Zingg |

---

## B9. DOCKER COMPOSE PARA DESENVOLVIMENTO LOCAL

A stack inteira roda localmente via Docker Compose. Os serviços são divididos em dois grupos:

1. **Infraestrutura** — bancos de dados e serviços de suporte (sempre ligados)
2. **Aplicação** — módulos Python do Ariranha, cada um em seu container com uv

Todos os módulos Python usam uma **imagem base compartilhada** (`ariranha-base`) construída com Docker + uv. Isso garante que o ambiente local é idêntico ao de produção e que a migração para AWS ECS/EKS é trivial — basta trocar o `docker-compose.yml` por task definitions / manifests K8s.

### B9.1. Dockerfile base Python (Docker + uv)

```dockerfile
# infra/docker/base-python/Dockerfile
# Imagem base compartilhada por todos os módulos Python do Ariranha.
# Usa uv para gerenciamento de dependências — rápido e reprodutível.

FROM python:3.12-slim AS base

# Instalar uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Configurar uv para não criar virtualenvs dentro do container
ENV UV_SYSTEM_PYTHON=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Usuário não-root
RUN groupadd --gid 1000 ariranha && \
    useradd --uid 1000 --gid ariranha --shell /bin/bash --create-home ariranha

WORKDIR /app

# Copiar workspace root e libs compartilhadas primeiro (cache de camadas)
COPY pyproject.toml uv.lock ./
COPY libs/ libs/

# Instalar dependências das libs compartilhadas
RUN uv sync --no-dev --no-install-project

# Módulos copiam seu código sobre esta base
# COPY modules/<nome>/ modules/<nome>/
# RUN uv sync --no-dev

USER ariranha
```

### B9.2. Docker Compose completo

```yaml
# docker-compose.yml (raiz do projeto)
# Stack completa do Ariranha para desenvolvimento local.
# Executar: docker compose up -d
# Arquitetura: cada serviço é um container isolado, pronto para deploy em AWS ECS/EKS.

x-ariranha-base: &ariranha-base
  build:
    context: .
    dockerfile: infra/docker/base-python/Dockerfile
  env_file: .env
  restart: unless-stopped
  networks:
    - ariranha-net

services:
  # ================================================================
  # INFRAESTRUTURA — Bancos de dados e serviços de suporte
  # ================================================================

  neo4j:
    image: neo4j:5-community
    container_name: ariranha-neo4j
    ports:
      - "7474:7474"   # Browser UI
      - "7687:7687"   # Bolt protocol
    environment:
      NEO4J_AUTH: neo4j/${ARIRANHA_NEO4J_PASSWORD:-ariranha-dev-password}
      NEO4J_PLUGINS: '["graph-data-science"]'
      NEO4J_server_memory_heap_initial__size: 512m
      NEO4J_server_memory_heap_max__size: 2g
      NEO4J_server_memory_pagecache_size: 1g
    volumes:
      - neo4j-data:/data
      - neo4j-logs:/logs
    healthcheck:
      test: ["CMD", "neo4j", "status"]
      interval: 10s
      timeout: 10s
      retries: 5
    networks:
      - ariranha-net

  postgres:
    image: postgis/postgis:16-3.4
    container_name: ariranha-postgres
    ports:
      - "5432:5432"
    environment:
      POSTGRES_DB: ariranha_ops
      POSTGRES_USER: ariranha
      POSTGRES_PASSWORD: ${ARIRANHA_POSTGRES_PASSWORD:-ariranha-dev-password}
    volumes:
      - postgres-data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ariranha"]
      interval: 5s
      timeout: 5s
      retries: 5
    networks:
      - ariranha-net

  opensearch:
    image: opensearchproject/opensearch:2.12.0
    container_name: ariranha-opensearch
    ports:
      - "9200:9200"
    environment:
      discovery.type: single-node
      DISABLE_SECURITY_PLUGIN: "true"
      OPENSEARCH_JAVA_OPTS: "-Xms512m -Xmx512m"
    volumes:
      - opensearch-data:/usr/share/opensearch/data
    healthcheck:
      test: ["CMD-SHELL", "curl -sf http://localhost:9200/_cluster/health | grep -qE 'green|yellow'"]
      interval: 10s
      timeout: 10s
      retries: 5
    networks:
      - ariranha-net

  redis:
    image: redis:7-alpine
    container_name: ariranha-redis
    ports:
      - "6379:6379"
    volumes:
      - redis-data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 5s
      retries: 5
    networks:
      - ariranha-net

  minio:
    image: minio/minio:latest
    container_name: ariranha-minio
    ports:
      - "9000:9000"   # S3 API
      - "9001:9001"   # Console UI
    environment:
      MINIO_ROOT_USER: ${ARIRANHA_S3_ACCESS_KEY:-minioadmin}
      MINIO_ROOT_PASSWORD: ${ARIRANHA_S3_SECRET_KEY:-minioadmin}
    command: server /data --console-address ":9001"
    volumes:
      - minio-data:/data
    healthcheck:
      test: ["CMD", "mc", "ready", "local"]
      interval: 10s
      timeout: 10s
      retries: 5
    networks:
      - ariranha-net

  # ================================================================
  # APLICACAO — Módulos Python do Ariranha (cada um em container)
  # Todos usam a imagem base com uv + libs compartilhadas.
  # Em produção, cada serviço vira uma task ECS ou pod K8s separado.
  # ================================================================

  api:
    <<: *ariranha-base
    container_name: ariranha-api
    build:
      context: .
      dockerfile: modules/api/Dockerfile
    ports:
      - "8000:8000"
    command: uv run uvicorn ariranha_api.main:app --host 0.0.0.0 --port 8000 --reload
    volumes:
      - ./modules/api:/app/modules/api    # Hot reload em dev
      - ./libs:/app/libs                   # Hot reload libs
    depends_on:
      neo4j:
        condition: service_healthy
      postgres:
        condition: service_healthy
      opensearch:
        condition: service_healthy
      redis:
        condition: service_healthy

  alert-service:
    <<: *ariranha-base
    container_name: ariranha-alert-service
    build:
      context: .
      dockerfile: modules/alert-service/Dockerfile
    command: uv run python -m ariranha_alert_service.worker
    volumes:
      - ./modules/alert-service:/app/modules/alert-service
      - ./libs:/app/libs
    depends_on:
      neo4j:
        condition: service_healthy
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy

  ingestor-cnpj:
    <<: *ariranha-base
    container_name: ariranha-ingestor-cnpj
    build:
      context: .
      dockerfile: modules/ingestor-cnpj/Dockerfile
    command: uv run python -m ariranha_ingestor_cnpj.main
    volumes:
      - ./modules/ingestor-cnpj:/app/modules/ingestor-cnpj
      - ./libs:/app/libs
      - ./data:/app/data                   # Dados CNPJ baixados
    depends_on:
      neo4j:
        condition: service_healthy
      postgres:
        condition: service_healthy
    profiles:
      - ingestors                          # Sobe só com: docker compose --profile ingestors up

  ingestor-diarios:
    <<: *ariranha-base
    container_name: ariranha-ingestor-diarios
    build:
      context: .
      dockerfile: modules/ingestor-diarios/Dockerfile
    command: uv run scrapy crawl curitiba
    volumes:
      - ./modules/ingestor-diarios:/app/modules/ingestor-diarios
      - ./libs:/app/libs
    depends_on:
      opensearch:
        condition: service_healthy
      minio:
        condition: service_healthy
    profiles:
      - ingestors

  nlp-pipeline:
    <<: *ariranha-base
    container_name: ariranha-nlp-pipeline
    build:
      context: .
      dockerfile: modules/nlp-pipeline/Dockerfile
    command: uv run python -m ariranha_nlp_pipeline.worker
    volumes:
      - ./modules/nlp-pipeline:/app/modules/nlp-pipeline
      - ./libs:/app/libs
    depends_on:
      opensearch:
        condition: service_healthy
      redis:
        condition: service_healthy
    profiles:
      - nlp

  graph-builder:
    <<: *ariranha-base
    container_name: ariranha-graph-builder
    build:
      context: .
      dockerfile: modules/graph-builder/Dockerfile
    command: uv run python -m ariranha_graph_builder.main
    volumes:
      - ./modules/graph-builder:/app/modules/graph-builder
      - ./libs:/app/libs
    depends_on:
      neo4j:
        condition: service_healthy
    profiles:
      - graph

  # ================================================================
  # FRONTEND — Dashboard e app cidadao (futuro)
  # ================================================================

  dashboard:
    image: node:20-alpine
    container_name: ariranha-dashboard
    working_dir: /app
    ports:
      - "3000:3000"
    command: sh -c "npm install && npm run dev"
    volumes:
      - ./frontend/dashboard:/app
    depends_on:
      - api
    profiles:
      - frontend
    networks:
      - ariranha-net

volumes:
  neo4j-data:
  neo4j-logs:
  postgres-data:
  opensearch-data:
  redis-data:
  minio-data:

networks:
  ariranha-net:
    driver: bridge
    name: ariranha-net
```

### B9.3. Dockerfile de módulo (exemplo: api)

Cada módulo tem seu próprio Dockerfile que estende a imagem base:

```dockerfile
# modules/api/Dockerfile
FROM ariranha-base AS base

# Copiar código do módulo
COPY modules/api/ modules/api/

# Instalar dependências do módulo
RUN uv sync --no-dev

EXPOSE 8000
USER ariranha
CMD ["uv", "run", "uvicorn", "ariranha_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### B9.4. Profiles do Docker Compose

Os serviços de aplicação usam **profiles** para controlar o que sobe:

```bash
# Só infraestrutura (dev básico, testes)
docker compose up -d

# Infra + API + alert-service (serviços core)
docker compose up -d api alert-service

# Infra + ingestores (pipeline de dados)
docker compose --profile ingestors up -d

# Infra + NLP pipeline
docker compose --profile nlp up -d

# Tudo (completo)
docker compose --profile ingestors --profile nlp --profile graph --profile frontend up -d
```

---

## B10. MAKEFILE — COMANDOS PADRONIZADOS

```makefile
# Makefile raiz do projeto Ariranha
# Todos os comandos rodam via Docker — não é necessário instalar Python localmente.
# uv é usado DENTRO dos containers para gerenciamento de dependências.

.PHONY: help setup build up down lint test typecheck format seed migrate logs

# Container de desenvolvimento para executar comandos Python
DEV_RUN = docker compose run --rm --no-deps api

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
	docker compose build

up:  ## Sobe infraestrutura (Neo4j, Postgres, OpenSearch, Redis, MinIO)
	docker compose up -d neo4j postgres opensearch redis minio
	@echo "Aguardando servicos ficarem saudaveis..."
	@sleep 15
	@echo "Servicos rodando."

up-api:  ## Sobe infraestrutura + API
	$(MAKE) up
	docker compose up -d api

up-all:  ## Sobe todos os servicos (infra + app + ingestors + nlp + graph)
	docker compose --profile ingestors --profile nlp --profile graph --profile frontend up -d

down:  ## Para todos os containers
	docker compose --profile ingestors --profile nlp --profile graph --profile frontend down

logs:  ## Mostra logs de todos os containers
	docker compose logs -f

# ---- QUALIDADE (executam dentro do container) ----
lint:  ## Executa linter em todo o código Python
	$(DEV_RUN) uv run ruff check .

format:  ## Formata todo o código Python
	$(DEV_RUN) uv run ruff format .
	$(DEV_RUN) uv run ruff check --fix .

typecheck:  ## Executa verificação de tipos
	$(DEV_RUN) uv run mypy libs/ modules/

test:  ## Executa todos os testes (com infra rodando)
	docker compose run --rm api uv run pytest -x --tb=short

test-cov:  ## Testes com cobertura
	docker compose run --rm api uv run pytest --cov=libs --cov=modules --cov-report=html

# ---- BANCO DE DADOS ----
migrate:  ## Aplica migrações do PostgreSQL
	docker compose run --rm api uv run alembic upgrade head

seed:  ## Popula bancos com dados de exemplo para desenvolvimento
	docker compose run --rm api uv run python scripts/seed-neo4j.py
	docker compose run --rm api uv run python scripts/seed-postgres.py
	@echo "Dados de exemplo carregados."

neo4j-schema:  ## Aplica constraints e índices no Neo4j
	docker compose run --rm api uv run python scripts/apply-neo4j-schema.py

# ---- DADOS ----
download-cnpj:  ## Baixa dados de CNPJ da Receita Federal
	docker compose run --rm ingestor-cnpj bash scripts/download-cnpj.sh

download-ceis:  ## Baixa dados CEIS/CNEP do Portal da Transparência
	docker compose run --rm api bash scripts/download-ceis.sh

# ---- CI ----
ci:  ## Executa pipeline completo de CI (lint + typecheck + test)
	$(MAKE) lint
	$(MAKE) typecheck
	$(MAKE) test

# ---- SHELL ----
shell:  ## Abre shell interativo no container de dev
	docker compose run --rm api bash
```

---

## B11. CHECKLIST DE ENTREGAS DA FASE 0

Todas as entregas abaixo devem estar completas antes de iniciar a Fase 1.

```
SEMANA 1-2: Fundação
[ ] Repositório GitHub criado com estrutura completa de diretórios
[ ] README.md com descrição do projeto, como rodar, e link para docs
[ ] CONTRIBUTING.md com guia de contribuição
[ ] LICENSE com texto da licença escolhida
[ ] SECURITY.md com política de segurança
[ ] .gitignore configurado para Python + Node + IDEs
[ ] .pre-commit-config.yaml com hooks: ruff, detect-secrets, trailing-whitespace
[ ] pyproject.toml raiz com configuração de workspace uv
[ ] ruff.toml com todas as regras
[ ] Makefile com todos os comandos documentados
[ ] docker-compose.dev.yml testado e funcional (make up)
[ ] .env.example com todas as variáveis documentadas

SEMANA 3-4: Bibliotecas compartilhadas
[ ] libs/ariranha-common implementado e testado:
    [ ] types.py com tipos Pydantic (CNPJ, CPF, AlertScore, etc)
    [ ] constants.py com constantes do domínio
    [ ] exceptions.py com exceções customizadas
    [ ] logging.py com config structlog
    [ ] config.py com AriranhaSettings
    [ ] utils/cnpj.py com validação e formatação
    [ ] utils/text.py com normalização PT-BR
    [ ] utils/date.py com parsing de datas brasileiras
    [ ] utils/money.py com parsing de valores monetários
    [ ] Cobertura de testes >90%
[ ] libs/ariranha-db implementado e testado:
    [ ] neo4j_client.py com connection pool, retry, health check
    [ ] postgres_client.py com SQLAlchemy async
    [ ] opensearch_client.py com retry
    [ ] redis_client.py com retry
    [ ] Testes de integração com testcontainers

SEMANA 5-6: Entity resolution + schema de dados
[ ] libs/ariranha-entities implementado e testado:
    [ ] normalizers.py (nomes PT-BR, endereços, etc)
    [ ] matchers.py (matching exato e fuzzy)
    [ ] resolver.py (pipeline de resolução)
    [ ] Testes com dados fictícios representativos
[ ] Schema Neo4j aplicado e documentado (constraints + índices)
[ ] Schema PostgreSQL aplicado via Alembic (migrações versionadas)
[ ] Índices OpenSearch criados
[ ] Script de seed com dados fictícios para dev local

SEMANA 7-8: CI/CD + infraestrutura
[ ] GitHub Actions CI: lint + typecheck + test em todo PR
[ ] GitHub Actions Security: Trivy + Bandit semanal
[ ] Terraform para ambiente dev configurado (se cloud escolhida)
[ ] ADRs 001-010 escritos e aprovados
[ ] Script download-cnpj.sh funcional (baixa, descomprime, valida)
[ ] Script download-ceis.sh funcional
[ ] Módulo ingestor-cnpj esqueleto criado (parser básico funcional)
[ ] Módulo graph-builder esqueleto criado (importa dados de seed no Neo4j)

SEMANA 9-10: Integração e validação
[ ] make setup funciona do zero em máquina limpa (com Docker)
[ ] make ci passa sem erros
[ ] Dados de seed carregados e consultáveis:
    [ ] Neo4j: ~100 empresas fictícias com sócios, consultáveis via Cypher
    [ ] PostgreSQL: tabelas criadas, 10 alertas de exemplo
    [ ] OpenSearch: índice criado, 5 diários de exemplo indexados
[ ] Documentação de onboarding (docs/onboarding.md) testada por alguém novo

SEMANA 11-12: Polimento e preparação para Fase 1
[ ] Code review de toda a base de código
[ ] Todos os TODOs resolvidos ou documentados como issues
[ ] Performance baseline: tempo de query Cypher para operações básicas
[ ] Documento de handoff para Fase 1 (o que está pronto, o que falta)
[ ] Retrospectiva documentada: o que funcionou, o que não funcionou
[ ] DECISÃO GO/NO-GO: infraestrutura está pronta para receber dados reais?
```

---

## B12. INSTRUÇÕES PARA A IA DESENVOLVEDORA

### Leia isto antes de escrever qualquer código

1. **Comece sempre pelo teste.** Antes de implementar qualquer função, escreva o teste que valida o comportamento esperado. Se não conseguir escrever o teste, a especificação não está clara — pergunte.

2. **Respeite a estrutura de diretórios.** Cada arquivo tem um lugar definido. Não crie diretórios novos sem justificativa documentada em um ADR.

3. **Use as libs compartilhadas.** Se precisa validar um CNPJ, use `ariranha_common.utils.cnpj`. Se precisa conectar no Neo4j, use `ariranha_db.neo4j_client`. Nunca reimplemente o que já existe em libs/.

4. **Toda configuração vem de variáveis de ambiente.** Nunca hardcode URLs, credenciais, ou parâmetros que podem mudar entre ambientes. Use `from ariranha_common.config import settings`.

5. **Log estruturado, nunca print().** Use `structlog.get_logger(__name__)` e passe contexto como keyword arguments. Nunca logue dados pessoais (CPF, nomes de PF).

6. **Commits pequenos e atômicos.** Um commit = uma mudança lógica. Use Conventional Commits. Se um commit precisa de "e" no título ("feat: adiciona parser **e** corrige validação"), são dois commits.

7. **Docstrings em toda função pública.** Formato Google-style. Inclua Args, Returns, Raises. Se a função é complexa, inclua Example.

8. **Type hints em tudo.** mypy strict mode deve passar. Use `str | None` ao invés de `Optional[str]`. Use Pydantic models para dados estruturados.

9. **Quando em dúvida, pergunte.** Se uma decisão não está coberta por este documento ou pelos ADRs, não assuma — pergunte ao humano. É mais barato perguntar do que refatorar.

10. **O sistema sinaliza suspeitas, nunca acusa.** Isso afeta nomes de variáveis, mensagens de log, e textos de UI. Use "anomalia", "atípico", "score de risco". Nunca "fraude", "corrupção", "crime".

---

*Fim do documento. Quando todos os itens da Parte A estiverem completos, a IA pode iniciar a execução da Parte B seguindo o checklist B11.*
