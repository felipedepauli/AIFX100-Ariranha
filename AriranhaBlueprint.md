# 🦦 ARIRANHA — Blueprint do Sistema Nacional de Monitoramento Anticorrupção

**Versão 1.0 — Março 2026**
**Documento confidencial de planejamento técnico e estratégico**

---

## Filosofia de desenvolvimento

> *"Não tente ferver o oceano. Comece com um copo d'água e prove que funciona."*

O Ariranha será construído em **seis fases incrementais**, cada uma entregando um produto funcional e útil por conta própria. A metáfora é a própria ariranha: nasce pequena num único rio (uma prefeitura), aprende a caçar (pipeline básico), forma família (múltiplos municípios), e eventualmente domina toda a bacia hidrográfica (escala nacional).

A regra de ouro: **nenhuma fase depende do sucesso total da fase anterior**. Se o satélite não funcionar como esperado, o NLP e o grafo continuam operando. Se a cobertura municipal estagnar em 500 municípios, os 500 já justificam o investimento. Cada fase é um produto completo, não um pedaço inútil de um produto futuro.

---

## Visão geral das fases

```
FASE 0 — ALICERCE        [Mês 1–3]     Infraestrutura compartilhada
FASE 1 — FILHOTE         [Mês 2–8]     NLP em 1 município-piloto
FASE 2 — TOCA            [Mês 4–12]    Grafo CNPJ + beneficiários finais
FASE 3 — CARDUME         [Mês 8–15]    Escalar NLP para 200+ municípios
FASE 4 — CAÇA            [Mês 12–20]   Grafo completo + GNNs de conluio
FASE 5 — OLHO            [Mês 14–22]   Verificação por satélite
FASE 6 — MATILHA         [Mês 20–24]   Integração total + plataforma pública
```

O paralelismo é intencional: a Fase 2 começa antes da Fase 1 terminar, porque equipes diferentes trabalham em componentes independentes que compartilham a mesma infraestrutura da Fase 0.

---

## Arquitetura geral do sistema

### Cinco camadas permanentes

O Ariranha é organizado em cinco camadas horizontais que atravessam todas as fases. Cada fase adiciona capacidades a uma ou mais camadas, mas a estrutura nunca muda.

**Camada 1 — Ingestão (o estômago).** Responsável por coletar, normalizar e armazenar dados brutos de todas as fontes. Scrapers de diários oficiais, downloads de CNPJ, chamadas a APIs governamentais, download de imagens de satélite. Tudo chega aqui, é validado, e depositado no Data Lake.

**Camada 2 — Processamento (o cérebro).** Transformação dos dados brutos em informação estruturada. NLP para extração de entidades de texto, ETL para normalização de bases tabulares, resolução de entidades entre bases diferentes (a "Construtora Alpha" do diário oficial é a mesma "CONSTRUTORA ALPHA LTDA" do CNPJ?), e ingestão no grafo Neo4j.

**Camada 3 — Inteligência (o faro).** Algoritmos que detectam anomalias e geram alertas. Regras determinísticas (empresa no CEIS, sobrepreço vs. referência), ML supervisionado (risk-scoring de contratos), detecção de anomalias não-supervisionada (Isolation Forest em gastos), GNNs para conluio, e change detection em imagens de satélite.

**Camada 4 — Conhecimento (a memória).** O grafo Neo4j é o coração persistente do sistema — todas as entidades, relações e alertas vivem aqui. Complementado por PostgreSQL para metadados operacionais, OpenSearch para busca textual, e um Data Warehouse (BigQuery ou Redshift) para analytics agregados.

**Camada 5 — Apresentação (a voz).** Dashboard para auditores, API pública para desenvolvedores e jornalistas, interface web para cidadãos, e sistema de alertas automatizados (email, Telegram, webhooks).

### Diagrama conceitual de fluxo de dados

```
┌─────────────────────────────────────────────────────────────────┐
│                    FONTES DE DADOS EXTERNAS                     │
│  Diários    CNPJ/QSA    ComprasGov    TSE    CEIS    Sentinel-2│
│  Oficiais   Receita     SIASG        Eleições Sanções  ESA     │
└─────┬──────────┬──────────┬──────────┬────────┬─────────┬──────┘
      │          │          │          │        │         │
      ▼          ▼          ▼          ▼        ▼         ▼
┌─────────────────────────────────────────────────────────────────┐
│              CAMADA 1 — INGESTÃO (Apache Airflow)               │
│  Scrapy    Download     API Client   API     API     Sentinelsat│
│  Spiders   Bulk CSV     REST/JSON   Client  Client   /STAC API │
│                                                                 │
│  → Validação → Normalização → Deduplicação → Versionamento     │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     DATA LAKE (S3 / MinIO)                      │
│              Dados brutos + dados processados                   │
│              Particionados por fonte/data/UF                    │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│           CAMADA 2 — PROCESSAMENTO (Workers Python)             │
│                                                                 │
│  NLP Pipeline          ETL Pipeline         CV Pipeline         │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐    │
│  │ Apache Tika  │     │ CNPJ Parser  │     │ Sentinel-2   │    │
│  │ Regex Layer  │     │ ComprasGov   │     │ Preprocessor │    │
│  │ BERTimbau    │     │ TSE Parser   │     │ BIT Model    │    │
│  │ LLM Layer    │     │ CEIS/CNEP    │     │ Change Maps  │    │
│  └──────┬───────┘     └──────┬───────┘     └──────┬───────┘    │
│         │                    │                     │            │
│         ▼                    ▼                     ▼            │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │         ENTITY RESOLUTION (Senzing / dedupe)            │    │
│  │  "Construtora Alpha" = CNPJ 12.345.678/0001-99?        │    │
│  └─────────────────────────────┬───────────────────────────┘    │
└─────────────────────────────────┬───────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│              CAMADA 4 — CONHECIMENTO (Persistência)             │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │   Neo4j      │  │  OpenSearch  │  │  PostgreSQL          │  │
│  │   Grafo de   │  │  Busca       │  │  Metadados, alertas, │  │
│  │   entidades  │  │  textual     │  │  usuários, logs      │  │
│  │   e relações │  │  full-text   │  │                      │  │
│  └──────┬───────┘  └──────────────┘  └──────────────────────┘  │
└─────────┼───────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────┐
│             CAMADA 3 — INTELIGÊNCIA (Detecção)                  │
│                                                                 │
│  Regras               ML Supervisionado      Grafos             │
│  ┌──────────────┐    ┌──────────────┐       ┌──────────────┐   │
│  │ Benford's Law│    │ Risk Scoring │       │ Louvain      │   │
│  │ Sobrepreço   │    │ (XGBoost)    │       │ Leiden       │   │
│  │ CEIS check   │    │ Shell detect │       │ GraphSAGE    │   │
│  │ Conflito int.│    │ (LightGBM)   │       │ GAT          │   │
│  └──────────────┘    └──────────────┘       └──────────────┘   │
│                                                                 │
│                    ┌──────────────┐                              │
│                    │  ALERTAS     │                              │
│                    │  Score 0-100 │                              │
│                    │  + Evidências│                              │
│                    └──────┬───────┘                              │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              CAMADA 5 — APRESENTAÇÃO (Interfaces)               │
│                                                                 │
│  Dashboard Auditor    API Pública      App Cidadão    Alertas   │
│  (React + D3.js)      (FastAPI)        (React/Next)  (Telegram)│
│  Grafos interativos   REST + GraphQL   Busca simples  Email    │
│  Mapas de obras       Docs Swagger     Ranking munic. Webhooks │
└─────────────────────────────────────────────────────────────────┘
```

### Stack tecnológico consolidado

| Camada | Tecnologia | Justificativa |
|---|---|---|
| Orquestração | Apache Airflow | Padrão de mercado para pipelines de dados, DAGs visuais |
| Scraping | Scrapy (Python) | Já usado pelo Querido Diário, maduro e extensível |
| Data Lake | AWS S3 ou MinIO | Barato, escalável, compatível com todas as ferramentas |
| NLP — NER | BERTimbau Large + CRF | Estado da arte em português, open-source, HuggingFace |
| NLP — Compreensão | OpenAI GPT-5 Nano | Custo extremamente baixo (~$0,10/1M input tokens), alta qualidade, API madura |
| NLP — Fallback | Modelos open-source (Llama, BERTimbau) | Hospedáveis em GPU própria se necessário, sem dependência de API |
| Grafo | Neo4j Enterprise | Líder de mercado, GDS com 65+ algoritmos, caso ICIJ provado |
| GNN | PyTorch Geometric | Referência para GNNs, integração com Neo4j via GraphSAGE |
| Busca textual | OpenSearch | Open-source, já usado pelo Querido Diário |
| Banco relacional | PostgreSQL 16 | Robusto, gratuito, extensível (PostGIS para geoespacial) |
| Imagens satélite | Google Earth Engine | Gratuito para pesquisa, petabytes de dados pré-processados |
| Change detection | BIT (PyTorch) | F1≈0,91 em LEVIR-CD, código aberto |
| Entity resolution | Senzing Community | Gratuito, provado em larga escala, usado pelo OCCRP |
| Backend API | FastAPI (Python) | Async, auto-documentação Swagger, tipo-seguro |
| Frontend | Next.js + React | SSR, performance, ecossistema rico |
| Visualização | D3.js + Deck.gl | Grafos interativos + mapas geoespaciais |
| CI/CD | GitHub Actions | Simples, integrado |
| Infra | Docker Compose (local) → AWS ECS/EKS (produção) | Containers portáveis, migração trivial |
| Monitoramento | Grafana + Prometheus | Observabilidade padrão de mercado |
| Fila de mensagens | Redis Streams ou Kafka | Comunicação assíncrona entre módulos |

---

## FASE 0 — ALICERCE
### *Infraestrutura compartilhada + decisões de arquitetura*
**Duração: Mês 1–3 | Equipe: 3–4 pessoas | Custo: R$ 80.000–150.000**

### Objetivo

Montar a fundação sobre a qual todas as fases vão construir. Nenhum dado é processado aqui — o foco é criar a infraestrutura, os pipelines de CI/CD, os schemas de banco, e as convenções de código que todos os módulos vão seguir.

### Entregas concretas

**E0.1 — Repositório monorepo configurado.** Estrutura de diretórios, linting, testes, GitHub Actions rodando. Decisão de monorepo vs. polyrepo (recomendação: monorepo com módulos independentes via workspaces).

```
ariranha/
├── infra/                  # Terraform, Docker Compose, configs
├── libs/                   # Bibliotecas compartilhadas
│   ├── entity-resolution/  # Matching de entidades entre bases
│   ├── cnpj-utils/         # Parser e validador de CNPJ/CPF
│   ├── geo-utils/          # Conversões geoespaciais
│   └── alert-engine/       # Motor de regras e scoring
├── modules/
│   ├── ingestor-diarios/   # Fase 1 — scraping de diários
│   ├── ingestor-cnpj/      # Fase 2 — parser de dados CNPJ
│   ├── ingestor-compras/   # Fase 4 — dados de procurement
│   ├── ingestor-tse/       # Fase 4 — dados eleitorais
│   ├── ingestor-satelite/  # Fase 5 — imagens Sentinel-2
│   ├── nlp-pipeline/       # Fase 1/3 — extração de texto
│   ├── graph-builder/      # Fase 2/4 — construção do grafo
│   ├── graph-analytics/    # Fase 4 — GNNs e comunidades
│   ├── cv-pipeline/        # Fase 5 — change detection
│   ├── alert-service/      # Fase 3+ — geração de alertas
│   └── api/                # Fase 3+ — API pública
├── frontend/
│   ├── dashboard/          # Interface de auditores
│   └── public-app/         # Interface cidadã
├── docs/                   # Documentação técnica
└── tests/                  # Testes de integração end-to-end
```

**E0.2 — Infraestrutura cloud provisionada.** Cluster Kubernetes (EKS ou GKE) com namespace por módulo, bucket S3/MinIO para data lake, instância Neo4j (Community Edition para início), cluster OpenSearch (1 nó para início), PostgreSQL (RDS ou Cloud SQL), Redis para filas.

**E0.3 — Schema do grafo Neo4j definido.** Os 9 tipos de nós e 11+ tipos de relações documentados, com constraints de unicidade, índices, e propriedades obrigatórias. Mesmo que na Fase 0 o grafo esteja vazio, o modelo está pronto para receber dados de qualquer fase.

```cypher
// Constraints fundamentais definidas na Fase 0
CREATE CONSTRAINT empresa_cnpj IF NOT EXISTS
  FOR (e:Empresa) REQUIRE e.cnpj IS UNIQUE;
CREATE CONSTRAINT pessoa_cpf IF NOT EXISTS
  FOR (p:Pessoa) REQUIRE p.cpf IS UNIQUE;
CREATE CONSTRAINT contrato_id IF NOT EXISTS
  FOR (c:Contrato) REQUIRE c.id_contrato IS UNIQUE;
CREATE CONSTRAINT orgao_codigo IF NOT EXISTS
  FOR (o:OrgaoPublico) REQUIRE o.codigo IS UNIQUE;
CREATE CONSTRAINT licitacao_id IF NOT EXISTS
  FOR (l:Licitacao) REQUIRE l.id_licitacao IS UNIQUE;
CREATE CONSTRAINT candidato_id IF NOT EXISTS
  FOR (ca:Candidato) REQUIRE ca.id_tse IS UNIQUE;
CREATE CONSTRAINT sancao_id IF NOT EXISTS
  FOR (s:Sancao) REQUIRE s.id_sancao IS UNIQUE;

// Índices de busca
CREATE INDEX empresa_nome IF NOT EXISTS FOR (e:Empresa) ON (e.razao_social);
CREATE INDEX empresa_municipio IF NOT EXISTS FOR (e:Empresa) ON (e.municipio);
CREATE INDEX pessoa_nome IF NOT EXISTS FOR (p:Pessoa) ON (p.nome);
```

**E0.4 — Pipeline de ingestão genérico.** Um framework Airflow com DAGs parametrizáveis que qualquer módulo de ingestão pode usar: download → validação → normalização → staging → carga. Cada fase implementa seus próprios operadores, mas o esqueleto é compartilhado.

**E0.5 — Biblioteca de entity resolution.** O componente mais crítico e transversal do sistema. Regras de normalização de nomes em português (remoção de diacríticos, padronização de partículas como "da", "de", "dos", "e"), matching exato por CNPJ/CPF, e matching fuzzy por nome + localidade usando Senzing ou dedupe. Esta biblioteca é usada por todos os módulos.

**E0.6 — Sistema de alertas básico.** Modelo de dados para alertas (score 0–100, tipo, evidências, entidades envolvidas, fonte, status), API para criação e consulta, e notificações básicas via email.

**E0.7 — Documentação de ADRs (Architecture Decision Records).** Cada decisão técnica significativa documentada com contexto, opções consideradas, decisão e consequências. Exemplos: "Por que Neo4j e não TigerGraph", "Por que monorepo", "Estratégia de mascaramento de CPF para LGPD".

### Escolha do município-piloto

O município-piloto para a Fase 1 deve atender a quatro critérios: (1) já ter spider no Querido Diário, (2) volume médio de publicações (nem muito pouco, nem capital de estado), (3) disponibilidade de dados de licitação para validação cruzada, e (4) prefeitura com histórico de boa transparência (para ter dados contra os quais validar o sistema, não para facilitar).

Recomendação: uma capital regional do Paraná, Santa Catarina ou São Paulo — estados com boa infraestrutura digital e cobertura pelo Querido Diário.

---

## FASE 1 — FILHOTE
### *NLP pipeline em 1 município-piloto*
**Duração: Mês 2–8 | Equipe: 4–5 pessoas | Custo: R$ 200.000–400.000**

### Objetivo

Provar que é possível extrair dados estruturados de diários oficiais e gerar alertas úteis, operando em um único município. No final desta fase, o sistema deve ser capaz de: ler o diário oficial do dia, extrair todas as compras, contratos e dispensas de licitação, e cruzar automaticamente com dados de CNPJ e CEIS.

### Mês 2–3: Spider + extração de texto

Implementar (ou adaptar do Querido Diário) o spider Scrapy para o município-piloto. Configurar Apache Tika para extração de texto dos PDFs. Indexar no OpenSearch. Resultado: busca full-text funcionando para todos os diários do município.

Entrega: `GET /api/diarios?municipio=piloto&q=dispensa+licitacao` retorna resultados.

### Mês 3–5: Camada de extração estruturada

Implementar as três camadas de NLP em sequência de complexidade crescente.

**Camada regex (semana 1–2).** Padrões para CNPJ, CPF, valores monetários (R$), datas, números de contrato/processo, modalidades de licitação (pregão, concorrência, tomada de preços, convite, dispensa, inexigibilidade), e referências legislativas (Lei nº, Art.). Alta precisão (~98%+), recall variável.

**Camada BERTimbau-NER (semana 3–6).** Fine-tuning do BERTimbau Large com dataset LeNER-Br + anotações customizadas de diários oficiais. Tags: ORGANIZACAO, PESSOA, LEGISLACAO, VALOR, CNPJ, MODALIDADE, OBJETO. O fine-tuning precisa de ~500 documentos anotados — começar anotando manualmente 100 diários do município-piloto (2–3 semanas de trabalho), e usar data augmentation para expandir.

**Camada LLM para contexto (semana 6–10).** Prompts estruturados para GPT-5 Nano (OpenAI) extraírem relações: "Neste trecho do diário oficial, identifique: (1) modalidade de compra, (2) empresa contratada com CNPJ, (3) valor, (4) objeto, (5) fundamento legal, (6) órgão contratante." Usar few-shot prompting com 5–10 exemplos anotados. Output em JSON estruturado.

Entrega: para cada diário processado, um JSON com todas as compras/contratos extraídos.

```json
{
  "municipio": "Município Piloto",
  "data_publicacao": "2026-05-15",
  "atos_extraidos": [
    {
      "tipo": "dispensa_licitacao",
      "numero": "047/2026",
      "objeto": "Aquisição de material de limpeza",
      "valor": 89500.00,
      "empresa_cnpj": "12.345.678/0001-99",
      "empresa_nome": "Distribuidora Alpha Ltda",
      "fundamento_legal": "Art. 75, II, Lei 14.133/2021",
      "orgao": "Secretaria de Administração",
      "confianca_extracao": 0.92
    }
  ]
}
```

### Mês 5–7: Cruzamento básico com CNPJ e CEIS

Implementar o ingestor de dados de CNPJ da Receita Federal (download mensal, parsing do formato fixed-width, carga em PostgreSQL com tabelas de empresas, sócios, CNAEs e municípios). Implementar consultas à API do Portal da Transparência para CEIS/CNEP (empresas sancionadas).

Para cada empresa extraída dos diários oficiais, o sistema automaticamente consulta os sócios (via CNPJ/QSA) e verifica se a empresa ou seus sócios aparecem em listas de sanção.

### Mês 6–8: Motor de regras v1 + dashboard mínimo

Implementar as primeiras regras determinísticas de alerta.

```python
REGRAS_V1 = [
    "empresa_no_ceis",             # Empresa sancionada contratada
    "empresa_recem_criada",        # Criada há menos de 6 meses
    "socio_servidor_publico",      # Sócio é servidor do mesmo município
    "valor_acima_dispensa",        # Valor acima do limite de dispensa
    "multiplas_dispensas_mesma_empresa",  # Fracionamento de compras
    "cnpj_mesmo_endereco_residencial",   # Empresa em endereço de casa
    "zero_funcionarios",           # Empresa sem empregados na RAIS
]
```

Dashboard mínimo em Next.js mostrando: lista de diários processados, extratores em ação, alertas gerados com evidências, e busca por empresa/CNPJ.

### Critério de sucesso da Fase 1

O sistema deve processar diários do município-piloto com taxa de extração ≥85% (85% dos contratos publicados são capturados corretamente), gerar ≥3 alertas plausíveis por mês, e ter zero falsos positivos nas regras determinísticas (empresa no CEIS, valor acima do limite). Se atingir esses números, está pronto para escalar.

---

## FASE 2 — TOCA
### *Grafo CNPJ + módulo de beneficiários finais*
**Duração: Mês 4–12 | Equipe: 3–4 pessoas | Custo: R$ 250.000–500.000**

### Objetivo

Construir o grafo Neo4j com todas as 44 milhões de empresas brasileiras e seus sócios, e implementar o módulo de beneficial ownership que descobre quem realmente controla cada empresa.

### Mês 4–6: Importação massiva do CNPJ

Download dos 20 arquivos ZIP da Receita Federal (~2,3 GB comprimidos, ~85 GB expandidos). Parsing dos arquivos de layout fixo em CSVs com headers Neo4j. Importação via `neo4j-admin database import full`.

O grafo inicial terá dois tipos de nós (Empresa, Pessoa) e um tipo de relação (SOCIO_DE, com propriedades: qualificação, data_entrada, percentual quando disponível).

**Meta**: 44M nós de Empresa + ~20M nós de Pessoa + 27M arestas SOCIO_DE importados em <1 hora.

### Mês 6–8: Traversal de cadeias proprietárias

Implementar queries Cypher para UBO discovery.

```cypher
// Encontrar todos os beneficiários finais (pessoas no topo da cadeia)
MATCH path = (empresa:Empresa {cnpj: $cnpj})<-[:SOCIO_DE*1..10]-(ubo:Pessoa)
WHERE NOT EXISTS { (ubo)<-[:SOCIO_DE]-() }
RETURN ubo.nome, ubo.cpf, length(path) AS profundidade
ORDER BY profundidade

// Detectar propriedade circular
MATCH cycle = (e:Empresa)-[:SOCIO_DE*2..8]->(e)
RETURN cycle

// Encontrar empresas com sócios em comum
MATCH (e1:Empresa)-[:SOCIO_DE]-(p:Pessoa)-[:SOCIO_DE]-(e2:Empresa)
WHERE e1 <> e2
RETURN e1.cnpj, e2.cnpj, p.nome, count(*) AS conexoes
ORDER BY conexoes DESC
```

### Mês 7–10: Indicadores de shell company

Implementar os indicadores de empresa de fachada em três níveis (empresa, rede, comportamento). Treinar modelo LightGBM com features como capital social, idade da empresa, número de funcionários (RAIS), profundidade da cadeia proprietária, número de empresas do mesmo sócio, e CNAE vs. objeto contratado. Integrar SHAP para explicabilidade.

### Mês 9–12: API de consulta de beneficiários

API REST e interface visual para consultar a cadeia proprietária de qualquer CNPJ, com visualização de grafo interativa (D3.js force-directed layout).

Entregas:
- `GET /api/ubo/{cnpj}` — retorna árvore de beneficiários finais
- `GET /api/shell-score/{cnpj}` — retorna score 0–100 de probabilidade de shell company
- `GET /api/rede/{cnpj}?profundidade=3` — retorna subgrafo de empresas conectadas
- Interface visual onde o auditor digita um CNPJ e vê o grafo de propriedade

### Integração com Fase 1

A partir do mês 8, toda empresa extraída dos diários oficiais (Fase 1) é automaticamente enriquecida com dados de beneficial ownership (Fase 2). Os alertas ganham uma nova dimensão: não apenas "empresa contratada está no CEIS", mas "o beneficiário final da empresa contratada é parente do secretário de obras."

---

## FASE 3 — CARDUME
### *Escalar NLP para 200+ municípios*
**Duração: Mês 8–15 | Equipe: 4–6 pessoas | Custo: R$ 300.000–600.000**

### Objetivo

Levar o pipeline NLP provado no município-piloto para centenas de municípios, lidando com a variabilidade de formatos, plataformas e linguagens burocráticas de cada um.

### Estratégia de escalonamento

Não vamos de 1 para 5.570. Vamos de 1 para 10, depois 50, depois 200, depois 500+. Cada salto traz novos desafios.

**1 → 10 municípios (Mês 8–10).** Selecionar 9 municípios adicionais que usam a mesma plataforma de diários do piloto (muitos municípios compartilham plataformas como Diário Oficial dos Municípios, esferas estaduais, ou provedores privados como Sigpub). Adaptar spiders com variações mínimas. Validar taxa de extração em cada um.

**10 → 50 municípios (Mês 10–12).** Abordar as 5 plataformas mais comuns de diários oficiais. Criar templates de spiders reutilizáveis por plataforma. Problema novo: variabilidade de linguagem — a mesma dispensa de licitação é redigida de formas diferentes em cada prefeitura. Solução: expandir o dataset de fine-tuning do BERTimbau com exemplos dos novos municípios, e usar prompting dinâmico no LLM com exemplos do município específico.

**50 → 200+ municípios (Mês 12–15).** Foco em capitais estaduais e municípios com >200 mil habitantes (representam ~60% do PIB municipal). Criar programa de contribuição comunitária para spiders (modelo Querido Diário). Implementar sistema de monitoramento que detecta quando um spider quebra (site mudou de layout) e alerta a equipe.

### Infraestrutura de escala

Migrar de processamento síncrono para fila de mensagens (Redis Streams). Cada diário baixado entra na fila, e workers de NLP consomem em paralelo. Auto-scaling: se a fila cresce, mais workers sobem automaticamente.

```
Spider → Fila de Download → Worker Download → Data Lake
                                                  │
                                                  ▼
                                          Fila de NLP
                                                  │
                                    ┌─────────────┼─────────────┐
                                    ▼             ▼             ▼
                              NLP Worker 1  NLP Worker 2  NLP Worker N
                                    │             │             │
                                    ▼             ▼             ▼
                                        Fila de Cruzamento
                                                  │
                                                  ▼
                                          Enrichment Worker
                                          (CNPJ + CEIS + UBO)
                                                  │
                                                  ▼
                                          Fila de Alertas
                                                  │
                                                  ▼
                                          Alert Engine
```

### Métricas de qualidade contínua

Dashboard de saúde do pipeline mostrando por município: taxa de coleta (% de diários baixados com sucesso), taxa de extração (% de atos capturados vs. amostra manual), taxa de matching (% de CNPJs extraídos que casam com a base da Receita), e tempo médio de processamento. Alertas automáticos quando qualquer métrica cai abaixo do limiar.

---

## FASE 4 — CAÇA
### *Grafo completo de procurement + GNNs*
**Duração: Mês 12–20 | Equipe: 5–7 pessoas | Custo: R$ 500.000–1.000.000**

### Objetivo

Expandir o grafo (que na Fase 2 tinha apenas empresas e sócios) com dados de licitações, contratos, candidatos, doações de campanha e sanções. Implementar GNNs para detecção de conluio em licitações.

### Mês 12–14: Ingestão de ComprasGov + TSE + CEIS

**ComprasGov.** Ingestão via API REST (`compras.dados.gov.br`): licitações, itens, propostas, resultados, contratos, aditivos. Cada licitação vira um nó, conectado a Empresa (BID_ON, com valor da proposta), ao OrgaoPublico (PUBLICADA_POR), e ao Contrato resultante (RESULTOU_EM).

**TSE.** Download dos arquivos de prestação de contas de campanha (CSV). Doações de PJ viram arestas DOOU_PARA entre Empresa e Candidato. Doações de PF viram arestas entre Pessoa e Candidato. Candidatos são nós com partido, cargo, município, situação (eleito/não eleito).

**CEIS/CNEP/CEPIM/CEAF.** Via API do Portal da Transparência. Cada sanção vira um nó de Sanção conectado à Empresa sancionada (SANCIONADA) e ao órgão sancionador (APLICADA_POR).

O grafo completo terá estimados 80–120 milhões de nós e 200–400 milhões de arestas.

### Mês 14–16: Algoritmos de comunidade e centralidade

Rodar algoritmos da biblioteca Graph Data Science do Neo4j sobre o grafo completo.

**Louvain/Leiden** para detectar comunidades de empresas que licitam juntas frequentemente. Cada comunidade recebe um score de suspeição baseado em: percentual de licitações com um único competidor, compartilhamento de sócios entre membros, e concentração geográfica.

**PageRank** para identificar empresas e pessoas que são "hubs" incomuns na rede — um indivíduo que é sócio de 40 empresas que todas licitam com a mesma prefeitura, por exemplo.

**Shortest Path** para encontrar caminhos entre políticos e empresas contratadas, passando por intermediários. "Qual o caminho mais curto entre o Prefeito X e a Empresa Y?"

### Mês 16–20: Graph Neural Networks para conluio

Treinar modelo GAT (Graph Attention Network) para classificar clusters de empresas como "suspeito de conluio" ou "normal". O modelo opera sobre o grafo bipartido licitantes × licitações, onde cada nó de empresa tem features como: número de licitações, taxa de vitória, distribuição de valores, número de sócios, idade, e features de rede (degree, clustering coefficient, community membership).

O desafio: poucos dados rotulados de conluio confirmado. Estratégia: (1) usar os casos conhecidos do CADE (Cerebro) como positivos, (2) usar semi-supervised learning com pseudo-labels gerados pelos algoritmos de comunidade, (3) validar com auditores humanos em ciclos de feedback.

---

## FASE 5 — OLHO
### *Verificação de obras por satélite*
**Duração: Mês 14–22 | Equipe: 3–5 pessoas | Custo: R$ 300.000–700.000**

### Objetivo

Verificar se obras públicas registradas existem fisicamente, usando imagens de satélite e modelos de change detection.

### Mês 14–16: Ingestão de dados de obras georreferenciadas

Integrar três fontes de dados de obras públicas: ObrasGov.br (API com coordenadas), SIMEC/MEC (obras educacionais), e dados de convênios do Transferegov. Padronizar todas em formato GeoJSON com campos: coordenadas, tipo de obra, valor contratado, prazo, percentual declarado de execução, e responsável.

### Mês 16–18: Pipeline de download e processamento de imagens

Implementar pipeline automatizado que, para cada obra georreferenciada, faz o seguinte.

1. Busca na API STAC do Copernicus Data Space as cenas Sentinel-2 que cobrem as coordenadas da obra, em duas janelas temporais: "antes" (6 meses antes do início contratual) e "depois" (data atual ou final do prazo).
2. Filtra cenas com cobertura de nuvens <20% sobre a área de interesse.
3. Recorta patches de 256×256 pixels (2,56×2,56 km) centrados nas coordenadas da obra.
4. Alimenta o par (antes, depois) no modelo BIT de change detection.
5. Gera máscara binária de mudanças e calcula a área total construída/alterada.

### Mês 18–20: Modelo de anomalia contrato × observação

Comparar a área de mudança observada por satélite com a área esperada pelo contrato. Se o contrato diz "construção de escola de 2.000m²" e o satélite não detecta nenhuma mudança significativa (>500m²), sinalizar como "obra possivelmente não executada". Se detecta 500m² onde deveria haver 2.000m², sinalizar como "possível subdimensionamento".

Calibrar limiares com amostra manual de ~100 obras (com verificação in loco ou Google Street View). O modelo deve ter alta precisão (poucos falsos positivos, mesmo que perca alguns casos reais) — é melhor errar para o lado de não alertar do que gerar alarme falso.

### Mês 20–22: Integração com o grafo e escalamento

Cada obra verificada por satélite ganha um nó no grafo Neo4j, conectado ao Contrato, ao OrgaoPublico e à Empresa executora. A observação satelital (mudança detectada sim/não, área estimada) é uma propriedade do nó. Isso permite queries como: "Mostre todas as empresas cujas obras tiveram discrepância >50% entre área contratada e observada."

Escalonamento progressivo: começar com obras >R$ 5 milhões (menor volume, maior impacto), depois obras >R$ 1 milhão, depois todas com coordenadas disponíveis.

---

## FASE 6 — MATILHA
### *Integração total + plataforma pública*
**Duração: Mês 20–24 | Equipe: 6–8 pessoas | Custo: R$ 400.000–800.000**

### Objetivo

Integrar os quatro sistemas num fluxo unificado, construir o dashboard completo para auditores, a API pública para desenvolvedores, e a interface cidadã.

### O fluxo integrado de ponta a ponta

```
Diário oficial publicado
        │
        ▼
Sistema 1 extrai: "Dispensa nº 47, R$ 890K, Construtora Alpha, quadra esportiva"
        │
        ├──────────────────────────────────────────────────────────┐
        │                                                          │
        ▼                                                          ▼
Sistema 7 descobre:                                    Sistema 2 mostra:
"Beneficiário final da                                "Alpha participa de
 Construtora Alpha é                                   cluster com 4 empresas
 sobrinho do secretário                                que vencem 90% das
 de obras"                                             licitações desta
        │                                              prefeitura"
        │                                                          │
        ▼                                                          ▼
    CONFLITO DE INTERESSE                               SUSPEITA DE CONLUIO
    Score: 85/100                                       Score: 72/100
        │                                                          │
        └──────────────────┬───────────────────────────────────────┘
                           │
                           ▼
                 Sistema 3 verifica:
                 "Coordenadas da obra: -25.43, -49.27
                  Imagem Sentinel-2 de 8 meses depois:
                  nenhuma mudança detectada.
                  O terreno continua vazio."
                           │
                           ▼
                  POSSÍVEL OBRA FANTASMA
                  Score: 91/100
                           │
                           ▼
              ┌────────────────────────────┐
              │     DOSSIÊ ARIRANHA        │
              │                            │
              │  Município: XXXXX          │
              │  Score consolidado: 88/100 │
              │                            │
              │  Evidências:               │
              │  • Conflito de interesse   │
              │  • Cluster de conluio      │
              │  • Obra não verificada     │
              │                            │
              │  Entidades envolvidas:     │
              │  • 5 empresas              │
              │  • 3 pessoas               │
              │  • 12 contratos            │
              │                            │
              │  [Ver grafo de relações]   │
              │  [Ver imagem de satélite]  │
              │  [Ver trechos do diário]   │
              │  [Exportar PDF]            │
              └────────────────────────────┘
```

### Dashboard para auditores

Interface profissional com quatro painéis principais.

**Painel de alertas.** Lista priorizada de anomalias detectadas, filtráveis por município, tipo de anomalia, score, e data. Cada alerta é clicável e expande para mostrar evidências completas.

**Painel de grafo.** Visualização interativa do grafo de relações centrada em qualquer entidade (empresa, pessoa, contrato, órgão). Zoom in/out, filtros por tipo de relação, e highlight de caminhos suspeitos.

**Painel de mapa.** Mapa do Brasil com obras verificadas por satélite, coloridas por status: verde (verificada OK), amarelo (discrepância parcial), vermelho (obra não detectada). Clique na obra mostra imagens antes/depois e dados do contrato.

**Painel de municípios.** Ranking de municípios por volume e gravidade de alertas. Evolução temporal. Comparativo entre municípios similares (mesmo porte, região, PIB).

### API pública

Documentação Swagger, autenticação via API key, rate limiting, e endpoints para que jornalistas, pesquisadores e outros desenvolvedores possam consultar os dados.

```
GET  /api/v1/alertas?municipio={ibge}&score_min=70
GET  /api/v1/empresa/{cnpj}/ubo
GET  /api/v1/empresa/{cnpj}/grafo?profundidade=3
GET  /api/v1/empresa/{cnpj}/shell-score
GET  /api/v1/licitacao/{id}/competidores
GET  /api/v1/obra/{id}/satelite
GET  /api/v1/municipio/{ibge}/ranking
GET  /api/v1/busca?q=construtora+alpha
POST /api/v1/webhook  (registrar webhook para alertas)
```

### Interface cidadã

Versão simplificada do dashboard, acessível por qualquer pessoa, sem necessidade de login. Busca por município, empresa ou CNPJ. Ranking dos municípios mais transparentes (e menos transparentes). Possibilidade de "seguir" um município e receber alertas via Telegram quando anomalias forem detectadas.

---

## Equipe e cronograma consolidados

### Evolução da equipe por fase

```
FASE 0  [Mês 1-3]    ████                          4 pessoas
FASE 1  [Mês 2-8]    ░█████████████                 5 pessoas
FASE 2  [Mês 4-12]      ░░████████████████          4 pessoas
FASE 3  [Mês 8-15]            ░░░██████████████      6 pessoas
FASE 4  [Mês 12-20]                 ░░░░████████████████   7 pessoas
FASE 5  [Mês 14-22]                     ░░████████████████ 5 pessoas
FASE 6  [Mês 20-24]                              ░░█████████ 8 pessoas
                      ─────────────────────────────────────────
                      Mês: 1  3  6  9  12  15  18  21  24
Equipe total (pico):                          ~18-20 pessoas
```

### Composição da equipe completa (pico, Fase 4–6)

| Papel | Quantidade | Fases |
|---|---|---|
| Tech Lead / Arquiteto | 1 | Todas |
| Data Engineers | 3 | Todas |
| ML/NLP Engineers | 3 | 1, 3, 4 |
| Graph Specialist | 1 | 2, 4, 6 |
| Computer Vision Engineer | 1 | 5 |
| Backend Developers | 2 | Todas |
| Frontend Developer | 2 | 1, 3, 6 |
| DevOps / SRE | 1 | Todas |
| Domain Expert (auditor/jurista) | 1 | Todas |
| Product Manager | 1 | Todas |
| Designer (UX/UI) | 1 | 3, 6 |
| **Total no pico** | **~18** | |

### Orçamento consolidado

| Fase | Período | Equipe | Infra | Total |
|---|---|---|---|---|
| Fase 0 — Alicerce | Mês 1–3 | R$ 60K | R$ 20K | **R$ 80K** |
| Fase 1 — Filhote | Mês 2–8 | R$ 300K | R$ 40K | **R$ 340K** |
| Fase 2 — Toca | Mês 4–12 | R$ 350K | R$ 100K | **R$ 450K** |
| Fase 3 — Cardume | Mês 8–15 | R$ 450K | R$ 80K | **R$ 530K** |
| Fase 4 — Caça | Mês 12–20 | R$ 700K | R$ 200K | **R$ 900K** |
| Fase 5 — Olho | Mês 14–22 | R$ 400K | R$ 150K | **R$ 550K** |
| Fase 6 — Matilha | Mês 20–24 | R$ 500K | R$ 100K | **R$ 600K** |
| **Total 24 meses** | | **R$ 2,76M** | **R$ 690K** | **R$ 3,45M** |
| Margem de contingência (30%) | | | | **R$ 1,04M** |
| **Total com contingência** | | | | **R$ 4,49M** |

**Nota:** estes valores assumem equipe em regime CLT com salários competitivos para mercado de dados/ML em Curitiba/São Paulo (média R$ 12K–25K/mês por pessoa). Se a equipe for parcialmente voluntária, acadêmica, ou financiada por editais, os custos de pessoal caem significativamente. Licenciamento Neo4j Enterprise (~R$ 500K–1,2M/ano) não está incluso — a versão Community é suficiente para as Fases 0–3 e pode ser migrada depois.

---

## Riscos e mitigações

| Risco | Probabilidade | Impacto | Mitigação |
|---|---|---|---|
| Quebra de APIs governamentais | Alta | Médio | Cache agressivo, downloads em bulk, fallback para datasets offline |
| LGPD usada como escudo | Média | Alto | Privacy by design desde Fase 0, opinião jurídica preventiva, anonimização de CPF |
| Qualidade baixa de OCR em PDFs | Alta | Médio | Múltiplos engines (Tika + Tesseract + LLM), pipeline de correção |
| Neo4j Community insuficiente | Baixa | Alto | Arquitetura permite migrar para Enterprise ou TigerGraph |
| Resistência institucional | Média | Alto | Começar com parceria TCE estadual, publicar resultados acadêmicos |
| Sustentabilidade financeira | Alta | Crítico | Modelo SaaS para TCEs, editais de pesquisa, apoio de fundações internacionais |
| Falsos positivos gerando descrédito | Média | Alto | Score com confiança explícita, revisão humana obrigatória, "suspeita" nunca "acusação" |

---

## Marcos de decisão go/no-go

Três momentos em que a equipe de liderança deve decidir se continua, pivota ou encerra.

**Marco 1 — Final da Fase 1 (Mês 8).** Pergunta: "O pipeline NLP extrai dados com qualidade suficiente?" Se a taxa de extração estiver abaixo de 70% ou os alertas forem inúteis, repensar a abordagem antes de escalar.

**Marco 2 — Final da Fase 3 (Mês 15).** Pergunta: "O sistema com 200+ municípios gera valor real para auditores?" Apresentar resultados a um TCE parceiro e coletar feedback. Se auditores não acharem os alertas úteis, o produto precisa pivotar antes de investir nas Fases 4–5.

**Marco 3 — Final da Fase 5 (Mês 22).** Pergunta: "A verificação por satélite adiciona valor suficiente para justificar o custo?" Se a taxa de detecção for muito baixa (<30% das obras fantasmas conhecidas detectadas), manter o módulo em modo experimental e não investir em escalar.

---

## Princípios inegociáveis

Sete regras que não mudam independente da pressão.

1. **Suspeita, nunca acusação.** O sistema sinaliza anomalias. Quem investiga e conclui são humanos com autoridade legal. A linguagem do sistema é sempre "anomalia detectada", "score de risco elevado", "padrão atípico" — nunca "fraude" ou "corrupção confirmada".

2. **Transparência radical.** O código é open-source. Os algoritmos são documentados. Os critérios de alerta são públicos. Se alguém quiser entender por que foi flagrado, deve ser capaz de ver exatamente quais regras e dados levaram ao alerta.

3. **Privacy by design.** CPFs são hashados em todas as camadas exceto na consulta direta ao grafo por auditores autorizados. Dados pessoais são processados mas nunca expostos na interface pública. Relatórios públicos usam apenas CNPJs e nomes de empresas (dados públicos por natureza).

4. **Falhar rápido, aprender mais rápido.** Se uma fase não funciona, não gastar 6 meses tentando salvar — pivotar ou cortar. O orçamento por fase é limitado justamente para forçar decisões rápidas.

5. **Dados abertos geram dados abertos.** Tudo que o sistema produz a partir de dados públicos é, ele próprio, dado público. Alertas, scores de risco, e grafos de relações são disponibilizados via API aberta.

6. **Sem dependência de fornecedor único.** Toda tecnologia proprietária tem um equivalente open-source mapeado. Se o Neo4j ficar caro, migramos para Apache AGE. Se a OpenAI ficar cara ou indisponível, temos modelos open-source (Llama, etc.). Se o Google Earth Engine cobrar, temos o Copernicus Data Space.

7. **O auditor humano é o herói.** O Ariranha é uma ferramenta que amplifica a capacidade de auditores, jornalistas e cidadãos. Não substitui nenhum deles. O sistema torna o trabalho deles mais eficiente, não obsoleto.

---

*Documento gerado em março de 2026.*
*Projeto Ariranha — Monitoramento Anticorrupção por Inteligência Artificial.*
*Todos os dados utilizados pelo sistema são de fontes públicas e gratuitas.*
