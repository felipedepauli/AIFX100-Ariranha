# 🕵️ Projeto Monitor Anticorrupção
## Um guia divertido (e sério) sobre como usar tecnologia pra pegar quem rouba o Brasil

---

> *"O dinheiro público é sagrado. O problema é que muita gente acha que é só público... tipo Wi-Fi de aeroporto."*

---

## Antes de tudo: qual é a ideia geral?

Imagina que você é um detetive. Só que ao invés de investigar um caso por vez, você quer vigiar **todos os 5.570 municípios do Brasil ao mesmo tempo**. Impossível pra um humano. Mas não pra um computador.

O projeto consiste em **quatro sistemas que trabalham juntos**, como uma equipe de super-heróis, cada um com um poder diferente. Um lê documentos, outro mapeia conexões entre empresas e políticos, outro olha do espaço pra ver se as obras existem de verdade, e o último descobre quem realmente manda nas empresas que ganham licitações.

Separados, já são poderosos. Juntos, formam uma máquina de detectar corrupção que o Brasil nunca teve.

Vamos conhecer cada um?

---

## 🔍 Sistema 1: O Leitor de Diários Oficiais
### *"O robô que lê o que ninguém lê"*

### O problema que ele resolve

Todo município brasileiro é obrigado a publicar seus atos oficiais num documento chamado **Diário Oficial**. Lá dentro estão compras, contratos, nomeações, dispensas de licitação — basicamente tudo que o prefeito faz com seu dinheiro. O problema? Quase ninguém lê. São milhares de páginas em PDF, com linguagem burocrática, publicadas em sites obscuros. É o esconderijo perfeito para irregularidades.

### Como funciona (explicação de boteco)

Pensa assim: você tem um amigo que lê **absurdamente rápido** e tem memória fotográfica. Toda manhã, ele acorda, baixa os diários oficiais de milhares de prefeituras, lê tudo, e anota numa planilha: *"A Prefeitura de Cidade X comprou R$ 500 mil em marmitas da empresa Y. A empresa Y foi aberta há 3 meses, pertence ao cunhado do prefeito, e já foi proibida de licitar em outro estado."*

Esse amigo é o nosso robô de NLP.

### Como funciona (explicação técnica simplificada)

O sistema opera em quatro etapas encadeadas, como uma linha de montagem inteligente.

**Etapa 1 — Coleta.** Robôs de raspagem (usando a ferramenta Scrapy, em Python) visitam diariamente os sites de diários oficiais dos 5.570 municípios e baixam os PDFs publicados. O projeto Querido Diário, da Open Knowledge Brasil, já faz isso para cerca de 91 municípios e tem a infraestrutura pronta para escalar. Nós vamos construir sobre essa base.

**Etapa 2 — Extração de texto.** Os PDFs são convertidos em texto puro usando Apache Tika, uma ferramenta da Apache Foundation que consegue extrair texto de praticamente qualquer formato de documento. O texto é então indexado no OpenSearch (primo open-source do Elasticsearch), que permite buscas rápidas em milhões de documentos.

**Etapa 3 — Inteligência artificial lê e entende.** Aqui é onde a mágica acontece. Usamos três camadas complementares de processamento. A primeira é a mais simples: expressões regulares (regex), que são como "moldes" de texto que capturam padrões fixos — por exemplo, qualquer sequência no formato XX.XXX.XXX/XXXX-XX é um CNPJ, e R$ seguido de números é um valor monetário. A segunda camada usa o BERTimbau, um modelo de inteligência artificial treinado especificamente em português brasileiro pela UNICAMP, que identifica nomes de empresas, pessoas, leis e outros elementos num texto, mesmo quando não seguem um formato fixo. A terceira camada usa um LLM (modelo de linguagem grande, como o Sabiá da Maritaca AI ou o Llama da Meta) para entender o contexto: não apenas *quais* entidades aparecem no texto, mas *o que está acontecendo* entre elas.

**Etapa 4 — Cruzamento e alerta.** As informações extraídas (empresas, valores, modalidades de compra) são automaticamente cruzadas com bases de dados públicas. O CNPJ da empresa é consultado na Receita Federal para ver quem são os sócios. A empresa é verificada no CEIS (lista de empresas proibidas de licitar). Os sócios são cruzados com dados do TSE para ver se doaram para campanhas do prefeito que contratou a empresa. Se alguma combinação acende a luz vermelha, um alerta é gerado.

### Bases de dados necessárias

O sistema se alimenta de cinco fontes principais, todas públicas e gratuitas: o Querido Diário (diários oficiais municipais), o Portal da Transparência da CGU (API com contratos, licitações e sanções), os dados de CNPJ da Receita Federal (43,9 milhões de empresas com seus sócios), os dados eleitorais do TSE (doações de campanha) e o ComprasGov (licitações e contratos federais). Todas possuem APIs ou dados para download em bulk.

### Tecnologias principais

Python 3 com Scrapy para coleta, Apache Tika e OpenSearch para processamento e busca de texto, BERTimbau (BERT treinado em português) para reconhecimento de entidades, Sabiá ou Llama para compreensão contextual, PostgreSQL para metadados, e FastAPI para a interface de consulta. Tudo rodando em nuvem (AWS ou GCP) com custo estimado de R$ 3.000–6.000/mês.

### Quanto custa e quanto tempo leva

O MVP (versão funcional mínima) com ~200 municípios fica pronto em **6–8 meses** com uma equipe de 9–12 pessoas, e escala para cobertura nacional em 12–15 meses. O custo operacional mensal estimado fica entre R$ 15.000–40.000, dependendo do volume de processamento e do modelo de LLM escolhido. Modelos open-source como Llama rodando em GPU própria reduzem esse custo drasticamente.

### Por que ninguém fez isso ainda?

Na verdade, as peças já existem — o Querido Diário coleta os dados, o BERTimbau entende português, e as APIs governamentais estão abertas. O que falta é o **pipeline completo** que conecta tudo: da coleta à extração, do cruzamento ao alerta. É como ter todos os ingredientes de uma receita espalhados pela cozinha, mas ninguém montou o prato ainda.

---

## 🕸️ Sistema 2: O Grafo Nacional de Contratação Pública
### *"O mapa que mostra quem conhece quem"*

### O problema que ele resolve

A corrupção em licitações raramente é simples. Não é "a empresa X superfaturou". É mais assim: a empresa X, cujo sócio é primo do vereador Y, que é sócio da empresa Z, que tem o mesmo contador da empresa W, que dividiu o IP de internet com a empresa X na hora de dar o lance no pregão. Essa teia de conexões é invisível quando você olha cada dado separadamente. Mas quando você monta o mapa completo de quem-conhece-quem, os padrões aparecem como luzes de Natal.

### Como funciona (explicação de boteco)

Sabe aquele quadro de investigação de filme de detetive, com fotos, fios vermelhos conectando suspeitos e post-its na parede? É exatamente isso, mas digital, com 44 milhões de empresas e 27 milhões de sócios. E ao invés do detetive puxando os fios manualmente, uma inteligência artificial analisa a rede inteira e diz: *"Olha, esse grupo de 12 empresas aqui tem 3 sócios em comum, todas foram criadas no mesmo mês, e juntas ganharam 87% das licitações de pavimentação desta prefeitura nos últimos 4 anos. Isso aqui tá esquisito."*

### Como funciona (explicação técnica simplificada)

O coração deste sistema é um **banco de dados de grafos** chamado Neo4j. Diferente de um banco de dados tradicional (que pensa em tabelas e linhas), o Neo4j pensa em **nós** (coisas) e **arestas** (conexões entre coisas). Uma empresa é um nó. Uma pessoa é um nó. Um contrato é um nó. O fato de que Maria é sócia da Empresa ABC é uma aresta. O fato de que a Empresa ABC ganhou o Contrato 123 é outra aresta. Isso cria uma rede gigante onde você pode fazer perguntas impossíveis num banco tradicional, como "quais são todos os caminhos que conectam o Político A à Empresa B, passando por qualquer número de intermediários?"

O sistema importa dados de cinco bases principais. Primeiro, os **43,9 milhões de empresas e 27 milhões de registros de sócios** da Receita Federal viram nós de Empresa e Pessoa conectados por arestas "É SÓCIO DE". Depois, os contratos do ComprasGov viram nós de Contrato conectados a Empresas ("CONTRATADA POR") e Órgãos Públicos ("CELEBRADO POR"). As doações de campanha do TSE criam arestas "DOOU PARA" entre Empresas/Pessoas e Candidatos. As sanções do CEIS/CNEP criam arestas "SANCIONADA POR". O resultado é uma rede com centenas de milhões de conexões.

Sobre essa rede, rodam três tipos de algoritmos. Os **algoritmos de comunidade** (como Louvain e Leiden) identificam automaticamente clusters de nós fortemente conectados entre si — um cluster de empresas que sempre licitam juntas, por exemplo. Os **algoritmos de centralidade** (como PageRank) identificam nós que são "hubs" da rede — uma pessoa que é sócia de 40 empresas diferentes, por exemplo. E as **Graph Neural Networks (GNNs)** — que são redes neurais projetadas para operar sobre grafos — aprendem a reconhecer padrões de conluio comparando com casos já conhecidos de cartéis de licitação. Pesquisadores demonstraram que GNNs alcançam 80–91% de acurácia na detecção de cartéis, e o mais impressionante: modelos treinados com dados de um país funcionam em outro, porque os padrões de corrupção são universais.

### Uma analogia pra entender Graph Neural Networks

Imagina que você está numa festa gigante com milhões de pessoas. Cada pessoa é uma empresa. Cada conversa entre duas pessoas é uma conexão (sócios em comum, participaram da mesma licitação, mesmo endereço). Agora imagina que você tem um poder mágico: você pode perguntar a cada pessoa "com quem você conversou?" e "sobre o que?" — e cada pessoa pode fazer a mesma pergunta pra seus vizinhos. Depois de algumas rodadas, cada pessoa tem uma visão resumida de todo o seu pedaço da rede. A GNN faz exatamente isso: cada nó "conversa" com seus vizinhos, compartilhando informações, até que cada nó tenha um retrato rico do seu contexto na rede. Aí, um classificador olha pra cada nó e diz: "esse padrão de conexões é suspeitamente parecido com cartéis conhecidos."

### Bases de dados necessárias

CNPJ da Receita Federal (43,9 milhões de empresas + QSA com sócios), ComprasGov (licitações e contratos federais), TSE (doações de campanha), Portal da Transparência (CEIS, CNEP, sanções), e RAIS/CAGED (vínculos empregatícios). Todas gratuitas e públicas.

### Tecnologias principais

Neo4j (banco de dados de grafos, líder de mercado) com a biblioteca Graph Data Science (65+ algoritmos prontos), Python com PyTorch Geometric para as GNNs, Apache Kafka para ingestão contínua de dados, e React/D3.js para visualização interativa do grafo. Referências internacionais incluem o ICIJ (que usou Neo4j para os Panama Papers) e o OCCRP Aleph (4,5 bilhões de registros investigativos).

### Quanto custa e quanto tempo leva

O desenvolvimento completo leva **12–18 meses** com equipe de 10–12 pessoas. O custo de infraestrutura é dominado pelo Neo4j: a versão cloud AuraDB custa R$ 10.000–30.000/mês para o volume de dados do Brasil, ou ~R$ 500K–1,2M/ano para licença Enterprise auto-gerenciada. O orçamento total para 18 meses (equipe + infra + licenças) fica em torno de **R$ 8–17 milhões**.

### Por que grafo e não planilha?

Tente abrir uma planilha com 44 milhões de linhas e encontrar "todas as empresas que têm sócios em comum com empresas que doaram para o prefeito que as contratou". Nem comece. Numa planilha, essa pergunta é praticamente impossível. Num grafo, é uma query de 3 linhas em Cypher (a linguagem do Neo4j):

```cypher
MATCH (prefeito:Candidato)<-[:DOOU_PARA]-(empresa:Empresa)-[:SOCIO_COMUM]-(outra:Empresa)-[:CONTRATADA_POR]->(orgao:OrgaoPublico)
WHERE orgao.chefe = prefeito.nome
RETURN prefeito, empresa, outra, orgao
```

*É esse tipo de pergunta que pega corrupção.*

---

## 🛰️ Sistema 3: Verificação de Obras por Satélite
### *"O olho no céu que vê se a ponte existe de verdade"*

### O problema que ele resolve

Uma das formas mais clássicas de corrupção no Brasil é a **obra fantasma**: o contrato diz que foi construída uma escola, o dinheiro foi pago, os recibos existem, tudo parece perfeito no papel. Só que quando alguém vai lá olhar... não tem escola nenhuma. Ou tem, mas é metade do que foi pago. Hoje, pra verificar se uma obra existe, alguém tem que ir lá fisicamente — e com 5.570 municípios, muitos deles em regiões remotas, isso é humanamente impossível para todas as obras.

### Como funciona (explicação de boteco)

Sabe o Google Earth? Imagina que ele tira fotos do Brasil inteiro a cada 5 dias, e essas fotos são de graça. Agora imagina que você tem um robô que: (1) pega a lista de obras contratadas pelo governo, (2) olha as coordenadas de onde cada obra deveria estar, (3) compara fotos de satélite do "antes" e do "depois" do período da obra, e (4) diz: *"O contrato fala de uma escola de 2.000m² aqui, mas nas fotos de satélite, o terreno continua vazio. Alguém precisa ir checar isso."*

### Como funciona (explicação técnica simplificada)

O sistema funciona em três etapas que integram dados financeiros com imagens de satélite.

**Etapa 1 — Coleta de dados de obras.** A API ObrasGov.br fornece diretamente as **coordenadas geográficas** de projetos de investimento público, junto com valores, prazos e percentual de execução. O SIMEC do MEC tem dados semelhantes para creches, escolas e quadras esportivas. O Transferegov complementa com dados de convênios. Com essas três fontes, temos uma lista georreferenciada de milhares de obras federais.

**Etapa 2 — Obtenção e processamento de imagens.** Usamos o satélite **Sentinel-2** da Agência Espacial Europeia. São duas (agora três, com o Sentinel-2C) naves que orbitam a Terra e fotografam o mesmo ponto a cada 5 dias, com resolução de 10 metros por pixel, em 13 faixas de cor (incluindo infravermelho, que é ótimo para detectar vegetação versus concreto). As imagens são **totalmente gratuitas** e acessíveis via API do Copernicus Data Space. Para cada obra, baixamos um par de imagens: uma de antes do início contratual e uma do momento atual.

**Etapa 3 — Detecção de mudanças por IA.** O par de imagens é alimentado num modelo de **change detection** chamado BIT (Bitemporal Image Transformer), que é uma rede neural especializada em comparar duas imagens do mesmo local em momentos diferentes e identificar o que mudou. O modelo marca no mapa as áreas onde houve construção, demolição ou alteração significativa do terreno. Se o contrato diz que deveria haver uma construção de 2.000m² e o modelo não detecta nenhuma mudança significativa, temos uma anomalia. Se detecta mudança mas de tamanho muito menor que o contratado, temos um possível superfaturamento.

Para os casos flagrados como suspeitos, o sistema pode acionar imagens de **alta resolução comercial** (30 cm por pixel, contra 10m do Sentinel-2) de provedores como Maxar ou Planet Labs, que permitem ver detalhes como formato de telhados e estágios de construção.

### O MapBiomas prova que funciona

Se alguém duvida que é possível processar imagens de satélite de todo o Brasil, o projeto MapBiomas é a prova viva. Ele mapeou 37 classes de cobertura do solo do Brasil inteiro, de 1985 a 2024, usando Google Earth Engine + Sentinel-2 + Landsat, com 91,5% de acurácia e custo de apenas US$ 5 milhões para 33 anos de mapas. Se dá pra mapear cada árvore e cada rio do Brasil, dá pra verificar se uma escola foi construída.

### Limitações honestas

Precisamos ser transparentes sobre o que satélites não podem fazer. Com resolução de 10 metros, o Sentinel-2 só detecta construções maiores que ~1.000 m² — então uma reforma interna, uma instalação elétrica ou uma pequena obra ficam invisíveis. Cobertura de nuvens na Amazônia torna observações ópticas quase impossíveis em certos meses (a solução é usar Sentinel-1, que é radar e atravessa nuvens). Qualidade construtiva e integridade estrutural não podem ser avaliadas por satélite — ele vê que a escola existe, mas não se o teto vai cair. Ainda assim, a detecção de obras fantasmas e superfaturamento grosseiro já é um avanço gigante.

### Bases de dados necessárias

API ObrasGov.br (coordenadas e dados de obras), SIMEC/MEC (obras educacionais), Transferegov (convênios e contratos), Copernicus Data Space (imagens Sentinel-2 gratuitas), e opcionalmente Planet Labs ou Maxar (imagens de alta resolução para verificação detalhada).

### Tecnologias principais

Google Earth Engine (processamento de imagens em escala, gratuito para pesquisa), Python com PyTorch para o modelo BIT de change detection, bibliotecas geoespaciais (rasterio, geopandas, sentinelsat), e integração com o grafo do Sistema 2 para cruzamento de dados financeiros com observações físicas.

### Quanto custa e quanto tempo leva

O desenvolvimento do MVP leva **8–12 meses** com equipe de 6–8 pessoas (incluindo especialistas em sensoriamento remoto). O custo operacional é surpreendentemente baixo: Sentinel-2 é gratuito, Google Earth Engine é gratuito para pesquisa, e imagens comerciais para ~1.000 sites flagrados custam ~US$ 60.000–100.000/ano. GPUs para inferência do modelo custam ~US$ 500–2.000/ano. Total operacional anual estimado: **R$ 350.000–850.000**.

---

## 🎭 Sistema 7: Análise de Beneficiários Finais
### *"Quem está por trás da máscara?"*

### O problema que ele resolve

Uma empresa ganha a licitação. Você consulta o CNPJ e os sócios parecem gente comum, sem nenhuma ligação com políticos. Caso encerrado? Não. Porque um dos sócios é outra empresa, que tem como sócio outra empresa, que tem como sócio outra empresa, que finalmente tem como sócio... o cunhado do prefeito. Essa técnica de esconder o verdadeiro dono por trás de camadas de empresas é tão velha quanto a corrupção — mas descobrir essas cadeias manualmente, quando existem 44 milhões de empresas no Brasil, é como procurar agulha num palheiro do tamanho de Minas Gerais.

### Como funciona (explicação de boteco)

Imagina que cada empresa é uma boneca russa (matrioska). Você abre a primeira e dentro tem outra. Abre a segunda e tem outra. Abre a terceira e... surpresa! Lá dentro está o político que assinou o contrato com a primeira boneca. Nosso sistema abre *todas as bonecas de todas as 44 milhões de empresas do Brasil* e monta um mapa mostrando quem realmente controla quem.

### Como funciona (explicação técnica simplificada)

O sistema começa com os dados de CNPJ da Receita Federal, que incluem o **QSA (Quadro de Sócios e Administradores)** — basicamente a lista de quem é sócio de quem. São 43,9 milhões de empresas e 27 milhões de registros de participação societária. Quando o sócio de uma empresa é outra empresa (pessoa jurídica), isso cria uma cadeia. O sistema segue essas cadeias automaticamente até encontrar uma pessoa real (pessoa física) no final — o chamado **UBO (Ultimate Beneficial Owner)**, ou beneficiário final.

Isso é feito com o mesmo banco de dados Neo4j do Sistema 2. A query é elegante na sua simplicidade: "começando na Empresa X, siga todas as arestas de participação societária até encontrar uma pessoa física sem mais sócios acima dela." O Neo4j faz essa travessia em milissegundos, mesmo para cadeias de 10 níveis de profundidade.

Uma vez descobertos os beneficiários finais de todas as empresas, o sistema cruza essas informações com dados eleitorais (o beneficiário final doou para a campanha do gestor que contratou a empresa?), dados de licitação (o mesmo beneficiário final controla múltiplas empresas que participam das mesmas licitações?) e dados de sanções (o beneficiário final já foi associado a empresas punidas?).

Para detectar **empresas de fachada (shell companies)**, o sistema combina indicadores de três níveis. No nível da empresa: criação recente logo antes de uma licitação, zero funcionários, capital social mínimo, endereço residencial, e atividade econômica incompatível com o objeto contratado. No nível da rede: muitas empresas com os mesmos sócios, propriedade circular (A é dona de B, que é dona de C, que é dona de A), e cadeias de profundidade incomum (empresas legítimas raramente passam de 3–4 níveis). No nível comportamental: licitações em categorias não relacionadas e mudanças frequentes de dados cadastrais. Modelos de machine learning combinando esses indicadores alcançam 88–98% de acurácia na classificação de shell companies.

### O e-BEF vai mudar tudo em 2026

Uma novidade regulatória vai turbinar esse sistema. A Instrução Normativa RFB nº 2.290/2025 criou o **e-BEF (Formulário Digital de Beneficiário Final)**, que obriga empresas a declarar anualmente quem são seus beneficiários finais reais, com multa de R$ 1.500/mês e até suspensão do CNPJ para quem não cumprir. O rollout é progressivo entre 2026 e 2028. Quando essa base estiver completa, nosso sistema vai poder comparar automaticamente os beneficiários *declarados* com os beneficiários *inferidos* — e as discrepâncias serão sinais claríssimos de tentativa de ocultação.

### Bases de dados necessárias

CNPJ da Receita Federal com QSA (43,9 milhões de empresas + sócios), e-BEF (a partir de 2026), TSE (doações de campanha), ComprasGov (licitações e contratos), Portal da Transparência (CEIS, CNEP, sanções), e RAIS/CAGED (vínculos empregatícios para verificar se empresas têm funcionários reais).

### Tecnologias principais

Neo4j (compartilhado com o Sistema 2, já que o grafo de proprietários é uma camada sobre o mesmo grafo de contratação), Python para ETL e entity resolution (Senzing ou dedupe para matching probabilístico de nomes), LightGBM ou XGBoost para classificação de shell companies, e SHAP para explicabilidade dos resultados (importante para auditores entenderem *por que* o sistema flagrou uma empresa).

### Quanto custa e quanto tempo leva

Como este sistema compartilha o grafo Neo4j com o Sistema 2, o custo marginal é significativamente menor. O desenvolvimento específico do módulo de beneficial ownership leva **6–8 meses** com 4–5 pessoas adicionais (graph analyst, ML engineer, domain expert). O custo de manutenção mensal adicional é de ~R$ 3.000–10.000 (processamento das atualizações mensais do CNPJ). O custo incremental total para 12 meses fica em **R$ 1,5–3 milhões**.

---

## 🤝 Como os quatro sistemas trabalham juntos

A verdadeira magia acontece quando os sistemas se comunicam. Pense neles como um time de detetives especializados que compartilham informações.

O **Sistema 1** (Leitor de Diários) encontra um contrato suspeito publicado no diário oficial de uma prefeitura do interior: "Dispensa de licitação nº 47/2026, R$ 890.000 para construção de quadra poliesportiva, empresa Construtora Alpha Ltda."

O **Sistema 7** (Beneficiários Finais) revela que a Construtora Alpha tem como beneficiário final o sobrinho do secretário de obras daquele município. O sistema flagra conflito de interesses.

O **Sistema 2** (Grafo de Contratação) mostra que a Construtora Alpha participou de 23 licitações neste município nos últimos 2 anos, sempre competindo contra as mesmas 3 empresas — todas com sócios em comum. Os algoritmos de comunidade identificam esse cluster como altamente suspeito de conluio.

O **Sistema 3** (Satélite) consulta imagens Sentinel-2 das coordenadas da obra e constata que, 8 meses após o prazo contratual, o terreno continua sendo um campo vazio. O sistema gera alerta de possível obra fantasma.

Resultado: em vez de quatro alertas separados, o auditor recebe um dossiê completo com links entre diário oficial, estrutura societária, padrão de licitações e evidência satelital — tudo cruzado automaticamente.

---

## 💰 Resumo de custos e prazos

O investimento total para os quatro sistemas combinados fica em torno de **R$ 10–20 milhões** ao longo de **18–24 meses**, com custo operacional anual de **R$ 2–4 milhões**. Para contexto, o TCE-MG estima que seus robôs de IA preveniram R$ 400 milhões em irregularidades, e o ProZorro da Ucrânia economizou US$ 6 bilhões desde 2017. O retorno sobre investimento de ferramentas anticorrupção é consistentemente de **50–100x** o custo de desenvolvimento.

A equipe total necessária é de **15–20 pessoas** (com sobreposição entre sistemas): engenheiros de dados, cientistas de ML/NLP, desenvolvedores backend e frontend, especialistas em sensoriamento remoto, DevOps, especialistas de domínio (auditores, juristas) e gestão de projeto.

---

## 🎤 Pitch de 3 minutos

*[Imagine que você está numa sala com investidores, gestores públicos ou uma banca de aceleração. Você tem 3 minutos. Vai.]*

---

**"O Brasil perde entre 2% e 5% do PIB por ano com corrupção. Isso é até R$ 500 bilhões. Todo ano. O dinheiro que deveria construir escolas, hospitais e estradas simplesmente desaparece — escondido em contratos opacos, empresas de fachada e obras que nunca saem do papel.**

**Hoje, o Brasil tem algumas das melhores bases de dados abertas do mundo. São 44 milhões de empresas com seus sócios, milhões de contratos públicos, dados eleitorais desde 2002, e satélites que fotografam cada metro quadrado do país a cada 5 dias. Os dados existem. O que não existe é um sistema que conecte tudo.**

**É isso que estamos construindo. Quatro módulos integrados que formam o primeiro sistema completo de vigilância anticorrupção do país.**

**O primeiro módulo lê automaticamente os diários oficiais de milhares de prefeituras — aqueles documentos que ninguém lê — e extrai quem comprou o quê, de quem, e por quanto. Usando inteligência artificial treinada em português brasileiro, ele cruza cada contrato com bases de empresas sancionadas, doadores de campanha e quadros societários.**

**O segundo módulo constrói um mapa de relações entre todas as 44 milhões de empresas brasileiras, seus sócios, os contratos que ganharam e os políticos que financiaram. Usando a mesma tecnologia que o consórcio ICIJ usou para investigar os Panama Papers, identificamos cartéis de licitação com 80 a 91% de acurácia.**

**O terceiro módulo olha do espaço. Literalmente. Usando imagens gratuitas do satélite Sentinel-2, verificamos se as obras contratadas existem fisicamente. Se o contrato diz que tem uma escola num terreno e a imagem de satélite mostra mato, alguém tem que explicar para onde foi o dinheiro.**

**O quarto módulo segue o dinheiro até o final: abre camada por camada de empresas até descobrir quem realmente controla a empresa que ganhou o contrato. É a técnica da boneca russa, automatizada para 44 milhões de empresas.**

**O investimento total é de 10 a 20 milhões de reais em dois anos, com custo operacional de 2 a 4 milhões por ano. Para referência, um único caso de obra fantasma de médio porte custa mais que o sistema inteiro. E se funcionar como o sistema ucraniano ProZorro, que economizou 6 bilhões de dólares, o retorno é de 50 a 100 vezes o investimento.**

**As bases de dados já estão abertas. As tecnologias já estão maduras. Os artigos acadêmicos já provaram que funciona. O que falta é alguém juntar tudo. Somos esse alguém.**

**Obrigado."**

---

*Documento gerado em março de 2026. Todas as fontes de dados citadas são públicas e gratuitas.*
*Projeto conceitual — sujeito a validação técnica e ajustes durante implementação.*
