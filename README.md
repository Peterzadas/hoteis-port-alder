# Projeto Integrador · Miguel Mohnsam Peter · Inteligência de Receita para os Hotéis de Port Alder

Trabalho Final de Ciência de Dados. Análise completa de 14 hotéis fictícios (2027–2028) com Python, estatística, SQL, visualização e um dashboard web. **Dados sintéticos** (*Nice Rooms*, Kaggle, CC BY 4.0).

## O que abrir primeiro
| Para ver... | Abra |
|---|---|
| **O painel interativo** | `dashboard/index.html` (duplo clique; funciona offline) |
| Relatório da diretoria (2 págs.) | `relatorio_executivo.pdf` |
| Apresentação (3 slides) + roteiro | `apresentacao.pdf`, `roteiro_apresentacao.md` |
| O processo e a IA | `diario_de_campo.md` (**preencha os campos `[PREENCHA]`**), `registro_de_trabalho.md` |

## Estrutura
```
dados/        7 JSONL originais (NÃO alterados) + README do dataset
notebooks/    01_exploracao · 02_estatistica · 03_banco_de_dados · 04_visualizacao  (executados, com saídas)
banco/        database.db (SQLite) · diagrama_er.png · schema.sql · avaliacoes_mongita/ (bônus)
graficos/     PNGs dos gráficos e HTMLs interativos (Sankey, Plotly)
dashboard/    index.html, style.css, script.js, dados.json/.js, vendor/chart.umd.js, wireframe.png, VALIDACAO.md
scripts_build/ scripts que geram notebooks, relatório e apresentação
docs/         enunciado oficial
```

## Resultados em uma frase por etapa
1. **Exploração:** 7 arquivos conferidos com o README (contagens e totais batem: US$ 236.002.362); ausentes explicados, não removidos; função `inspecionar()`.
2. **Estatística:** mediana como "noite típica"; sazonalidade (pico em agosto); eventos (+10 p.p. de ocupação, +20% de diária); correlação nota × receita **espúria** (some dentro do tier); projeção 2029 do H03 estável, com a armadilha do calendário (362 vs 366 noites).
3. **Banco:** 8 tabelas normalizadas, FKs compostas, integridade verificada; 7 consultas SQL; bônus Mongita.
4. **Visualização:** 8 visualizações (quadrantes, MARS, Sankey, nuvem de palavras, Plotly interativo...).
5. **Dashboard:** 6 KPIs, 7 gráficos Chart.js, 2 tabelas, 4 filtros, estado vazio, responsivo; testado em Chromium real, console limpo; 6 KPIs validados contra SQL (diferença 0).
6. **Documentação:** Diário de Campo, relatório executivo, apresentação.

## Como reproduzir
```bash
pip install pandas numpy scipy matplotlib seaborn plotly wordcloud adjustText nbformat nbclient ipykernel mongita reportlab
python3 dashboard/preparar_dados.py          # regera dados.json / dados.js
python3 dashboard/validar_dashboard.py       # regera VALIDACAO.md (exige node)
PYTHONPATH=scripts_build python3 scripts_build/_nb01.py   # idem _nb02, _nb03, _nb04 (rodar na raiz)
python3 scripts_build/gerar_relatorio.py && python3 scripts_build/gerar_apresentacao.py
```
Os notebooks também abrem direto no Jupyter/VS Code (saídas já salvas). Os gráficos Plotly dos notebooks 04 usam o CDN do Plotly; os HTMLs em `graficos/` também.
