# Diário de Campo — Projeto Integrador: Miguel Mohnsam Peter

## 3 Melhores Prompts que Usei

### Prompt 1: PRD completo com papel, fontes, regras e protocolo de trabalho

**Módulo:** Projeto integrador (todas as etapas)

**Prompt enviado:**

> Antes de começar a implementar qualquer coisa, leia integralmente este PRD e os documentos oficiais disponibilizados. Não comece diretamente pelo dashboard. Primeiro, compreenda o projeto, identifique os arquivos disponíveis, verifique as dependências e apresente um plano de execução. Sua primeira resposta deverá conter:
> 1. Resumo do entendimento do projeto.
> 2. Identificação dos requisitos obrigatórios.
> 3. Verificação dos arquivos e ferramentas disponíveis.
> 4. Identificação de possíveis impedimentos.
> 5. Plano de execução dividido nas seis etapas.
> 6. Primeira atividade prática a ser realizada.

**Por que foi bom:** esse prompt foi importante porque forneceu à IA todo o contexto do projeto, os documentos oficiais, os requisitos e as limitações antes de começar a implementação. Além disso, orientou a ferramenta a verificar os arquivos disponíveis e organizar as etapas primeiro, evitando que começasse a desenvolver o dashboard sem ter os dados necessários.

### Prompt 2: Análise da relação entre avaliações e desempenho financeiro

**Módulo:** Análise estatística (etapa 2)

**Prompt enviado:**

> Analise a relação entre as avaliações semanais dos hóspedes e o desempenho financeiro dos hotéis. Compare a correlação considerando todo o mercado, separando por categoria (tier) e analisando cada hotel individualmente. Explique os resultados e identifique se existe alguma variável de confusão que possa influenciar essa relação.

**Por que foi bom:** esse prompt ajudou a aprofundar a análise, em vez de considerar apenas uma correlação geral. A comparação entre o mercado inteiro, as categorias e os hotéis permitiu compreender melhor os resultados e evitar conclusões incorretas sobre a relação entre as avaliações e o desempenho financeiro.

### Prompt 3: Verificação visual dos gráficos e correção de problemas

**Módulo:** Visualização de dados (etapa 4)

**Prompt enviado:**

> Depois de gerar o gráfico de evolução da ocupação e da diária, verifique visualmente se os eventos de demanda estão representados corretamente. Considere que alguns eventos podem atravessar a virada do ano. Caso encontre algum problema na representação, identifique a causa e corrija o código.

**Por que foi bom:** esse prompt reforçou a importância de verificar o resultado visual, e não apenas confirmar que o código foi executado sem erros. Isso ajudou a identificar um problema na representação dos eventos de demanda que poderia comprometer a interpretação do gráfico.

## 1 Erro que a IA Cometeu e Como Corrigi

**Módulo:** Visualização de dados (etapa 4, gráfico "evolução temporal")

**O que pedi:** gerar um gráfico de evolução da ocupação e da diária, identificando os eventos de demanda, conforme o requisito da etapa 4.

**O que a IA errou:** ao destacar as semanas de evento, a IA agrupou cada evento por ano e utilizou a primeira e a última data. O evento *New Year Harbour* atravessa a virada do ano, entre o fim de dezembro e o começo de janeiro. Por isso, em 2028, a faixa do evento foi desenhada de janeiro até dezembro, cobrindo praticamente o ano inteiro. O código executou sem apresentar erros, mas o resultado visual estava incorreto.

**Como corrigi:** durante a inspeção da imagem gerada, a própria IA identificou que a faixa estava muito extensa. O critério foi alterado para considerar cada ocorrência como uma sequência contínua de noites, separando as ocorrências quando havia um intervalo superior a três dias. Com essa alteração, os 12 eventos passaram a aparecer como faixas estreitas, representando melhor seus períodos reais.

**O que aprendi com esse erro:** percebi que não basta verificar se um código executa corretamente. Também é necessário observar o resultado final e conferir se os dados estão sendo representados de maneira coerente. Um gráfico pode não apresentar nenhum erro de programação e, mesmo assim, transmitir uma informação incorreta.

## 1 Coisa que Aprendi Graças à Explicação da IA

**Módulo:** Análise estatística (etapa 2)

**O que perguntei:** por que a correlação entre as avaliações dos hóspedes e o RevPAR poderia ser diferente quando analisamos todos os hotéis juntos e quando separamos os dados por categoria ou por hotel?

**O que aprendi:** aprendi que uma correlação observada no conjunto inteiro pode diminuir ou até desaparecer quando os dados são separados em grupos. No projeto, a correlação entre a nota semanal e o RevPAR foi de aproximadamente 0,22 considerando todo o mercado, mas ficou próxima de zero dentro de cada tier e de cada hotel.

Isso acontece porque o tier pode funcionar como uma variável de confusão. Por exemplo, hotéis de luxo tendem a apresentar diárias mais altas e também podem receber avaliações melhores. Assim, quando todos os hotéis são analisados juntos, essas diferenças podem criar uma correlação que não representa necessariamente uma relação direta entre as avaliações e a receita.

Também compreendi que correlação não significa causalidade: mesmo que duas variáveis apresentem uma relação estatística, isso não significa que uma seja responsável por provocar a outra.

**Como usei esse conhecimento depois:** apliquei esse cuidado no notebook de análise estatística, comparando a correlação geral com os resultados por tier e por hotel. Também utilizei esse entendimento na interpretação da consulta SQL sobre hotéis que ficam abaixo dos concorrentes apesar de possuírem boas avaliações e no Relatório Executivo, evitando afirmar que avaliações melhores causam diretamente o aumento da receita.

Esse aprendizado foi importante porque mostrou que uma análise de dados precisa considerar o contexto e as características dos grupos analisados, e não apenas os números apresentados.