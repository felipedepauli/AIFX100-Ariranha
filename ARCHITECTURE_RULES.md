# Ariranha — Arquitetura e Regras Gerais

Este documento deve ser consultado antes de qualquer tarefa de desenvolvimento.
Ele consolida as decisões arquiteturais, padrões de código e regras invioláveis do projeto.

---

## 1. Princípios inegociáveis

1. **Suspeita, nunca acusação.** O sistema sinaliza anomalias. Use "anomalia detectada", "score de risco elevado", "padrão atípico". Nunca "fraude", "corrupção", "crime". Isso afeta nomes de variáveis, mensagens de log, textos de UI e docstrings.

2. **Transparência radical.** Código open-source. Algoritmos documentados. Critérios de alerta públicos. Qualquer pessoa deve poder entender por que uma entidade foi flagrada.

3. **Privacy by design.** CPFs são hashados/encriptados em todas as camadas. Dados pessoais processados mas nunca expostos na interface pública. Logs nunca contêm CPF em texto claro.

4. **Sem dependência de fornecedor único.** Toda tecnologia proprietária tem um equivalente open-source mapeado (Neo4j → Apache AGE; OpenAI → Llama/modelos open-source; GEE → Copernicus Data Space).

5. **Cada fase é um produto completo.** Nenhuma fase depende do sucesso total da fase anterior. Se um subsistema falhar, os outros continuam operando.

6. **Teste primeiro.** Antes de implementar qualquer função, escreva o teste que valida o comportamento esperado.

---

## 2. Arquitetura do sistema

### 2.1 Cinco camadas horizontais

```text
FONTES EXTERNAS (Diários Oficiais, CNPJ, ComprasGov, TSE, CEIS, Sentinel-2)
       │
       ▼
CAMADA 1 — INGESTAO (Apache Airflow + Scrapy + API clients)
       │
       ▼
DATA LAKE (S3 / MinIO, particionado por fonte/data/UF)
       │
       ▼
CAMADA 2 — PROCESSAMENTO (NLP pipeline, ETL, CV pipeline, Entity Resolution)
       │
       ▼
CAMADA 4 — CONHECIMENTO (Neo4j grafo, PostgreSQL metadados, OpenSearch busca)
       │
       ▼
CAMADA 3 — INTELIGENCIA (Regras, ML supervisionado, GNNs, Change Detection)
       │
       ▼
CAMADA 5 — APRESENTACAO (FastAPI, Next.js dashboard, app cidadao, alertas)
```

### 2.2 Quatro subsistemas

| Sistema | Nome | Funcao | Fase |
| ------- | ---- | ------ | ---- |
| Sistema 1 | Pipeline NLP | Extrai dados de diários oficiais municipais | Fase 1, 3 |
| Sistema 2 | Knowledge Graph | Grafo de contratação pública com 44M+ empresas | Fase 2, 4 |
| Sistema 3 | Verificação Satelital | Valida existência física de obras via Sentinel-2 | Fase 5 |
| Sistema 7 | Beneficial Ownership | Descobre beneficiários finais reais de empresas | Fase 2 |

### 2.3 Regra de comunicação entre módulos

```text
Módulos NUNCA importam uns dos outros diretamente.

Comunicação SEMPRE via:
  1. Banco de dados compartilhado (Neo4j, PostgreSQL, OpenSearch)
  2. Fila de mensagens (Redis Streams)
  3. API HTTP (quando necessário)

Dependências permitidas:
  libs/ariranha-common     ← TODOS os módulos
  libs/ariranha-db         ← Módulos que acessam banco
  libs/ariranha-entities   ← Módulos que fazem entity resolution
```

### 2.4 Ambientes

| Ambiente   | Propósito         | Infra                    | Dados                                    |
| ---------- | ----------------- | ------------------------ | ---------------------------------------- |
| local      | Dev individual    | docker-compose.yml (raiz) | Dados fictícios (seed)                  |
| dev        | Integração CI     | Docker Compose / AWS ECS  | Amostra real (~1%)                      |
| staging    | Pré-produção      | AWS ECS/EKS               | Dados completos de Curitiba-PR          |
| production | Produção          | AWS ECS/EKS               | Todos os dados                          |

---

## 3. Regras de código Python

### 3.1 Ferramentas obrigatórias

- **Versão:** Python 3.12+
- **Gerenciador de pacotes:** uv
- **Formatter:** `ruff format` (line-length = 100)
- **Linter:** `ruff check` (regras: E, W, F, I, N, UP, B, SIM, TCH, RUF, S, PT)
- **Type checker:** mypy (strict mode)
- **Testes:** pytest
- **Logging:** structlog (nunca `print()`)

### 3.2 Ordem de imports

```python
# 1. Standard library
import os
from datetime import datetime

# 2. Terceiros
import httpx
from pydantic import BaseModel

# 3. Libs internas
from ariranha_common.types import CNPJ, AlertScore
from ariranha_db.neo4j_client import Neo4jClient

# 4. Módulo local
from .extractors import RegexExtractor
```

### 3.3 Padrões obrigatórios

- Toda função pública tem type hints completos e docstring Google-style (Args, Returns, Raises)
- `str | None` ao invés de `Optional[str]`
- Keyword-only args após `*` para funções com mais de 2 parâmetros opcionais
- Dados estruturados: Pydantic BaseModel com `frozen=True` por padrão
- Lógica simples: dataclass
- Exceções: sempre customizadas de `ariranha_common.exceptions` (nunca `raise Exception(...)`)
- Configuração: sempre via `from ariranha_common.config import settings` (nunca hardcode)
- Logs estruturados: `structlog.get_logger(__name__)` com kwargs de contexto

### 3.4 Exemplo de referência

```python
import structlog
from pydantic import BaseModel

from ariranha_common.config import settings
from ariranha_common.exceptions import AriranhaCNPJInvalidoError
from ariranha_common.types import CNPJ, AlertScore

logger = structlog.get_logger(__name__)


class ContratoExtraido(BaseModel):
    """Contrato extraído de um diário oficial."""

    model_config = {"frozen": True}

    municipio_ibge: str
    objeto: str
    valor: Decimal | None = None
    empresa_cnpj: CNPJ | None = None
    confianca: float


def calcular_score_risco(
    empresa_cnpj: CNPJ,
    indicadores: list[IndicadorRisco],
    *,
    peso_ceis: float = 1.0,
) -> AlertScore:
    """Calcula o score consolidado de risco para uma empresa.

    Args:
        empresa_cnpj: CNPJ da empresa a avaliar.
        indicadores: Lista de indicadores de risco já computados.
        peso_ceis: Peso do indicador CEIS (default 1.0).

    Returns:
        Score consolidado entre 0 e 100.

    Raises:
        AriranhaCNPJInvalidoError: Se o CNPJ não existe no grafo.
    """
    logger.info("calculando_score", cnpj=empresa_cnpj, n_indicadores=len(indicadores))
    ...
```

---

## 4. Regras de código TypeScript (frontend)

- **Framework:** Next.js 14+ (App Router)
- **Styling:** Tailwind CSS
- **Componentes:** shadcn/ui
- **Estado:** Zustand (local) ou TanStack Query (server state)
- **Formatter:** Prettier
- **Linter:** ESLint (next/core-web-vitals + typescript)
- Componentes em PascalCase, arquivos em kebab-case
- Props sempre tipadas com interface, nunca `any`
- Server Components por padrão, Client Components só quando necessário
- Idioma da interface: português brasileiro

---

## 5. Nomenclatura universal

| Contexto                | Convenção         | Exemplo                           |
| ----------------------- | ----------------- | --------------------------------- |
| Arquivos Python         | snake_case        | `graph_builder.py`                |
| Arquivos TypeScript     | kebab-case        | `alert-card.tsx`                  |
| Classes Python          | PascalCase        | `ContratoExtraido`                |
| Funções Python          | snake_case        | `calcular_score_risco`            |
| Constantes Python       | UPPER_SNAKE_CASE  | `MAX_PROFUNDIDADE_UBO`            |
| Variáveis de ambiente   | UPPER_SNAKE_CASE  | `ARIRANHA_NEO4J_URI`              |
| Tabelas PostgreSQL      | snake_case sing.  | `alerta`, `diario_processado`     |
| Nós Neo4j               | PascalCase sing.  | `Empresa`, `Pessoa`, `Contrato`   |
| Relações Neo4j          | UPPER_SNAKE_CASE  | `SOCIO_DE`, `CONTRATADA_POR`      |
| Índices OpenSearch       | kebab-case        | `diarios-oficiais`, `alertas`     |
| Filas Redis             | kebab-case c/ pfx | `ariranha:fila:nlp`               |
| Branches Git            | tipo/descricao    | `feat/ingestor-cnpj`              |
| Tags Git                | semver            | `v0.1.0`                          |

---

## 6. Banco de dados — Neo4j

### 6.1 Tipos de nós (9)

| Nó            | Chave única        | Fonte principal         |
| ------------- | ------------------ | ----------------------- |
| Empresa       | cnpj               | CNPJ Receita Federal    |
| Pessoa        | id_pessoa (hash)   | QSA Receita Federal     |
| Contrato      | id_contrato        | ComprasGov, diários     |
| Licitacao     | id_licitacao       | ComprasGov              |
| OrgaoPublico  | codigo             | ComprasGov              |
| Candidato     | id_tse             | TSE                     |
| Sancao        | id_sancao          | CEIS/CNEP               |
| Obra          | id_obra            | ObrasGov, SIMEC         |
| Alerta        | id_alerta          | Gerado internamente     |

### 6.2 Tipos de relacionamento (11+)

```text
(Pessoa)-[:SOCIO_DE {qualificacao, data_entrada, percentual?}]->(Empresa)
(Empresa)-[:SOCIO_DE {qualificacao, data_entrada}]->(Empresa)
(Empresa)-[:BID_ON {valor_proposta, classificacao}]->(Licitacao)
(Empresa)-[:CONTRATADA_EM {valor, data}]->(Contrato)
(OrgaoPublico)-[:CELEBROU]->(Contrato)
(OrgaoPublico)-[:PUBLICOU]->(Licitacao)
(Licitacao)-[:RESULTOU_EM]->(Contrato)
(Empresa|Pessoa)-[:DOOU_PARA {valor, ano_eleicao}]->(Candidato)
(Empresa)-[:SANCIONADA {data_inicio, data_fim, motivo}]->(Sancao)
(OrgaoPublico)-[:APLICOU]->(Sancao)
(Contrato)-[:REFERE_SE_A]->(Obra)
(Alerta)-[:ENVOLVE]->(qualquer entidade)
(Alerta)-[:DETECTADO_EM]->(OrgaoPublico)
```

### 6.3 Propriedades do nó Empresa (referência)

```text
.cnpj               STRING  (formato: 12345678000199, sem pontuação)
.razao_social        STRING
.nome_fantasia       STRING?
.natureza_juridica   STRING
.porte               STRING  (MEI, ME, EPP, DEMAIS)
.situacao_cadastral  STRING  (ATIVA, BAIXADA, INAPTA, SUSPENSA, NULA)
.data_abertura       DATE
.cnae_principal      STRING  (código 7 dígitos)
.municipio_ibge      STRING  (código IBGE 7 dígitos)
.uf                  STRING  (2 letras)
.capital_social      FLOAT
.shell_score         FLOAT?  (0-100, computado na Fase 2)
.fonte               STRING
.atualizado_em       DATETIME
```

### 6.4 Queries de referência

```cypher
-- Beneficiários finais (UBO) de uma empresa
MATCH path = (empresa:Empresa {cnpj: $cnpj})<-[:SOCIO_DE*1..10]-(ubo:Pessoa)
WHERE NOT EXISTS { (ubo)<-[:SOCIO_DE]-() }
RETURN ubo.nome, ubo.id_pessoa, length(path) AS profundidade

-- Propriedade circular
MATCH cycle = (e:Empresa)-[:SOCIO_DE*2..8]->(e)
RETURN cycle

-- Empresas com sócios em comum
MATCH (e1:Empresa)-[:SOCIO_DE]-(p:Pessoa)-[:SOCIO_DE]-(e2:Empresa)
WHERE e1 <> e2
RETURN e1.cnpj, e2.cnpj, p.nome, count(*) AS conexoes
ORDER BY conexoes DESC
```

---

## 7. Banco de dados — PostgreSQL

Banco `ariranha_ops` para metadados operacionais. Extensões: uuid-ossp, pgcrypto, postgis.

### Tabelas principais

- `alerta` — Alertas gerados (score 0-100, tipo_alerta enum, status_alerta enum, evidências JSONB)
- `diario_processado` — Controle de pipeline de diários (status: pendente → baixado → extraido → processado → cruzado → finalizado)
- `log_auditoria` — Auditoria de acesso a dados sensíveis (quem, quando, o quê)
- `municipio_monitorado` — Configuração dos municípios com spiders ativos

Migrações versionadas via **Alembic**.

---

## 8. Banco de dados — OpenSearch

Índice `diarios-oficiais` com analyzer `brazilian`. Campos principais: `municipio_ibge` (keyword), `data_publicacao` (date), `conteudo_texto` (text), `atos_extraidos` (nested com tipo, numero, objeto, valor, empresa_cnpj).

---

## 9. Segurança e LGPD

### 9.1 Classificação de dados

| Classificação | Exemplos                                        | Regra                               |
| ------------- | ----------------------------------------------- | ----------------------------------- |
| PUBLICO       | CNPJ, razão social, dados de licitação, sanções | Qualquer acesso                     |
| SENSIVEL      | CPF, nomes de PF, endereços                     | Encriptado em repouso, autenticado  |
| RESTRITO      | API keys, tokens, credenciais                   | Secrets manager, nunca no código    |

### 9.2 Tratamento de CPF — três funções obrigatórias

```python
from ariranha_common.utils.cpf import cpf_hash, cpf_encrypt, cpf_mask

cpf_hash(cpf)      # SHA-256 + salt → PostgreSQL, OpenSearch (busca, dedup)
cpf_encrypt(cpf)    # AES-256/Fernet → Neo4j (acesso auditor autenticado)
cpf_mask(cpf)       # "***456.789-**" → interface pública, logs
```

Nunca armazene ou logue CPF em texto claro. Acesso ao CPF descriptografado requer role `auditor` + log em `log_auditoria`.

### 9.3 Segredos

- `.env.example` com placeholders commitado; `.env` real no `.gitignore`
- Produção: AWS Secrets Manager ou GCP Secret Manager
- Pre-commit hook `detect-secrets` bloqueia commits com segredos
- Containers rodam como non-root
- TLS obrigatório em todas as conexões

### 9.4 APIs externas

- Rate limiting respeitado sempre (Portal Transparência: 90 req/min dia, 300 noite)
- Retry com exponential backoff (1s, 2s, 4s, 8s, max 60s)
- Circuit breaker: 5 falhas consecutivas → pausa de 5 minutos
- Cache agressivo: dados mensais (CNPJ) cachear por 30 dias
- User-Agent: `Ariranha/1.0 (contato@ariranha.org.br)`

---

## 10. Testes

### 10.1 Pirâmide

- **80% unitários** (pytest + mock) — cobertura mínima 80% por módulo
- **15% integração** (pytest + testcontainers) — Neo4j, PostgreSQL, OpenSearch reais em container
- **5% E2E** (Playwright) — ~10 testes por módulo

### 10.2 Regras

- Nomes: `test_<funcao>_<cenario>_<resultado_esperado>`
- Estrutura espelha `src/`
- Fixtures em `conftest.py` do módulo
- Mockar APIs externas SEMPRE; mockar bancos NUNCA (usar testcontainers)
- Nunca usar dados reais de pessoas — gerar dados fictícios
- Rodar localmente: `make test`; CI: `make ci`

---

## 11. Git e versionamento

### 11.1 Branches

```text
main         ← Sempre deployável. Só recebe merges de release branches.
  └── develop     ← Integração. PRs vão para cá.
        ├── feat/descricao
        ├── fix/descricao
        ├── chore/descricao
        └── docs/descricao
```

### 11.2 Conventional Commits

```text
<tipo>(<escopo>): <descrição curta>

Tipos: feat, fix, docs, style, refactor, test, chore, perf
Escopos: common, db, entities, ingestor-cnpj, nlp-pipeline,
         graph-builder, alert-service, api, dashboard, infra

Exemplos:
  feat(ingestor-cnpj): adicionar parser de arquivo de sócios
  fix(common): corrigir validação de CNPJ com dígito verificador errado
  test(nlp-pipeline): adicionar fixtures de diários de Maringá
```

Um commit = uma mudança lógica. Se precisa de "e" no título, são dois commits.

### 11.3 Checklist de PR

- Testes adicionados/atualizados e passando (`make test`)
- Linting passando (`make lint`)
- Type checking passando (`make typecheck`)
- Nenhum segredo no código
- Nenhum dado pessoal real nos testes
- ADR criado se decisão arquitetural nova
- Documentação atualizada se aplicável

---

## 12. Variáveis de ambiente

Todas usam prefixo `ARIRANHA_`. Carregamento centralizado via `ariranha_common.config.settings` (Pydantic BaseSettings).

| Variável                          | Propósito                      |
| --------------------------------- | ------------------------------ |
| `ARIRANHA_ENV`                    | development / staging / prod   |
| `ARIRANHA_DEBUG`                  | true / false                   |
| `ARIRANHA_LOG_LEVEL`              | DEBUG / INFO / WARNING / ERROR |
| `ARIRANHA_NEO4J_URI`              | Conexão Neo4j (bolt://)        |
| `ARIRANHA_NEO4J_USER`             | Usuário Neo4j                  |
| `ARIRANHA_NEO4J_PASSWORD`         | Senha Neo4j                    |
| `ARIRANHA_NEO4J_DATABASE`         | Nome do banco Neo4j            |
| `ARIRANHA_POSTGRES_URI`           | Connection string PostgreSQL   |
| `ARIRANHA_OPENSEARCH_URI`         | URL OpenSearch                 |
| `ARIRANHA_REDIS_URI`              | URL Redis                      |
| `ARIRANHA_TRANSPARENCIA_API_KEY`  | API key Portal Transparência   |
| `ARIRANHA_OPENAI_API_KEY`         | API key OpenAI (GPT-5 Nano)  |
| `ARIRANHA_OPENAI_MODEL`          | Modelo OpenAI (gpt-5-nano)   |
| `ARIRANHA_CPF_SALT`               | Salt para hash de CPF          |
| `ARIRANHA_FERNET_KEY`             | Chave Fernet para encrypt CPF  |
| `ARIRANHA_S3_BUCKET`              | Bucket do Data Lake            |
| `ARIRANHA_S3_ENDPOINT`            | Endpoint S3/MinIO              |

---

## 13. Regras de domínio para a IA

1. **Comece sempre pelo teste.** Se não conseguir escrever o teste, a especificação não está clara — pergunte.
2. **Respeite a estrutura de diretórios.** Não crie diretórios novos sem justificativa em ADR.
3. **Use as libs compartilhadas.** Nunca reimplemente o que já existe em `libs/`.
4. **Commits pequenos e atômicos.** Conventional Commits. Um commit por mudança lógica.
5. **Quando em dúvida, pergunte.** É mais barato perguntar do que refatorar.
6. **Docstrings em toda função pública.** Google-style com Args, Returns, Raises.
7. **Type hints em tudo.** mypy strict deve passar.
8. **Linguagem de suspeita.** "anomalia", "atípico", "score de risco" — nunca "fraude" ou "crime".

---

## 14. ADRs obrigatórias da Fase 0

| ADR     | Título                                    |
| ------- | ----------------------------------------- |
| ADR-001 | Monorepo com módulos independentes        |
| ADR-002 | Neo4j como banco de grafos                |
| ADR-003 | Python 3.12 como linguagem primária       |
| ADR-004 | Estratégia de tratamento de CPF (LGPD)    |
| ADR-005 | Apache Airflow para orquestração          |
| ADR-006 | BERTimbau para NER em português           |
| ADR-007 | OpenAI GPT-5 Nano como LLM primário     |
| ADR-008 | Licença fechada (proprietária)             |
| ADR-009 | Conventional Commits + SemVer             |
| ADR-010 | Entity resolution com Senzing             |

---

## 15. Regras de alerta (motor de regras v1)

```text
empresa_no_ceis                    — Empresa sancionada contratada
empresa_recem_criada               — Criada há menos de 6 meses antes do contrato
socio_servidor_publico             — Sócio é servidor do mesmo município
valor_acima_dispensa               — Valor acima do limite de dispensa de licitação
multiplas_dispensas_mesma_empresa   — Possível fracionamento de compras
cnpj_mesmo_endereco_residencial    — Empresa em endereço residencial
zero_funcionarios                  — Empresa sem empregados na RAIS
conflito_interesse                 — Beneficiário final ligado ao gestor
conluio_licitacao                  — Cluster suspeito de empresas (GNN/Leiden)
obra_nao_detectada                 — Satélite não confirma existência da obra
cadeia_proprietaria_profunda       — Cadeia de propriedade > 5 níveis
propriedade_circular               — Empresa A → B → C → A
```

Score de alerta: 0 (nenhum risco) a 100 (risco máximo). Sempre com evidências e explicação.
