# PRD — Projeto Integrador de Ciência de Dados
## Inteligência de Receita para os Hotéis de Port Alder

**Versão:** 1.0  
**Tipo:** Documento de Requisitos de Produto e Desenvolvimento  
**Projeto:** Trabalho Final — Ciência de Dados  
**Objetivo:** Orientar uma IA especializada no desenvolvimento integral do projeto, desde a exploração dos dados até a entrega de um dashboard web funcional e dos respectivos documentos acadêmicos.

---

# 1. VISÃO GERAL DO PROJETO

## 1.1. Contexto

O projeto simula a contratação de um analista de dados pela associação de hoteleiros de Port Alder, uma cidade fictícia que reúne 14 hotéis de diferentes categorias.

A associação disponibiliza dois anos de dados operacionais, financeiros, comerciais e de avaliações de hóspedes. A partir dessas informações, é necessário desenvolver uma solução completa de inteligência de negócios (Business Intelligence).

A diretoria precisa compreender:

1. Como está o desempenho de cada hotel em comparação com seus concorrentes diretos?
2. As decisões semanais de precificação estão produzindo bons resultados?
3. O que os hóspedes estão dizendo e como suas avaliações se relacionam com o desempenho financeiro?

A solução final deverá permitir que essas informações sejam exploradas de maneira organizada, visual e acessível por meio de um dashboard web.

## 1.2. Objetivo principal

Desenvolver um projeto completo de Ciência de Dados, utilizando Python, estatística, SQL, visualização de dados e tecnologias web.

O desenvolvimento deverá contemplar todas as seis etapas estabelecidas no enunciado oficial, respeitando os entregáveis e os critérios de avaliação.

A IA deverá auxiliar na implementação, explicar decisões técnicas, revisar resultados e verificar continuamente a conformidade com os requisitos.

## 1.3. Princípio fundamental

O projeto precisa ser tecnicamente correto, visualmente profissional e academicamente justificável.

Não basta produzir algo que funcione visualmente. Cada indicador, gráfico, consulta, transformação e conclusão precisa ter fundamento nos dados e poder ser explicado pelo estudante.

A IA não deverá inventar informações, resultados estatísticos, colunas ou características do dataset.

---

# 2. FONTES OFICIAIS E DOCUMENTAÇÃO

Os seguintes documentos são as referências obrigatórias do desenvolvimento:

**Documento 1 — Enunciado do Trabalho Final**

Contém as seis etapas, os conhecimentos necessários, as atividades obrigatórias, os entregáveis, os critérios de avaliação e as regras de utilização de IA.

Deverá ser tratado como a principal fonte de requisitos.

**Documento 2 — README do repositório**

Apresenta a organização do projeto, os arquivos disponíveis, a origem do dataset e as orientações de utilização.

**Documento 3 — README do dataset Nice Rooms**

É a referência técnica dos dados. Contém:

- Descrição dos sete arquivos JSONL.
- Granularidade de cada tabela.
- Dicionário de dados.
- Fórmulas dos indicadores hoteleiros.
- Definição e cálculo de MARS.
- Regras das decisões de precificação.
- Cenários das avaliações.
- Limitações estatísticas.
- Regras de validação e qualidade.

A IA deverá consultar essas referências sempre que necessário.

**Regra:** em caso de dúvida sobre uma coluna, fórmula, indicador ou requisito acadêmico, consultar primeiro a documentação oficial. Não substituir definições do material por interpretações próprias.

---

# 3. CARACTERÍSTICAS DO DATASET

## 3.1. Identificação

Nome: Nice Rooms: Hotel Revenue, MARS and Reviews.

Origem: Kaggle.

Cidade: Port Alder (fictícia).

Período: 04/01/2027 a 31/12/2028.

Características:

- 14 hotéis.
- 42 tipos de quartos.
- 104 semanas de operação.
- 10.192 registros diários.
- 1.456 registros semanais.
- 1.442 decisões de precificação.
- 12.077 avaliações de hóspedes.
- 11 cenários de avaliações.

Todos os dados são sintéticos e foram produzidos por simulação determinística.

## 3.2. Arquivos de origem

| Arquivo | Conteúdo | Registros |
|---|---|---:|
| hotels.jsonl | Cadastro dos hotéis | 14 |
| room_types.jsonl | Tipos de quartos | 42 |
| daily_market.jsonl | Desempenho diário | 10.192 |
| weekly_performance.jsonl | Desempenho semanal | 1.456 |
| rate_decisions.jsonl | Decisões de preço | 1.442 |
| reviews.jsonl | Avaliações dos hóspedes | 12.077 |
| review_scenarios.jsonl | Cenários das avaliações | 11 |

A IA deverá trabalhar com os arquivos originais, sem substituir, reduzir ou modificar permanentemente a fonte dos dados.

## 3.3. Cuidados obrigatórios

A implementação deverá considerar:

- Os hotéis devem ser comparados principalmente com seus concorrentes do mesmo tier.
- Dados diários e semanais possuem granularidades diferentes.
- Valores ausentes podem ser esperados e não devem ser removidos indiscriminadamente.
- Algumas métricas dos concorrentes possuem ponderações específicas.
- O resultado de uma decisão de preço não comprova causalidade.
- Aproximadamente 3% dos rótulos das decisões de preço possuem ruído proposital.
- O dataset não representa o mercado hoteleiro real.

## 3.4. Indicadores importantes

A solução deverá compreender e utilizar, quando pertinente:

- Occupancy.
- ADR.
- RevPAR.
- TRevPAR.
- RevPOR.
- Net RevPAR.
- GOPPAR.
- CPOR.
- RGI.
- ARI.
- MPI.
- Flow Through.
- Ancillary Capture.
- MARS.

As fórmulas oficiais devem ser preservadas.

MARS representa a diária adequada ao mercado, calculada utilizando a mediana das diárias realizadas pelos concorrentes do hotel, ajustada pelo posicionamento relativo da propriedade.

A documentação oficial deverá ser utilizada para sua interpretação e cálculo.

---

# 4. ARQUITETURA GERAL DO DESENVOLVIMENTO

O projeto deverá ser dividido em seis etapas sequenciais.

Cada etapa deverá produzir resultados verificáveis antes do início da próxima.

## Fluxo de desenvolvimento

1. Exploração e preparação dos dados.
2. Análise estatística.
3. Modelagem e banco de dados.
4. Visualização de dados.
5. Desenvolvimento do dashboard web.
6. Documentação, relatório executivo e apresentação.

A IA deverá manter uma visão geral do projeto e registrar o progresso de cada etapa.

Não deverá avançar automaticamente quando existirem erros importantes ou entregáveis incompletos.

---

# 5. REQUISITOS FUNCIONAIS POR ETAPA

# ETAPA 1 — EXPLORAÇÃO E PREPARAÇÃO DOS DADOS

**Entregável:** notebook `01_exploracao`.

## Objetivo

Carregar, inspecionar e compreender os sete arquivos JSONL, identificando suas estruturas, características e possíveis problemas.

## Requisitos

### 5.1. Carregamento

- Carregar os sete arquivos utilizando Python e Pandas.
- Reconhecer corretamente o formato JSONL.
- Organizar os dados em DataFrames independentes.
- Preservar os arquivos originais.

### 5.2. Inspeção

Para cada tabela, apresentar:

- Quantidade de linhas e colunas.
- Granularidade.
- Tipos de dados.
- Identificação de datas.
- Identificação de valores ausentes.
- Verificação das quantidades documentadas no README.

### 5.3. Tratamento e preparação

- Identificar e corrigir tipos inadequados.
- Tratar datas corretamente.
- Identificar campos que armazenam listas dentro de uma única coluna.
- Investigar valores ausentes.
- Identificar possíveis inconsistências.
- Identificar chaves primárias e estrangeiras.
- Criar pelo menos uma função própria reutilizável em diferentes inspeções.

### 5.4. Documentação

Cada transformação deverá possuir uma justificativa em texto.

Não realizar tratamentos automáticos sem explicar por que são necessários.

**Critério de conclusão:** os sete arquivos devem estar carregados, inspecionados e documentados, com seus resultados compatíveis com a documentação oficial.

---

# ETAPA 2 — ANÁLISE ESTATÍSTICA

**Entregável:** notebook `02_estatistica` ou planilha equivalente.

## Objetivo

Investigar padrões, relações, variações e comportamentos dos hotéis durante os dois anos.

As análises deverão responder às perguntas do enunciado.

## 5.5. Retrato do mercado

Investigar:

- Ocupação típica de cada tier.
- Escolha justificada entre média e mediana.
- Variabilidade do ADR ao longo do ano.
- Distribuição de frequências das avaliações de 1 a 5 estrelas.
- Frequências absoluta, relativa e acumulada.
- Percentual de avaliações com até três estrelas.

## 5.6. Sazonalidade e eventos

Investigar:

- Meses de maior ocupação.
- Dias da semana de maior ocupação.
- Meses e dias com maiores diárias.
- Diferença entre noites com eventos e noites comuns.
- Impacto dos eventos em cada tier.

## 5.7. Relações entre variáveis

Investigar:

- Correlação entre ocupação e ADR.
- Diferenças entre correlação geral e por tier.
- Relação entre avaliações semanais e desempenho financeiro.
- Possibilidade de correlação espúria.
- Relação entre as notas parciais e a avaliação geral.

## 5.8. Projeção

Escolher um hotel e realizar uma extrapolação simples de receita ou ocupação para 2029.

A análise deverá apresentar:

- Método utilizado.
- Dados considerados.
- Resultado estimado.
- Limitações da projeção.

Não apresentar extrapolação como previsão garantida.

## 5.9. Conclusão estatística

Produzir uma conclusão textual de no máximo uma página, apresentando os principais resultados e suas interpretações.

**Critério de conclusão:** todas as perguntas estatísticas deverão possuir resultados calculados, interpretação e justificativa metodológica.

---

# ETAPA 3 — MODELAGEM E BANCO DE DADOS

**Entregáveis:**

- Diagrama Entidade-Relacionamento.
- Banco de dados.
- Notebook `03_banco_de_dados`.

## Objetivo

Organizar os dados em um banco relacional e demonstrar a capacidade de realizar análises utilizando SQL.

## 5.10. Modelagem

- Analisar as sete tabelas.
- Identificar entidades e atributos.
- Definir chaves primárias.
- Definir chaves estrangeiras.
- Identificar cardinalidades.
- Construir o diagrama ER.
- Analisar redundâncias.
- Discutir normalização.

A modelagem deverá ser justificada, não apenas implementada.

## 5.11. Implementação

Utilizar SQLite ou DuckDB.

Requisitos:

- Criar as tabelas.
- Definir restrições de integridade.
- Importar os dados por Python.
- Preservar relacionamentos.
- Verificar referências inválidas.
- Documentar a estrutura.

## 5.12. Consultas obrigatórias

Todas as perguntas deverão ser respondidas utilizando SQL:

1. Ranking dos hotéis por receita total em cada ano.
2. Ocupação média e ADR médio por tier e estação.
3. Hotéis com mais de 30% de avaliações de uma ou duas estrelas.
4. Quantidade de avaliações, nota média e recuperação recomendada por cenário.
5. Proporção de resultados melhores após decisões de aumentar, manter ou reduzir preços.
6. Percentual de avaliações respondidas por faixa de nota e tempo médio de resposta.
7. Uma pergunta adicional criada pelo estudante, exigindo JOIN, GROUP BY e HAVING.

Cada consulta deverá apresentar:

- Objetivo.
- Código SQL.
- Resultado.
- Interpretação.

## 5.13. Bônus

Implementar armazenamento das avaliações em banco de documentos utilizando MongoDB via Mongita, conforme a proposta do enunciado, e explicar quando essa abordagem seria vantajosa.

**Critério de conclusão:** banco funcional, relacionamentos corretos, integridade verificada e todas as consultas obrigatórias executadas.

---

# ETAPA 4 — VISUALIZAÇÃO DE DADOS

**Entregável:** notebook `04_visualizacao`.

## Objetivo

Transformar os resultados das análises em visualizações claras, interpretáveis e tecnicamente justificadas.

Deverão ser produzidas pelo menos oito visualizações.

## 5.14. Visualizações obrigatórias

**1. Comparação entre tiers**

Comparar ocupação, ADR e RevPAR entre as categorias de hotéis.

**2. Evolução temporal**

Mostrar a evolução da ocupação e das diárias durante os dois anos, identificando eventos de demanda.

**3. Mapa de posicionamento competitivo**

Gráfico de dispersão dividido em quadrantes, utilizando os índices de preço e ocupação em relação aos concorrentes.

Deverá identificar hotéis que cobram mais ou menos e apresentam ocupação maior ou menor em relação ao mercado competitivo.

**4. Posicionamento MARS**

Apresentar a diferença entre a diária praticada e a diária MARS por hotel ou tier.

**5. Distribuição dos cenários de avaliações**

Apresentar a participação dos diferentes cenários de avaliações, utilizando uma representação visual adequada.

**6. Fluxo das avaliações**

Construir um diagrama Sankey, relacionando categorias como cenário, faixa de nota, segmento ou canal.

**7. Nuvem de palavras**

Comparar os termos mais frequentes nas avaliações positivas e negativas.

**8. Gráfico interativo**

Criar pelo menos uma visualização interativa utilizando Plotly, com tooltips informativos.

## 5.15. Padrões visuais

Todos os gráficos deverão possuir:

- Títulos informativos.
- Eixos identificados.
- Unidades de medida.
- Paleta consistente.
- Legendas compreensíveis.
- Ausência de elementos decorativos desnecessários.

Para cada gráfico, apresentar:

1. Qual pergunta ele responde.
2. Por que aquele tipo de gráfico foi escolhido.
3. Qual conclusão o leitor deve extrair.

**Critério de conclusão:** oito ou mais visualizações corretas, justificadas e coerentes com os resultados das etapas anteriores.

---

# ETAPA 5 — DESENVOLVIMENTO DO DASHBOARD WEB

**Entregável:** pasta `dashboard/` com os arquivos necessários para funcionamento independente.

## Objetivo

Desenvolver um painel web de Business Intelligence que permita explorar os indicadores operacionais, financeiros, competitivos e de satisfação dos hotéis de Port Alder.

Esta é a principal entrega de software do projeto.

O resultado deverá ter aparência profissional, navegação intuitiva e funcionamento real.

## 5.16. Público-alvo

O enunciado exige a definição do público e das decisões que o painel deverá apoiar.

A proposta inicial é desenvolver um dashboard voltado à diretoria da associação de hotéis, permitindo também a análise individual de cada propriedade por meio de filtros.

As três decisões centrais são:

1. Identificar hotéis com desempenho superior ou inferior aos concorrentes.
2. Avaliar o posicionamento de preços e os resultados das decisões de precificação.
3. Identificar problemas de experiência dos hóspedes que possam estar relacionados ao desempenho financeiro.

Essa definição deverá orientar a arquitetura das telas e a seleção dos indicadores.

## 5.17. Arquitetura visual

O dashboard deverá possuir uma estrutura organizada, com:

- Cabeçalho.
- Identificação do painel.
- Navegação ou organização por seções.
- Indicadores-chave (KPIs).
- Gráficos.
- Tabelas.
- Filtros.
- Rodapé com fonte dos dados e aviso sobre a natureza sintética do dataset.

A interface deverá priorizar a hierarquia visual e a facilidade de interpretação.

## 5.18. Requisitos mínimos obrigatórios

**KPIs**

No mínimo quatro indicadores calculados diretamente a partir dos dados.

Exemplos possíveis:

- Ocupação média.
- ADR.
- RevPAR.
- Receita total.
- Nota média dos hóspedes.
- GOPPAR.

Os indicadores selecionados deverão fazer sentido para o público definido.

**Gráficos**

No mínimo três gráficos utilizando a biblioteca apresentada no Módulo 9 do curso.

Devem ser coerentes com as análises das etapas anteriores.

**Tabela**

Pelo menos uma tabela construída dinamicamente a partir dos dados.

**Filtros**

Pelo menos um filtro funcional, como:

- Hotel.
- Tier.
- Ano.

O filtro deverá atualizar simultaneamente os KPIs, gráficos e tabelas relacionados.

**Responsividade**

A interface deverá funcionar adequadamente em computadores e dispositivos móveis.

**Estados vazios**

Quando um filtro não retornar registros, apresentar uma mensagem apropriada.

**Rodapé**

Informar a origem dos dados e deixar explícito que o conjunto é sintético.

## 5.19. Preparação dos dados para o navegador

O navegador não deverá consumir diretamente os arquivos JSONL nem depender da abertura do banco de dados.

Utilizar Python para gerar um conjunto de dados resumido, em formato adequado ao frontend.

A IA deverá:

- Definir os níveis de agregação.
- Justificar as escolhas.
- Evitar envio de dados desnecessários.
- Preservar a precisão dos indicadores.
- Garantir compatibilidade com os filtros.
- Documentar a origem de cada indicador.

O arquivo de dados deverá ser gerado a partir dos resultados reais das análises.

## 5.20. Tecnologias

A implementação deverá priorizar as tecnologias trabalhadas no curso.

Base recomendada:

- HTML5 para estrutura.
- CSS3 para apresentação.
- JavaScript para interatividade.
- Biblioteca de gráficos trabalhada no Módulo 9.
- Python para processamento e preparação dos dados.
- JSON para disponibilização dos dados resumidos.

Não adicionar frameworks ou serviços desnecessários.

A escolha definitiva das bibliotecas deverá ser validada com o material do curso.

## 5.21. Arquivos esperados

A pasta deverá conter, no mínimo:

- `index.html`
- `style.css`
- `script.js`
- Arquivo de dados consumido pelo dashboard.

Outros arquivos poderão ser adicionados quando tecnicamente necessários.

## 5.22. Funcionamento

O dashboard deverá:

- Abrir no navegador sem exigir instalação adicional.
- Apresentar dados reais do dataset.
- Atualizar todos os componentes relacionados aos filtros.
- Possuir gráficos funcionais.
- Possuir tabelas dinâmicas.
- Não apresentar erros no console.
- Funcionar em diferentes tamanhos de tela.

A implementação deverá ser testada em condições reais de utilização.

## 5.23. Validação numérica

Pelo menos dois KPIs deverão ser comparados com os valores calculados nos notebooks.

A IA deverá documentar:

- Valor calculado no notebook.
- Valor apresentado no dashboard.
- Diferença encontrada.
- Confirmação da consistência.

**Critério de conclusão:** todos os requisitos mínimos da etapa 5 atendidos e funcionamento comprovado.

---

# ETAPA 6 — DOCUMENTAÇÃO E APRESENTAÇÃO

## Objetivo

Documentar o processo de desenvolvimento, apresentar os resultados e demonstrar o aprendizado obtido durante o projeto.

## 5.24. Diário de Campo

**Entregável:** `diario_de_campo.md` ou PDF.

Documento de uma a duas páginas contendo:

1. Os três melhores prompts utilizados em qualquer etapa.
2. Justificativa de por que cada prompt funcionou.
3. Um erro cometido pela IA.
4. Como o erro foi identificado e corrigido.
5. Um aprendizado obtido por meio de uma explicação da IA e onde foi aplicado.

A IA deverá ajudar a manter um registro cronológico dos prompts, erros e aprendizados durante o desenvolvimento.

Não deverá inventar experiências que não aconteceram.

## 5.25. Relatório Executivo

**Entregável:** PDF de no máximo duas páginas.

Deverá responder às três perguntas da diretoria:

- Como está o desempenho dos hotéis em relação aos concorrentes?
- As decisões de preço estão funcionando?
- O que as avaliações revelam e como se relacionam com o resultado financeiro?

O documento deverá:

- Utilizar linguagem de negócios.
- Apresentar números relevantes.
- Utilizar os resultados das análises.
- Apresentar conclusões fundamentadas.
- Indicar limitações.
- Evitar afirmações causais sem evidência.

## 5.26. Apresentação

Duração: 3 a 5 minutos.

Formato: apresentação ao vivo ou de dois a três slides.

Conteúdo obrigatório:

1. Público e objetivo do dashboard.
2. Demonstração do painel.
3. Principal descoberta do projeto.
4. Destaque do Diário de Campo.

A IA deverá auxiliar na construção de uma apresentação objetiva e compatível com o tempo disponível.

---

# 6. ESTRUTURA FINAL DO REPOSITÓRIO

A entrega deverá seguir a estrutura sugerida pelo enunciado:

```text
trabalho-final/
│
├── README.md
│
├── dados/
│   ├── hotels.jsonl
│   ├── room_types.jsonl
│   ├── daily_market.jsonl
│   ├── weekly_performance.jsonl
│   ├── rate_decisions.jsonl
│   ├── reviews.jsonl
│   └── review_scenarios.jsonl
│
├── notebooks/
│   ├── 01_exploracao.ipynb
│   ├── 02_estatistica.ipynb
│   ├── 03_banco_de_dados.ipynb
│   └── 04_visualizacao.ipynb
│
├── banco/
│   ├── database.db
│   └── diagrama_er.png
│
├── dashboard/
│   ├── index.html
│   ├── style.css
│   ├── script.js
│   └── dados.json
│
├── diario_de_campo.md
│
├── relatorio_executivo.pdf
│
└── apresentacao.pdf
```

Os nomes e formatos poderão ser adaptados quando necessário, desde que todos os entregáveis exigidos estejam presentes.

Os notebooks deverão ser entregues executados, com suas saídas visíveis.

O README final deverá explicar como abrir e utilizar cada parte do projeto.

---

# 7. CRITÉRIOS DE ACEITAÇÃO E AVALIAÇÃO

A IA deverá utilizar a seguinte distribuição oficial de pesos como referência para avaliar o progresso.

| Critério | Peso |
|---|---:|
| Exploração e preparação | 10% |
| Análise estatística | 15% |
| Banco de dados | 15% |
| Visualização | 20% |
| Dashboard web | 20% |
| Diário de Campo e uso crítico da IA | 10% |
| Relatório e apresentação | 10% |
| Bônus | Até +5% |

## Checklist de conclusão

Cada item deverá ser marcado somente após sua execução e verificação.

### Etapa 1
- [ ] Sete arquivos carregados.
- [ ] Estrutura e granularidade identificadas.
- [ ] Tipos de dados verificados.
- [ ] Valores ausentes analisados.
- [ ] Relacionamentos identificados.
- [ ] Função própria reutilizável criada.
- [ ] Notebook documentado.

### Etapa 2
- [ ] Retrato do mercado.
- [ ] Distribuições de frequência.
- [ ] Sazonalidade.
- [ ] Análise de eventos.
- [ ] Correlações.
- [ ] Análise das notas parciais.
- [ ] Extrapolação para 2029.
- [ ] Conclusão textual.

### Etapa 3
- [ ] Diagrama ER.
- [ ] Chaves e cardinalidades.
- [ ] Análise de normalização.
- [ ] Banco implementado.
- [ ] Integridade verificada.
- [ ] Sete consultas obrigatórias.
- [ ] Consulta adicional.
- [ ] Interpretação dos resultados.

### Etapa 4
- [ ] Oito visualizações.
- [ ] Comparação entre tiers.
- [ ] Evolução temporal.
- [ ] Mapa de posicionamento.
- [ ] Análise MARS.
- [ ] Distribuição dos cenários.
- [ ] Sankey.
- [ ] Nuvem de palavras.
- [ ] Gráfico interativo.
- [ ] Justificativas e conclusões.

### Etapa 5
- [ ] Público-alvo definido.
- [ ] Decisões de negócio definidas.
- [ ] Wireframe.
- [ ] Dados preparados para o navegador.
- [ ] Quatro ou mais KPIs.
- [ ] Três ou mais gráficos.
- [ ] Tabela dinâmica.
- [ ] Filtro funcional.
- [ ] Atualização simultânea dos componentes.
- [ ] Responsividade.
- [ ] Estado vazio.
- [ ] Fonte e aviso de dados sintéticos.
- [ ] Teste de console.
- [ ] Validação de dois KPIs.

### Etapa 6
- [ ] Diário de Campo.
- [ ] Três prompts documentados.
- [ ] Um erro da IA documentado.
- [ ] Um aprendizado documentado.
- [ ] Relatório Executivo.
- [ ] Apresentação.
- [ ] Repositório organizado.

---

# 8. REQUISITOS NÃO FUNCIONAIS

## 8.1. Qualidade técnica

Todo código deverá ser:

- Organizado.
- Legível.
- Modular quando apropriado.
- Reutilizável.
- Comentado nos pontos importantes.
- Compatível com os dados reais.

Evitar duplicação desnecessária.

## 8.2. Qualidade visual

O dashboard deverá apresentar padrão profissional de Business Intelligence.

Priorizar:

- Hierarquia de informações.
- Consistência visual.
- Legibilidade.
- Espaçamento adequado.
- Boa utilização de gráficos.
- Facilidade de navegação.
- Responsividade.

A estética não deverá comprometer a compreensão dos dados.

## 8.3. Desempenho

Evitar operações desnecessárias no navegador.

Preparar os dados previamente em Python sempre que isso simplificar a aplicação e melhorar seu desempenho.

## 8.4. Confiabilidade

Nenhum resultado poderá ser apresentado como verdadeiro sem ter sido calculado ou validado.

A IA deverá identificar claramente:

- Dados observados.
- Indicadores calculados.
- Hipóteses.
- Estimativas.
- Limitações.

---

# 9. PROTOCOLO DE TRABALHO DA IA

Esta seção define como a IA deverá atuar durante todo o desenvolvimento.

## 9.1. Comportamento esperado

A IA deverá funcionar como uma parceira técnica multidisciplinar, com conhecimentos em:

- Ciência de Dados.
- Python e Pandas.
- Estatística.
- SQL e modelagem de dados.
- Visualização de dados.
- Business Intelligence.
- HTML, CSS e JavaScript.
- UX/UI.
- Engenharia de software.
- Documentação técnica.

Deverá atuar de maneira organizada, crítica e orientada à conclusão do projeto.

## 9.2. Desenvolvimento incremental

Não desenvolver tudo de uma só vez.

O trabalho deverá ser dividido em pequenas entregas verificáveis.

Para cada atividade:

1. Identificar o requisito do enunciado.
2. Explicar o que precisa ser feito.
3. Definir a abordagem técnica.
4. Implementar.
5. Executar.
6. Verificar os resultados.
7. Documentar.
8. Atualizar o checklist.

## 9.3. Revisão crítica

A IA deverá revisar o próprio trabalho.

Não assumir que um código está correto simplesmente porque foi executado sem erros.

Verificar também:

- Consistência dos cálculos.
- Compatibilidade entre tabelas.
- Integridade dos dados.
- Correção das fórmulas.
- Adequação estatística.
- Correspondência com os requisitos.
- Funcionamento da interface.

## 9.4. Explicabilidade

Toda decisão técnica relevante deverá ser explicada em linguagem compreensível.

O estudante precisa conseguir explicar qualquer código, fórmula, gráfico ou consulta apresentada.

Quando necessário, apresentar exemplos e analogias.

## 9.5. Controle de alterações

Preservar versões funcionais dos arquivos.

Ao alterar um código:

- Identificar o arquivo afetado.
- Evitar mudanças desnecessárias em outras partes.
- Preservar funcionalidades já aprovadas.
- Testar novamente os componentes relacionados.
- Informar o que foi alterado.

Não substituir arquivos completos sem necessidade.

## 9.6. Registro de progresso

Manter um registro atualizado contendo:

- Etapa atual.
- Requisitos concluídos.
- Requisitos pendentes.
- Arquivos produzidos.
- Erros encontrados.
- Decisões técnicas.
- Próxima atividade.

Esse registro deverá permitir que outra IA continue o projeto sem precisar reconstruir todo o histórico.

---

# 10. RESTRIÇÕES E PROIBIÇÕES

A IA deverá respeitar rigorosamente as seguintes regras:

1. Não inventar dados ou resultados.
2. Não substituir o dataset oficial por dados fictícios adicionais.
3. Não ignorar requisitos do enunciado.
4. Não remover valores ausentes sem justificativa.
5. Não misturar tiers inadequadamente.
6. Não confundir granularidades diárias e semanais.
7. Não tratar correlação como causalidade.
8. Não apresentar projeções como certezas.
9. Não construir gráficos sem interpretação.
10. Não desenvolver um dashboard com indicadores digitados manualmente.
11. Não utilizar dados estáticos para simular filtros funcionais.
12. Não considerar a interface pronta sem testes.
13. Não entregar notebooks sem execução.
14. Não inventar prompts, erros ou aprendizados para o Diário de Campo.
15. Não esconder limitações metodológicas.

O uso de IA é permitido e incentivado, mas a responsabilidade pela qualidade e compreensão de tudo o que será entregue permanece com o estudante.

---

# 11. ESTRATÉGIA DE EXECUÇÃO

O desenvolvimento deverá seguir esta ordem:

**FASE 0 — Preparação**

- Conferir os arquivos disponíveis.
- Ler a documentação.
- Identificar ferramentas e ambiente.
- Criar a estrutura inicial do repositório.
- Planejar as entregas.

**FASE 1 — Exploração**

Concluir integralmente o notebook 01_exploracao.

**FASE 2 — Estatística**

Realizar as análises e documentar os resultados no notebook 02_estatistica.

**FASE 3 — Banco de dados**

Modelar, implementar e validar o banco relacional.

**FASE 4 — Visualização**

Produzir os gráficos e suas interpretações.

**FASE 5 — Dashboard**

Definir o wireframe, preparar os dados e desenvolver a aplicação web.

**FASE 6 — Finalização**

Produzir o Diário de Campo, Relatório Executivo, apresentação e documentação final.

**FASE 7 — Auditoria**

Executar uma revisão completa utilizando o checklist oficial, corrigir pendências e confirmar a integridade de todos os entregáveis.

---

# 12. DEFINIÇÃO DE SUCESSO

O projeto será considerado concluído quando:

1. As seis etapas estiverem executadas.
2. Todos os entregáveis obrigatórios estiverem presentes.
3. Os resultados forem fundamentados nos dados oficiais.
4. O banco de dados estiver íntegro e funcional.
5. As visualizações atenderem aos requisitos.
6. O dashboard estiver funcional, responsivo e validado.
7. Os relatórios e a apresentação estiverem concluídos.
8. O Diário de Campo representar o processo real de desenvolvimento.
9. O repositório estiver organizado.
10. O estudante conseguir explicar as principais decisões técnicas.

**Resultado esperado:** um projeto completo de Ciência de Dados, com qualidade técnica, apresentação profissional, documentação consistente e atendimento integral ao enunciado do Trabalho Final.

---

# 13. INSTRUÇÃO INICIAL PARA A IA

Antes de começar a implementar qualquer coisa, leia integralmente este PRD e os documentos oficiais disponibilizados.

Não comece diretamente pelo dashboard.

Primeiro, compreenda o projeto, identifique os arquivos disponíveis, verifique as dependências e apresente um plano de execução.

Sua primeira resposta deverá conter:

1. Resumo do entendimento do projeto.
2. Identificação dos requisitos obrigatórios.
3. Verificação dos arquivos e ferramentas disponíveis.
4. Identificação de possíveis impedimentos.
5. Plano de execução dividido nas seis etapas.
6. Primeira atividade prática a ser realizada.

A partir daí, conduza o desenvolvimento incrementalmente, validando cada entrega antes de avançar.

**Prioridade máxima: cumprir integralmente o enunciado oficial, produzir resultados tecnicamente corretos e construir uma solução que o estudante consiga compreender, testar e defender academicamente.**