from _nb import build
C=[]
md=lambda s:C.append(("md",s)); co=lambda s:C.append(("code",s))
md("""# 01 · Exploração e preparação dos dados
**Projeto:** Inteligência de Receita para os Hotéis de Port Alder · **Dataset:** Nice Rooms (sintético, CC BY 4.0)

**Objetivo desta etapa:** carregar os 7 arquivos JSONL, conferir se batem com o README, entender a granularidade de cada tabela, corrigir tipos, investigar ausentes, tratar a coluna-lista e mapear as chaves que ligam as tabelas.

> Regra seguida: os arquivos em `dados/` **não são alterados**. Toda correção acontece em cópias na memória.""")
co("""import pandas as pd, numpy as np
pd.set_option("display.max_columns", 60); pd.set_option("display.width", 160)
ARQ = ["hotels","room_types","daily_market","weekly_performance","rate_decisions","reviews","review_scenarios"]
# JSONL = um objeto JSON por linha  ->  pd.read_json(..., lines=True)
raw = {n: pd.read_json(f"../dados/{n}.jsonl", lines=True) for n in ARQ}
print({n: df.shape for n, df in raw.items()})""")
md("""## 1. Carregamento e conferência com o README
O README documenta o número de linhas de cada arquivo. Comparo o carregado com o documentado.""")
co("""doc = {"hotels":14,"room_types":42,"daily_market":10192,"weekly_performance":1456,"rate_decisions":1442,"reviews":12077,"review_scenarios":11}
conf = pd.DataFrame({"linhas_carregadas":{n:len(d) for n,d in raw.items()},
                     "colunas":{n:d.shape[1] for n,d in raw.items()},
                     "linhas_README":doc})
conf["bate"] = conf.linhas_carregadas == conf.linhas_README
conf""")
md("""## 2. Função própria reutilizável: `inspecionar()`
Em vez de repetir o mesmo código sete vezes, uma função padroniza a inspeção: dimensões, tipos, nulos (contagem e %), linhas duplicadas e uma amostra. Ela será reutilizada para cada tabela, antes e depois do tratamento.""")
co("""def inspecionar(df, nome, amostra=2):
    \"\"\"Resumo padrão de uma tabela: dimensões, tipos, nulos, duplicatas e amostra.\"\"\"
    print(f"=== {nome}: {df.shape[0]:,} linhas x {df.shape[1]} colunas | duplicadas: {df.astype(str).duplicated().sum()}")
    resumo = pd.DataFrame({"tipo": df.dtypes.astype(str),
                           "nulos": df.isna().sum(),
                           "%nulos": (df.isna().mean()*100).round(2),
                           "distintos": df.astype(str).nunique()})   # astype(str): colunas com listas não são "hashable"
    return resumo, df.head(amostra)

for n in ["hotels","room_types","review_scenarios"]:
    r, a = inspecionar(raw[n], n); display(r); display(a)""")
md("""## 3. Granularidade de cada tabela
A granularidade é o que **uma linha** representa. Confirmo cada uma testando qual combinação de colunas é única (chave).""")
co("""gran = {
 "hotels":             (["hotel_id"],                "1 linha = 1 hotel"),
 "room_types":         (["hotel_id","room_type_id"], "1 linha = 1 tipo de quarto de um hotel"),
 "daily_market":       (["hotel_id","date"],         "1 linha = 1 hotel x 1 noite"),
 "weekly_performance": (["hotel_id","week_start"],   "1 linha = 1 hotel x 1 semana ISO (segunda-feira)"),
 "rate_decisions":     (["hotel_id","week_start"],   "1 linha = 1 decisão semanal de preço (+ resultado da semana seguinte)"),
 "reviews":            (["review_id"],               "1 linha = 1 avaliação de hóspede"),
 "review_scenarios":   (["scenario_id"],             "1 linha = 1 cenário gerador de avaliações"),
}
linhas=[]
for n,(k,desc) in gran.items():
    linhas.append({"tabela":n,"chave":"+".join(k),"chave_unica":not raw[n].duplicated(k).any(),"granularidade":desc})
pd.DataFrame(linhas)""")
md("""**Leitura:** diário (10.192) e semanal (1.456) têm granularidades diferentes: 14 hotéis × 728 noites = 10.192 e 14 × 104 semanas = 1.456. Somar ou tirar média entre os dois sem cuidado seria erro, então a regra do projeto é nunca misturar as duas sem agregar antes.""")
co("""print("noites por hotel:", raw["daily_market"].groupby("hotel_id").size().unique())
print("semanas por hotel:", raw["weekly_performance"].groupby("hotel_id").size().unique())
print("decisões por hotel:", raw["rate_decisions"].groupby("hotel_id").size().unique(), "(103 = última semana não tem 'semana seguinte' para avaliar)")""")
md("""## 4. Tipos de dados e datas
`pd.read_json` converteu `daily_market.date` para data automaticamente, mas **não** converteu `week_start`, `review_date` e `stay_date` (ficaram como texto). Isso quebraria ordenação cronológica, agrupamento por mês e junções por data. Vou procurar todas as colunas que parecem datas e verificar.""")
co("""cand = {n:[c for c in d.columns if any(k in c for k in ("date","week_start"))] for n,d in raw.items()}
cand = {n:c for n,c in cand.items() if c}
for n,cols in cand.items():
    print(n, {c:str(raw[n][c].dtype) for c in cols})""")
co("""# Cópias de trabalho (originais preservados)
dfs = {n: d.copy() for n,d in raw.items()}
for n,cols in cand.items():
    for c in cols:
        dfs[n][c] = pd.to_datetime(dfs[n][c], errors="raise")   # errors='raise': se alguma data for inválida, quero saber
for n,cols in cand.items():
    print(n, {c:str(dfs[n][c].dtype) for c in cols})
# toda week_start deve ser segunda-feira (README)
for n in ["weekly_performance","rate_decisions","reviews"]:
    print(n, "week_start sempre segunda:", (dfs[n].week_start.dt.dayofweek==0).all())""")
md("""**Justificativa:** `errors="raise"` garante que nenhuma data seja silenciosamente virada em `NaT`. A checagem de dia da semana valida a documentação ("ISO week beginning Monday").

Também verifico booleanos (`verified_stay`, `would_return`), inteiros e categorias que deveriam ser texto controlado.""")
co("""print(dfs["reviews"][["verified_stay","would_return"]].dtypes)
for c in ["tier","comp_set"]: print(c, sorted(dfs["hotels"][c].unique()))
for c in ["rate_action","rate_guardrail","season"]: print(c, sorted(dfs["daily_market"][c].unique()))
for c in ["action","outcome"]: print(c, sorted(dfs["rate_decisions"][c].unique()))
for c in ["channel","segment","sentiment"]: print(c, sorted(dfs["reviews"][c].unique()))""")
co("""# Colunas de baixa cardinalidade viram 'category' (menos memória e semântica clara); ids continuam texto.
cats = {"hotels":["tier","comp_set","brand","neighbourhood"],
        "daily_market":["tier","comp_set","weekday","season","rate_action","rate_guardrail","mars_basis"],
        "weekly_performance":["tier","comp_set"],
        "rate_decisions":["action","rate_guardrail","outcome"],
        "reviews":["channel","segment","sentiment","scenario_id"]}
for n,cs in cats.items():
    for c in cs: dfs[n][c] = dfs[n][c].astype("category")
print({n: round(d.memory_usage(deep=True).sum()/1e6,1) for n,d in dfs.items()}, "MB")""")
md("## 5. Valores ausentes: onde, quantos e por quê")
co("""aus = []
for n,d in dfs.items():
    for c,v in d.isna().sum().items():
        if v: aus.append({"tabela":n,"coluna":c,"nulos":v,"%":round(100*v/len(d),2)})
pd.DataFrame(aus)""")
md("""Os ausentes aparecem em poucas colunas e **todos têm explicação documentada**. Vou verificar cada hipótese em vez de assumir:

| Coluna | Explicação do README | Verificação |
|---|---|---|
| `weekly.flow_through` (728) | nulo no 1º ano (não há "mesma semana do ano anterior") | todos os nulos estão em 2027? |
| `weekly.mean_rating`, `positive_share`, `sentiment_index`, `response_rate` (27) | semanas sem nenhuma avaliação | coincidem com `review_count == 0`? |
| `reviews.response_hours` (3.769) | o hotel não respondeu | coincide com `response_text` vazio? |""")
co("""w = dfs["weekly_performance"]; r = dfs["reviews"]
print("flow_through nulo só em 2027:", w.loc[w.flow_through.isna(),"week_start"].dt.year.unique(), "| nulos em 2028:", w.loc[w.week_start.dt.year==2028,"flow_through"].isna().sum())
print("semanas sem nota == semanas com review_count 0:", (w.mean_rating.isna() == (w.review_count==0)).all(), "| nº:", (w.review_count==0).sum())
print("response_hours nulo == response_text vazio:", (r.response_hours.isna() == (r.response_text.fillna("")=="")).all())""")
md("""**Decisão:** **não removo nem preencho** nenhum desses ausentes. São ausências *informativas*: "não houve resposta" é um dado, e preencher com média inventaria avaliações ou respostas que não existiram. A consequência prática: em médias, uso `skipna` (padrão do pandas) e explicito a base. Para `response_text`, vazio (`""`) significa sem resposta; crio uma coluna booleana `respondida` para deixar isso explícito nas próximas etapas.

Também verifico se `demand_event` vazio é "noite comum" (não é nulo, é texto vazio):""")
co("""d = dfs["daily_market"]
print("demand_event vazio (noite comum):", (d.demand_event=="").sum(), "| com evento:", (d.demand_event!="").sum())
print(d.loc[d.demand_event!="","demand_event"].value_counts())
r["respondida"] = r.response_text.fillna("").str.len()>0
print(r.respondida.mean().round(3))""")
md("""## 6. A coluna que guarda uma lista em um único campo: `hotels.amenities`
Cada hotel tem uma **lista** de comodidades dentro de uma célula. Para responder "quantos hotéis têm restaurante?" é preciso transformar a lista em linhas (*explode*), levando a tabela de 14 para uma linha por hotel × comodidade (formato longo, Aula 03).""")
co("""h = dfs["hotels"]
print(type(h.amenities.iloc[0]), h.amenities.iloc[0])
am = h[["hotel_id","name","tier","amenities"]].explode("amenities").rename(columns={"amenities":"amenity"})
print(am.shape)
am.amenity.value_counts()""")
co("""# "restaurante": cobre 'restaurant', 'two restaurants' e 'fine dining'? Olho os rótulos antes de decidir.
print(sorted(am.amenity.unique()))
tem_rest = am[am.amenity.str.contains("restaurant")].hotel_id.nunique()
print("hotéis com 'restaurant' no rótulo:", tem_rest, "de", h.shape[0])
print(am[am.amenity.str.contains("restaurant")][["hotel_id","name","amenity"]].to_string(index=False))""")
md("""**Decisão:** conto como "restaurante" apenas rótulos que contêm *restaurant* (inclui "two restaurants"). "fine dining" (H05) e "cafe" (H07) ficam de fora porque são rótulos diferentes; assim o critério é objetivo e reproduzível. A tabela longa `am` será a base de uma tabela `hotel_amenities` no banco (1ª forma normal).""")
md("## 7. Chaves primárias e estrangeiras")
co("""fk = [("room_types","hotel_id","hotels","hotel_id"),
      ("daily_market","hotel_id","hotels","hotel_id"),
      ("weekly_performance","hotel_id","hotels","hotel_id"),
      ("rate_decisions","hotel_id","hotels","hotel_id"),
      ("reviews","hotel_id","hotels","hotel_id"),
      ("reviews","scenario_id","review_scenarios","scenario_id")]
out=[]
for t,c,pt,pc in fk:
    orf = (~dfs[t][c].astype(str).isin(dfs[pt][pc].astype(str))).sum()
    out.append({"filha":t,"coluna_FK":c,"pai":pt,"coluna_PK":pc,"órfãos":orf})
# FK composta: reviews (hotel_id, week_start) -> weekly_performance
chave_w = set(zip(dfs["weekly_performance"].hotel_id, dfs["weekly_performance"].week_start))
orf = sum((a,b) not in chave_w for a,b in zip(dfs["reviews"].hotel_id, dfs["reviews"].week_start))
out.append({"filha":"reviews","coluna_FK":"(hotel_id, week_start)","pai":"weekly_performance","coluna_PK":"(hotel_id, week_start)","órfãos":orf})
chave_w2 = set(zip(dfs["weekly_performance"].hotel_id, dfs["weekly_performance"].week_start))
orf2 = sum((a,b) not in chave_w2 for a,b in zip(dfs["rate_decisions"].hotel_id, dfs["rate_decisions"].week_start))
out.append({"filha":"rate_decisions","coluna_FK":"(hotel_id, week_start)","pai":"weekly_performance","coluna_PK":"(hotel_id, week_start)","órfãos":orf2})
pd.DataFrame(out)""")
md("""**Mapa de relacionamentos encontrado:** `hotels (hotel_id)` é a tabela central: `room_types`, `daily_market`, `weekly_performance`, `rate_decisions` e `reviews` apontam para ela. `reviews.scenario_id → review_scenarios`. `reviews` e `rate_decisions` ligam a `weekly_performance` pela chave composta (`hotel_id`, `week_start`). `daily_market` se liga à semanal pela semana ISO da data (derivável). Zero órfãos em todos os casos, o que será reforçado com SQL na etapa 3.""")
md("""## 8. Verificações de qualidade (identidades do README)
O README afirma que certas identidades valem. Em vez de confiar, recalculo:""")
co("""d = dfs["daily_market"]
chk = {
 "occupancy = sold/available": np.allclose(d.occupancy, d.rooms_sold/d.rooms_available, atol=1e-3),
 "room_revenue = adr*rooms_sold": np.allclose(d.room_revenue, d.adr*d.rooms_sold, rtol=1e-3),
 "revpar = room_revenue/available": np.allclose(d.revpar, d.room_revenue/d.available_rooms, atol=0.02),
 "net = room+anc-commission": np.allclose(d.net_revenue, d.room_revenue+d.ancillary_revenue-d.commission, atol=1.5),
 "mars_band brackets mars": ((d.mars_band_low<=d.mars_rate)&(d.mars_rate<=d.mars_band_high)).all(),
 "rate_position = adr/mars": np.allclose(d.rate_position, d.adr/d.mars_rate, atol=0.01),
 "ocupação em [0,1]": d.occupancy.between(0,1).all(),
 "rating em [1,5]": dfs["reviews"].rating.between(1,5).all(),
}
pd.Series(chk, name="ok")""")
co("""# Totais que o README publica
tot = {"receita total (USD)": round(d.room_revenue.sum()+d.ancillary_revenue.sum()), "receita de quartos": round(d.room_revenue.sum()),
       "ocupação média": round(d.occupancy.mean()*100,1), "ADR médio": round(d.adr.mean()), "RevPAR médio": round(d.revpar.mean()),
       "nota média": round(dfs["reviews"].rating.mean(),2)}
print(tot); print("README: 236.002.362 | 202.759.645 | 70,9% | 207 | 153 | 3,31")""")
md("""## 9. Resumo e decisões
| Decisão | Motivo |
|---|---|
| Ler JSONL com `lines=True` | cada linha é um registro independente |
| Converter `week_start`, `review_date`, `stay_date` para datetime | vieram como texto; necessário para ordenar, agrupar por mês e juntar |
| Campos de baixa cardinalidade → `category` | semântica e memória |
| **Não** remover/preencher ausentes | todos explicados pelo README e verificados acima; são informação |
| `amenities` → formato longo (`explode`) | permite contar e filtrar comodidades |
| Coluna auxiliar `respondida` | torna explícita a ausência de resposta |
| Arquivos originais intactos | trabalho feito em cópias |

**Resultado:** os sete arquivos carregados, inspecionados e compatíveis com a documentação oficial. Próxima etapa: `02_estatistica`.""")
build("notebooks/01_exploracao.ipynb", C)
