# Quatro sistemas de IA para detecção de corrupção no Brasil

Um pipeline completo de combate à corrupção no Brasil é tecnicamente viável com investimento entre **R$ 10–20 milhões** e prazo de **18–24 meses**, combinando NLP sobre diários oficiais, grafos de contratação pública, verificação por satélite e análise de beneficiários finais. Os quatro sistemas descritos neste relatório exploram bases de dados abertas brasileiras — CNPJ (43,9 milhões de registros), ComprasGov, TSE, CEIS/CNEP e imagens Sentinel-2 gratuitas — usando tecnologias maduras como Neo4j, BERTimbau, Graph Neural Networks e modelos de change detection. Cada sistema ataca um vetor diferente de corrupção: o Sistema 1 minera textos não-estruturados de gazetas municipais; o Sistema 2 conecta entidades em um grafo nacional; o Sistema 3 verifica se obras existem fisicamente; e o Sistema 7 revela quem realmente controla as empresas contratadas. Juntos, formam uma arquitetura de vigilância anticorrupção sem precedentes.

---

## Sistema 1: Pipeline NLP para diários oficiais municipais

### O Querido Diário como fundação técnica

O projeto Querido Diário, da Open Knowledge Brasil, já construiu a infraestrutura básica para coleta de diários oficiais. Tecnicamente, usa **Scrapy** (Python 3+) para raspagem, com spiders customizados por município organizados por estado. O processamento de texto emprega **Apache Tika** para extração de PDFs, com orquestração via **Podman**, metadados em **PostgreSQL** e armazenamento de objetos em **MinIO**. A indexação de texto completo roda em **Elasticsearch/OpenSearch**, e a API pública é construída com **FastAPI + Pydantic**, acessível em `https://queridodiario.ok.org.br/api/docs`.

A cobertura atual é o principal gargalo: apenas **~91 municípios** estão operacionais, atingindo ~49 milhões de pessoas, com **200.000+ arquivos indexados**. O censo do projeto mapeou os 5.570 municípios, identificando **2.226 prontos para coleta** e **597 prontos para raspagem**. Escalar para cobertura total exige criar centenas de spiders adicionais — muitos municípios compartilham plataformas (ex.: portais de associações municipais), o que permite templates reutilizáveis. Os repositórios são open-source sob licença MIT no GitHub (`okfn-brasil/querido-diario`, com **1.314 stars**).

### Modelos NLP para português brasileiro

Para NER (Named Entity Recognition), o **BERTimbau** da NeuralMind/UNICAMP é o modelo mais consolidado. Disponível em duas versões — Base (110M parâmetros) e Large (335M parâmetros) — foi treinado no corpus BrWaC e alcança **estado da arte** em NER no dataset HAREM. O modelo Large com camada CRF é a combinação mais custo-efetiva para extração de entidades em escala, disponível no HuggingFace como `neuralmind/bert-large-portuguese-cased`.

Para tarefas que exigem compreensão contextual mais profunda, o **Sabiá** da Maritaca AI é a opção brasileira mais avançada. O Sabiá-2 Medium rivaliza com GPT-4 em benchmarks brasileiros e custa significativamente menos via MariTalk API (`https://chat.maritaca.ai/api`), com API compatível com OpenAI. O **Sabiá-65B** iguala o GPT-3.5-turbo no benchmark Poeta. Para modelos open-source, o **Llama 3/4** fine-tunado em português (variantes como Cabrita, Bode, Tucano) oferece boa relação custo-benefício quando hospedado em GPUs próprias. O benchmark **PoETa v2** (2025) avaliou 20+ modelos em 40+ tarefas, confirmando que GPT-4 lidera, seguido por Claude e Sabiá-2.

O dataset **LeNER-Br** (Universidade de Brasília, PROPOR 2018) é o principal recurso para treinar NER jurídico em português: 70 documentos anotados com tags de Pessoa, Organização, Legislação e Jurisprudência, em formato CoNLL BIO. O baseline LSTM-CRF alcança **92,53% F1** no nível de token.

### Arquitetura recomendada: pipeline híbrido em três camadas

A abordagem mais eficaz combina três camadas complementares. A **camada regex** extrai campos estruturados com alta precisão: CNPJs (`\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}`), valores monetários (`R\$\s*[\d.,]+`), CPFs, números de contrato e modalidades de licitação (pregão, concorrência, tomada de preços, dispensa, inexigibilidade). A **camada BERTimbau-CRF** identifica entidades nomeadas — organizações, pessoas, locais, referências legislativas — com alta acurácia. A **camada LLM** (Sabiá-2 ou Llama fine-tunado) realiza compreensão contextual, extração de relações e sinalização de anomalias.

### Custos de LLM APIs e infraestrutura cloud

O processamento dos 5.570 municípios gera estimados **10 milhões de tokens/dia** de input (assumindo ~2.000 municípios publicando diariamente, ~5.000 tokens por gazeta). Os custos mensais variam drasticamente por modelo:

| Modelo | Custo mensal estimado |
|---|---|
| GPT-4.1 Nano | **~$54** |
| DeepSeek V3 | **~$147** |
| Claude Haiku | **~$600** |
| GPT-4o | **~$1.350** |
| Llama auto-hospedado (G5.2xlarge AWS) | **~$800–1.500** |

A infraestrutura completa do pipeline — incluindo cluster OpenSearch (3 nós r6g.xlarge, **~$1.600/mês**), instâncias de scraping e processamento, PostgreSQL, GPU para inferência, API servers e armazenamento S3 — totaliza **~$2.500–5.000/mês** com instâncias reservadas e spot. Somando custos de LLM, o investimento total fica entre **$2.700–6.800/mês** ($32.000–82.000/ano).

### APIs governamentais brasileiras para cruzamento de dados

O cruzamento dos dados extraídos usa quatro APIs principais. O **Portal da Transparência** (`https://api.portaldatransparencia.gov.br/`) oferece endpoints para CEIS, CNEP, contratos, licitações e servidores, com rate limit de **90 req/min** (diurno) e **300 req/min** (noturno), autenticação via token gratuito. O **ComprasGov** (`https://dadosabertos.compras.gov.br/swagger-ui/index.html`) expõe dados de licitações e contratos federais via REST/JSON. Para lookup de CNPJ, a **BrasilAPI** e **CNPJ.ws** oferecem consultas gratuitas. O **TSE** (`https://dadosabertos.tse.jus.br/`) disponibiliza dados eleitorais via API CKAN, incluindo prestação de contas de campanha.

### Referências internacionais e equipe necessária

O projeto mais comparável é o **DOZORRO** na Ucrânia, que monitora o sistema ProZorro e já identificou violações em **30.000+ licitações** valendo **~$4 bilhões**, com ML para scoring de risco. O **OpenTender** (EU, projeto DIGIWHIST/Horizon 2020) cobre **72 milhões de contratos** de 42 países com 7 indicadores de risco de corrupção. A **Operation Serenata de Amor** no Brasil (ferramentas Rosie e Jarbas) demonstrou a viabilidade de análise automatizada de gastos públicos brasileiros.

A equipe necessária compreende **9–12 pessoas**: 1 tech lead, 2–3 data engineers, 2 ML/NLP engineers, 1–2 backend developers, 1 DevOps, 1 frontend developer, 0,5–1 especialista de domínio e 1 project manager. O MVP pode ser entregue em **6–8 meses**, com produção em escala total em **12–15 meses**.

---

## Sistema 2: Knowledge Graph Nacional de Contratação Pública

### Neo4j é a escolha ideal para este caso de uso

A comparação entre os quatro bancos de grafos revela trade-offs claros. O **Neo4j** oferece a melhor combinação de ecossistema maduro, linguagem Cypher intuitiva, e a biblioteca Graph Data Science (GDS) com **65+ algoritmos** incluindo Louvain, Leiden, PageRank e detecção de comunidades. É o banco usado pelo ICIJ nos Panama Papers e pelo Dun & Bradstreet para UBO detection. O **TigerGraph** é **17,9x mais rápido** que o Neo4j no benchmark LDBC e **40–337x mais rápido** em queries de 5+ hops, com escalabilidade horizontal superior (testado com **36TB, 73B vértices, 534B arestas**) — ideal se o orçamento permitir. O **Amazon Neptune** integra-se nativamente com o ecossistema AWS mas tem custos de I/O imprevisíveis (variância de **40–200%** no orçamento). O **ArangoDB** é multi-modelo mas menos especializado em analytics de grafos.

Para procurement fraud detection, Neo4j é recomendado pela combinação de maturidade, documentação, casos de uso provados e ecossistema de ferramentas.

### Modelagem do grafo de procurement

O grafo deve conter **9 tipos de nós** — Empresa, Pessoa, Contrato, ÓrgãoPúblico, Licitação, Proposta, Candidato, Doação e Sanção — conectados por **11+ tipos de relacionamentos**: SOCIO_DE, BID_ON, AWARDED_TO, CELEBRADO_POR, CONTRATADA_EM, WORKS_FOR, DONATED_TO, RELATED_TO, SANCTIONED_BY e REPRESENTANTE_LEGAL_DE. Cada nó carrega propriedades densas: uma Empresa inclui CNPJ, razão social, natureza jurídica, porte, situação cadastral, CNAE, município e UF. Relacionamentos carregam qualificação, datas e valores.

O modelo do **ICIJ para os Panama Papers** serve como referência direta: usou nós de Entity, Officer, Intermediary e Address com relacionamentos OFFICER_OF e INTERMEDIARY_OF, cobrindo **~350.000 entidades offshore** em 200+ países. O **OCCRP Aleph** indexa **4,5 bilhões de registros** usando o modelo `followthemoney` para grafos investigativos — disponível open-source no GitHub.

### Importação dos 42M+ registros de CNPJ

A base de CNPJ da Receita Federal contém **43,9 milhões de empresas** (2,34 GB comprimido), **27 milhões de registros de sócios** (417 MB), e **99,4 milhões de CNAEs** (450 MB), totalizando **~85 GB descomprimido**. O download é feito em 20 arquivos ZIP de `https://arquivos.receitafederal.gov.br`. A chave de ligação entre tabelas é o `cnpj_basico` (8 primeiros dígitos).

A importação deve usar `neo4j-admin database import full`, que bypassa a camada transacional e escreve diretamente nos store files. Benchmarks mostram **30M nós + 78M relacionamentos importados em 3 minutos e 8 segundos**. Para o dataset brasileiro (~70M nós + ~27M relacionamentos), estima-se **15–45 minutos** em hardware adequado (mínimo 64 GB RAM, recomendado 128 GB, SSD/NVMe). Os dados devem ser pré-processados de formato fixed-width para CSV com headers Neo4j (`:ID`, `:START_ID`, `:END_ID`, `:TYPE`). Após importação, indexação em CNPJ, CPF e nome leva ~15 minutos por índice.

### Graph Neural Networks para detecção de conluio

Três papers recentes demonstram a eficácia de GNNs para bid rigging. **Imhof, Viklund & Huber (2025)** aplicaram **Graph Attention Networks (GATs)** em 13 mercados de 7 países — incluindo o cartel Petrobras "Clube dos 16" — e alcançaram **80–91% de acurácia**, com transferabilidade cross-market (modelos treinados em um país detectam conluio em outros). **Gomes et al. (2024)** compararam **R-GCN** (Relational Graph Convolutional Networks) com redes feedforward em dados do Brasil, Itália, Japão, Suíça e EUA, demonstrando que GNNs superam NNs tradicionais ao permitir fluxo de informação entre licitações conectadas via message-passing. O **NVIDIA AI Blueprint** usa **GraphSAGE + XGBoost** para detecção de fraude financeira, com hyperparameters: hidden_channels=16, n_hops=1, dropout=0.1.

Para detecção de clusters suspeitos, o **algoritmo de Leiden** (Traag et al., 2019) supera o Louvain clássico ao garantir que comunidades são internamente conectadas, eliminando o "bridge-node problem". Ambos estão disponíveis na biblioteca Neo4j GDS. A aplicação prática identifica clusters de empresas que licitam juntas frequentemente, compartilham sócios/endereços ou têm estruturas de propriedade circular.

### Custos e cronograma

O custo de infraestrutura para um grafo de 100M+ nós varia por opção: **Neo4j AuraDB Business Critical** custa **$2.000–5.000/mês** para instâncias de 256–512 GB; **Neo4j Enterprise auto-gerenciado** sai por **$100K–250K/ano** (licença + infraestrutura); **Amazon Neptune** por **$3.000–6.000/mês**. O desenvolvimento total requer **12–18 meses** com equipe de **10–12 pessoas** (1 graph architect, 2–3 data engineers, 2 ML scientists, 1–2 backend devs, 1 DevOps, 1 frontend dev, 1 domain expert). O orçamento total estimado é **$1,7M–3,4M** para 18 meses, incluindo pessoal, infraestrutura e licenças.

O OCCRP Aleph, como referência, foi desenvolvido de 2016 a 2021 (5+ anos iterativos) e passou por uma reescrita completa em 2024–2025 (~1 ano) para o Aleph Pro.

---

## Sistema 3: Verificação de obras por satélite versus contratos

### Sentinel-2 oferece monitoramento gratuito com resolução de 10 metros

O Sentinel-2 da ESA fornece imagens multiespectrais em **13 bandas** com resolução espacial de **10m** (bandas visíveis + NIR), **20m** (red-edge + SWIR) e **60m** (aerossol + vapor d'água). A resolução temporal é de **5 dias** no equador com a constelação de 3 satélites (Sentinel-2A, 2B e 2C desde 2024). Cada tile cobre ~110×110 km com ~500 MB. Os dados são **totalmente gratuitos** e acessíveis via Copernicus Data Space Ecosystem (`https://dataspace.copernicus.eu/`), que substituiu o antigo SciHub.

A API oferece múltiplos protocolos: **OData** para busca e download, **STAC** para descoberta moderna, **Sentinel Hub** para processamento on-the-fly, **openEO** para processamento cloud, e **S3** para acesso direto. Autenticação via OAuth2 com registro gratuito. As bibliotecas Python incluem `sentinelsat`, `eodag` e o SDK oficial do CDSE.

### Imagens comerciais de alta resolução para casos flagrados

Para verificação detalhada de obras específicas, imagens comerciais são necessárias. O **Maxar WorldView-3** oferece resolução de **30cm** (panchromático) e 1,24m (multiespectral) com preços de **$15/km²** (arquivo 50cm) a **$32,50/km²** (tasking 30cm), pedido mínimo de 25 km². O WorldView Legion (6 satélites, 2024–2025) permite até **15 revisitas/dia**. O **Planet PlanetScope** oferece cobertura quase diária global a **3m** de resolução, com programas acadêmicos de 3.000 km²/mês gratuitos. O **Airbus Pléiades Neo** atinge **30cm** panchromático com produto HD15 de 15cm realçado por IA, a partir de **€18/km²**.

A estratégia ótima é usar Sentinel-2 gratuito para triagem inicial de todos os 5.570 municípios, acionando imagens comerciais apenas para anomalias detectadas.

### Modelos de change detection para construção

O estado da arte em detecção de mudanças usa o **BIT (Bitemporal Image Transformer)** de Chen & Zhan (2021), que codifica imagens bitemporais em tokens semânticos compactos e usa Transformer encoder-decoder com backbone ResNet18, alcançando **F1≈0,91** no dataset LEVIR-CD com 3x menos parâmetros que alternativas convolucionais. Código disponível em `github.com/justchenhao/BIT_CD`. Alternativas incluem **redes Siamesas** (FC-Siam-conc/diff), **ChangeFormer** (hierarchical Transformer), e **U-Net** (vencedora do SpaceNet 2).

O dataset **SpaceNet** oferece **67.000 km²** de imagens VHR com **11M+ footprints** de edifícios e ~20.000 km de rótulos de estradas, hospedado no AWS S3. O LEVIR-CD contém 637 pares de imagens a 0,5m para change detection de edificações.

### Georreferenciamento de obras via ObrasGov API

A API **ObrasGov.br** (`https://api.obrasgov.gestao.gov.br/obrasgov/api/swagger-ui/index.html`) fornece diretamente **coordenadas geográficas** de projetos de investimento em infraestrutura, dados de execução física (percentual de conclusão), e dados financeiros. Acesso público sem autenticação. O **SIMEC** (`https://simec.mec.gov.br/painelObras/`) monitora construções de creches, escolas e quadras esportivas financiadas pelo FNDE, com acesso público por estado/município. O **Transferegov** oferece CSVs com detalhes de convênios em `https://repositorio.dados.gov.br/seges/detru/`.

### O MapBiomas prova que análise satelital em escala nacional é viável

O **MapBiomas** demonstrou que processar imagens de satélite de todo o Brasil é factível: mapeou 37 classes de cobertura do solo de 1985 a 2024 usando **Google Earth Engine** + Landsat/Sentinel-2, com **91,5% de acurácia** no Nível 1 e custo de apenas **$5 milhões para 33 anos de mapas** versus $3 milhões para 1 ano por métodos tradicionais. O GEE é gratuito para pesquisa acadêmica (tiers Community com 150 EECU-horas/mês até Partner com 100.000 EECU-horas/mês); uso comercial custa **$1,33/EECU-hora online** ou **$500/mês** no plano básico.

A empresa norueguesa **Abyrint**, confiável do Banco Mundial, usa imagens de satélite para verificar projetos de desenvolvimento com "rastreamento bidirecional" — do ativo físico aos registros financeiros e vice-versa — identificando "projetos fantasma" (registros perfeitos, nenhuma substância física).

### Custos e limitações operacionais

O custo anual total para operação em escala nacional é estimado entre **$61.000–150.000**: Sentinel-2 gratuito, GEE gratuito para pesquisa, imagens comerciais para ~1.000 sites flagrados 4x/ano (~$60.000–100.000), GPU inference (~$500–2.000), e armazenamento (~$500–1.000). Processar uma passagem completa do Brasil pelo modelo BIT requer apenas ~36 GPU-horas (~$35–100).

As limitações são significativas e devem ser reconhecidas. **Cobertura de nuvens na Amazônia** é o maior desafio: observações mensais são "altamente improváveis" por sensores ópticos, com probabilidade de céu limpo de 60–90% apenas na estação seca (jun–ago) no sudeste amazônico. A mitigação usa **SAR radar (Sentinel-1)** que penetra nuvens, compositing multitemporal e fusão Sentinel-2 + Landsat. A **resolução de 10m** do Sentinel-2 só detecta sites de construção maiores que **~1.000 m²** — obras menores, reformas internas, instalações elétricas e hidráulicas são invisíveis. Mesmo a 30cm, a detecção F1 de edifícios cai de 0,679 (nadir) para 0,003 (53° off-nadir). A qualidade construtiva e integridade estrutural **não podem ser avaliadas** por satélite.

---

## Sistema 7: Beneficial Ownership Graph Analytics

### Estrutura dos dados de QSA e cadeia proprietária

A base de CNPJ da Receita Federal contém **43,9 milhões de empresas**, **27 milhões de registros de sócios** e um arquivo dedicado de **787.000 holdings** que mapeia empresas que controlam outras empresas. A tabela de sócios inclui: CNPJ da empresa, tipo de sócio (PF/PJ), nome, CPF/CNPJ do sócio, qualificação (tabela com ~70 códigos: 05-Administrador, 22-Sócio, 49-Sócio-Administrador etc.) e data de entrada. Os CPFs são **parcialmente mascarados** (`***456.789-**`) nos dados públicos, exigindo entity resolution por nome + outros atributos.

O traversal de cadeias proprietárias multi-nível em Neo4j usa queries Cypher com **variable-length paths**:

```cypher
MATCH p=(target:Company {cnpj: '12345678000199'})<-[:OWNS*1..10]-(owner)
RETURN p
```

Para encontrar Ultimate Beneficial Owners (pessoas naturais no fim da cadeia):

```cypher
MATCH p=(c:Company {cnpj: $cnpj})<-[:OWNS*1..10]-(person:Person)
WHERE NOT (person)<-[:OWNS]-()
RETURN person, length(p) AS depth
```

Estruturas de propriedade circular são detectadas com `MATCH p=(c:Company)-[:OWNS*2..10]->(c) RETURN p`. A profundidade recomendada é **6–10 níveis** — estruturas legítimas raramente excedem 5 níveis; cadeias mais profundas são red flags.

### Referências internacionais consolidadas

O **UK PSC Register** (desde abril 2016) exige que todas as empresas britânicas reportem pessoas com controle significativo (>25% de participação/voto). A **Economic Crime and Corporate Transparency Act 2023** adicionou verificação de identidade obrigatória até 2026. O **OpenOwnership** mantém o **Beneficial Ownership Data Standard (BODS)** v0.4 — padrão aberto com três tipos de declaração (Entity, Person, Ownership/Control) — e um registro transnacional importando dados do UK, Dinamarca e Eslováquia. A **Letônia** foi o primeiro país a adotar BODS para toda a economia (120.000+ declarações). A pesquisa de **Fazekas et al. (2024)** validou indicadores de risco BO em dados de procurement de 6 países europeus.

### Detecção de laranjas e empresas de fachada

A detecção de shell companies combina indicadores em três níveis. No **nível da empresa**: criação recente antes de licitações, zero ou um empregado, endereço residencial, capital social mínimo, CNAE incompatível com o objeto contratado, e múltiplas empresas no mesmo endereço. No **nível da rede**: sócios comuns entre muitas empresas, propriedade circular, profundidade incomum de cadeias, e estruturas hub-and-spoke. No **nível comportamental**: padrões transacionais inconsistentes, licitações em categorias não relacionadas, e mudanças frequentes de informação cadastral.

Abordagens de ML alcançam **88–98% de acurácia** para classificação de shell companies (ScienceDirect, 2024) usando **hybrid graph analytics + supervised ML**. O **LightGBM** demonstra o maior poder preditivo, com análise SHAP revelando features-chave como taxas de crescimento sustentável, tamanho e fluxo de caixa livre. Clustering não-supervisionado + métricas de rede alcança **91% de acurácia, 94% de precisão e 89% F1**.

### Marco regulatório brasileiro

A **Lei 12.846/2013** (Lei Anticorrupção) explicitamente criminaliza o uso de empresas de fachada ou interpostas para ocultar interesses ou identidade de beneficiários (Art. 5, III e Art. 14, III), com multas de **0,1% a 20% da receita bruta**. A **LGPD** (Lei 13.709/2018) classifica CPF como dado pessoal, mas permite processamento para cumprimento de obrigação legal (Art. 7, II), execução de políticas públicas (Art. 7, III), pesquisa (Art. 7, IV) e prevenção de fraude (Art. 7, VII).

Uma mudança transformadora entra em vigor em 2026: a **IN RFB nº 2.290/2025** institui o **e-BEF (Formulário Digital de Beneficiário Final)**, com declaração anual obrigatória, prazo de 30 dias para atualizações, integração com o CNPJ, e penalidades incluindo suspensão do CNPJ e multas de **R$ 1.500/mês**. O rollout progressivo de 2026–2028 alinha o Brasil às recomendações FATF/GAFI e OCDE.

### Custos de manutenção e arquitetura do pipeline

A atualização mensal do grafo com os dados da Receita Federal envolve download de **~85 GB comprimidos**, parsing de fixed-width para CSV, e importação no Neo4j. A estratégia recomendada é **híbrida**: atualizações incrementais mensais (identificando novos CNPJs, mudanças de QSA e desativações via diff contra o mês anterior) com reload completo trimestral para verificação de integridade. O custo mensal de manutenção é **$500–2.000** em compute + storage, mais licenciamento Neo4j (AuraDB Enterprise a partir de ~$1.200/mês para workloads de produção).

O pipeline completo integra cinco fontes de dados com frequências distintas: CNPJ mensal (44M empresas), TSE por ciclo eleitoral, ComprasGov contínuo, Portal da Transparência variável, e o novo e-BEF anual a partir de 2026. A entity resolution entre bases usa matching exato por CNPJ e matching probabilístico por nome (com normalização portuguesa: remoção de diacríticos, partículas "da/de/dos"), empregando ferramentas como **Senzing**, **dedupe** (Python) ou o modelo `followthemoney` do OCCRP.

---

## Conclusão: uma arquitetura integrada e viável

Os quatro sistemas se complementam de forma sinérgica. O pipeline NLP (Sistema 1) descobre anomalias em textos não-estruturados e alimenta o Knowledge Graph (Sistema 2) com entidades e relações extraídas. O grafo conecta empresas, pessoas, contratos e doações, revelando padrões de conluio e conflitos de interesse. A verificação por satélite (Sistema 3) valida se as obras contratadas existem fisicamente, cruzando imagens com cronogramas do ObrasGov. O grafo de beneficial ownership (Sistema 7) revela quem realmente controla as empresas contratadas, detectando laranjas e empresas de fachada.

O insight técnico mais relevante é que as **bases de dados abertas brasileiras já são suficientemente ricas** para construir estes sistemas — o CNPJ com 43,9M registros e QSA, ComprasGov com contratos federais, TSE com dados eleitorais desde 2002, e Sentinel-2 gratuito com revisita de 5 dias. A barreira não é a disponibilidade de dados, mas sim a capacidade de processamento e integração. A entrada em vigor do **e-BEF em 2026** — com declaração obrigatória de beneficiário final — transformará fundamentalmente o Sistema 7, substituindo inferência probabilística por dados declarados e verificáveis. A combinação de GNNs para detecção de conluio (demonstrada com 80–91% de acurácia cross-market), change detection por Transformer para imagens de satélite (F1≈0,91), e NER via BERTimbau-CRF para textos jurídicos (F1≈92,5%) forma uma base técnica sólida que já é implementável com tecnologias atuais.