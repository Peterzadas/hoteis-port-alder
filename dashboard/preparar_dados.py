"""
Prepara os dados do dashboard a partir dos 7 arquivos JSONL originais.

Por que agregar?  O navegador NÃO lê os JSONL (10 mil linhas diárias + 12 mil avaliações = ~23 MB) nem o banco.
Aqui geramos um resumo pequeno (~150 KB) em nível HOTEL × MÊS, que cabe no navegador e permite recalcular
qualquer KPI sob qualquer filtro (tier / hotel / ano) SEM perder precisão, porque guardamos os COMPONENTES
ADITIVOS (quartos vendidos, disponíveis, receitas...) e não razões prontas. Razões (ocupação = vendidos/disponíveis,
ADR = receita de quartos/vendidos, RevPAR = receita de quartos/disponíveis) são calculadas no navegador.

Índices comparativos (RGI, ARI, MPI) são definidos pelo README por NOITE; guardamos a SOMA diária e o nº de noites,
e o navegador calcula a média das noites (não dá para recalculá-los a partir de totais, pois dependem do comp set).

Saídas: dados.json (documentado) e dados.js (mesmo conteúdo, para abrir com duplo clique via file://, onde o fetch é bloqueado).
"""
import json, os, pandas as pd, numpy as np
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def ler(n, datas=()):
    df = pd.read_json(os.path.join(RAIZ, "dados", f"{n}.jsonl"), lines=True)
    for c in datas: df[c] = pd.to_datetime(df[c])
    return df
hot = ler("hotels"); d = ler("daily_market", ["date"]); r = ler("reviews", ["review_date"]); rd = ler("rate_decisions", ["week_start"]); sc = ler("review_scenarios")

# ---- 1) mensal por hotel: componentes aditivos de desempenho (fonte: daily_market) ----
d["ano"] = d.date.dt.year; d["mes"] = d.date.dt.month
d["na_banda"] = ((d.adr >= d.mars_band_low) & (d.adr <= d.mars_band_high)).astype(int)
g = d.groupby(["hotel_id","ano","mes"]).agg(
    n=("date","size"), qd=("rooms_available","sum"), qv=("rooms_sold","sum"),
    rq=("room_revenue","sum"), ra=("ancillary_revenue","sum"), gop=("gross_operating_profit","sum"),
    rgi=("rgi","sum"), ari=("ari","sum"), mpi=("mpi","sum"),
    adr_s=("adr","sum"), mars_s=("mars_rate","sum"), banda=("na_banda","sum")).reset_index()
mensal = [{"h":x.hotel_id,"a":int(x.ano),"m":int(x.mes),"n":int(x.n),"qd":int(x.qd),"qv":int(x.qv),
           "rq":round(float(x.rq),2),"ra":round(float(x.ra),2),"gop":round(float(x.gop),2),
           "rgi":round(float(x.rgi),3),"ari":round(float(x.ari),3),"mpi":round(float(x.mpi),3),
           "adr_s":round(float(x.adr_s),2),"mars_s":round(float(x.mars_s),2),"banda":int(x.banda)} for x in g.itertuples()]

# ---- 2) avaliações por hotel × mês: contagem por nota (1..5), soma de notas, respondidas (fonte: reviews) ----
r["ano"] = r.review_date.dt.year; r["mes"] = r.review_date.dt.month; r["resp"] = (r.response_text.fillna("") != "").astype(int)
piv = r.pivot_table(index=["hotel_id","ano","mes"], columns="rating", values="review_id", aggfunc="count", fill_value=0)
piv.columns = [f"c{c}" for c in piv.columns]
extra = r.groupby(["hotel_id","ano","mes"]).agg(s=("rating","sum"), resp=("resp","sum"))
nt = piv.join(extra).reset_index()
notas = [{"h":x.hotel_id,"a":int(x.ano),"m":int(x.mes),"c":[int(x.c1),int(x.c2),int(x.c3),int(x.c4),int(x.c5)],"s":int(x.s),"r":int(x.resp)} for x in nt.itertuples()]

# ---- 3) cenários por hotel × ano (fonte: reviews + review_scenarios) ----
cg = r.groupby(["hotel_id","ano","scenario_id"]).agg(n=("rating","size"), s=("rating","sum")).reset_index()
cenarios = [{"h":x.hotel_id,"a":int(x.ano),"c":x.scenario_id,"n":int(x.n),"s":int(x.s)} for x in cg.itertuples()]
cenarios_info = {x.scenario_id: {"nome":x.label,"sent":x.expected_sentiment,"acao":x.recovery_action} for x in sc.itertuples()}

# ---- 4) decisões de preço por hotel × ano × ação × resultado (fonte: rate_decisions) ----
rd["ano"] = rd.week_start.dt.year
dg = rd.groupby(["hotel_id","ano","action","outcome"]).size().reset_index(name="n")
decisoes = [{"h":x.hotel_id,"a":int(x.ano),"ac":x.action,"rs":x.outcome,"n":int(x.n)} for x in dg.itertuples()]

saida = {
  "meta": {"fonte":"Nice Rooms: Hotel Revenue, MARS and Reviews (Kaggle, CC BY 4.0)", "sintetico":True,
           "periodo":"04/01/2027 a 31/12/2028", "granularidade":"hotel × mês (desempenho e avaliações), hotel × ano (cenários e decisões)",
           "gerado_por":"dashboard/preparar_dados.py"},
  "hoteis": [{"id":x.hotel_id,"nome":x.name,"tier":x.tier,"quartos":int(x.rooms),"bairro":x.neighbourhood,"marca":x.brand} for x in hot.itertuples()],
  "mensal": mensal, "notas": notas, "cenarios": cenarios, "cenarios_info": cenarios_info, "decisoes": decisoes}
corpo = json.dumps(saida, ensure_ascii=False, separators=(",",":"))
aqui = os.path.dirname(os.path.abspath(__file__))
open(os.path.join(aqui,"dados.json"),"w",encoding="utf-8").write(corpo)
open(os.path.join(aqui,"dados.js"),"w",encoding="utf-8").write("window.DADOS = " + corpo + ";\n")
print(f"mensal={len(mensal)} notas={len(notas)} cenarios={len(cenarios)} decisoes={len(decisoes)} | dados.json = {len(corpo)/1024:.0f} KB")
# conferência: totais do resumo == totais dos arquivos originais
print("receita total resumo:", round(sum(m['rq']+m['ra'] for m in mensal)), "| original:", round((d.room_revenue+d.ancillary_revenue).sum()))
print("avaliações resumo:", sum(sum(n['c']) for n in notas), "| original:", len(r), "| decisões:", sum(x['n'] for x in decisoes), "/", len(rd))
