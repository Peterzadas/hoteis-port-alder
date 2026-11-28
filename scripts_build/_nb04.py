from _nb import build
C=[]
md=lambda s:C.append(("md",s)); co=lambda s:C.append(("code",s))
md("""# 04 · Visualização de dados
**Objetivo:** transformar os resultados em **8 visualizações** claras. Para cada uma: *pergunta que responde → por que esse tipo de gráfico → conclusão do leitor.*

**Padrões visuais:** paleta única por tier (mesma cor em todo o projeto), títulos que dizem a conclusão, eixos com unidade, sem decoração. Os gráficos estáticos são salvos em `graficos/` (usados no relatório); os interativos, em HTML.""")
co("""import pandas as pd, numpy as np, re, collections, os
import matplotlib.pyplot as plt, matplotlib.ticker as mt
from matplotlib.patches import Patch
import plotly.graph_objects as go, plotly.io as pio
from wordcloud import WordCloud
pio.renderers.default = "notebook_connected"
os.makedirs("../graficos", exist_ok=True)
plt.rcParams.update({"figure.dpi":110,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.25,"axes.titleweight":"bold","axes.titlesize":11})
TIERS = ["luxury","upscale","boutique","midscale","economy"]
COR = {"luxury":"#4c1d95","upscale":"#2563eb","boutique":"#0d9488","midscale":"#d97706","economy":"#6b7280"}
def carregar(n, datas=()):
    df = pd.read_json(f"../dados/{n}.jsonl", lines=True)
    for c in datas: df[c] = pd.to_datetime(df[c])
    return df
hot=carregar("hotels"); d=carregar("daily_market",["date"]); w=carregar("weekly_performance",["week_start"]); r=carregar("reviews",["review_date","stay_date","week_start"]); sc=carregar("review_scenarios")
NOME = hot.set_index("hotel_id").name.to_dict(); TIER = hot.set_index("hotel_id").tier.to_dict()
def salvar(fig, nome): fig.savefig(f"../graficos/{nome}.png", dpi=150, bbox_inches="tight", facecolor="white")""")

md("## Gráfico 1 · Comparação entre tiers")
co("""t = d.groupby("tier")[["occupancy","adr","revpar"]].mean().loc[TIERS]
fig, ax = plt.subplots(1,3, figsize=(13,3.8))
for a,(col,tit,fmt,uni) in zip(ax,[("occupancy","Ocupação média","{:.1%}","%"),("adr","ADR médio (diária média realizada)","US${:.0f}","US$"),("revpar","RevPAR médio (receita por quarto disponível)","US${:.0f}","US$")]):
    v = t[col]*(100 if col=="occupancy" else 1)
    b = a.bar(TIERS, v, color=[COR[x] for x in TIERS])
    for rect,val in zip(b,t[col]): a.text(rect.get_x()+rect.get_width()/2, rect.get_height(), fmt.format(val), ha="center", va="bottom", fontsize=9)
    a.set_title(tit); a.set_ylabel("Ocupação (%)" if col=="occupancy" else "US$ por noite"); a.tick_params(axis="x", rotation=20); a.set_ylim(0, v.max()*1.15)
fig.suptitle("Luxury rende 4,7× o RevPAR da economy, mas com ocupação parecida (72% vs 62%)", y=1.03, fontweight="bold")
plt.tight_layout(); salvar(fig,"g1_tiers"); plt.show()""")
md("""**Pergunta:** como os 5 tiers diferem em ocupação, preço (ADR) e receita por quarto disponível (RevPAR)?
**Por que este gráfico:** barras lado a lado comparam **categorias** com facilidade; três painéis separados porque as **unidades e escalas** são diferentes (% e US$), e um eixo único esconderia a ocupação.
**Conclusão:** a diferença entre tiers está no **preço**, não na ocupação: o ADR do luxury (US$ 367) é 4× o da economy (US$ 91), mas as ocupações ficam entre 62% e 76%. Consequentemente o RevPAR (≈ ocupação × ADR) vai de US$ 58 a US$ 272. O **boutique tem a maior ocupação (75,8%)** mas RevPAR menor que o do upscale. Por isso hotéis só são comparados dentro do próprio tier.""")

md("## Gráfico 2 · Evolução temporal e eventos de demanda")
co("""# Semana (segunda-feira) × tier; média das noites dos hotéis do tier
d["semana"] = d.date.dt.to_period("W-SUN").dt.start_time
s = d.groupby(["semana","tier"])[["occupancy","adr"]].mean().unstack()
# Uma "ocorrência" de evento = sequência contígua de noites (um evento pode cruzar a virada do ano, então agrupar por ano estaria errado)
e0 = d[d.demand_event!=""][["demand_event","date"]].drop_duplicates().sort_values(["demand_event","date"])
e0["ocorrencia"] = (e0.groupby("demand_event").date.diff().dt.days.fillna(99) > 3).cumsum()
ev = e0.groupby(["demand_event","ocorrencia"]).date.agg(["min","max"]).reset_index()
print(len(ev), "ocorrências de eventos nos 2 anos")
fig, ax = plt.subplots(2,1, figsize=(13,7), sharex=True)
for t in TIERS:
    ax[0].plot(s.index, s[("occupancy",t)]*100, color=COR[t], lw=1.4, label=t)
    ax[1].plot(s.index, s[("adr",t)], color=COR[t], lw=1.4, label=t)
for a in ax:
    for e in ev.itertuples(): a.axvspan(e.min, e.max+pd.Timedelta(days=1), color="#f59e0b", alpha=.22, lw=0)
ABR = {"Regatta Week":"Regatta","Alder Music Festival":"Música","Autumn Design Fair":"Design","New Year Harbour":"Réveillon","Harbour Tech Summit":"Tech","Spring Food Fair":"Gastro"}
for e in ev.itertuples(): ax[0].text(e.min + (e.max-e.min)/2, 101.5, ABR[e.demand_event], rotation=90, ha="center", va="bottom", fontsize=7.5, color="#92400e")
ax[0].set_ylim(35,112); ax[0].set_ylabel("Ocupação semanal média (%)"); ax[1].set_ylabel("ADR semanal médio (US$)")
ax[0].set_title("Sazonalidade forte: pico em julho–agosto, vale em janeiro; faixas laranja = semanas com evento"); ax[1].set_xlabel("Semana (2027–2028)")
ax[0].legend(ncol=5, loc="lower left", fontsize=8, frameon=False); plt.tight_layout(); salvar(fig,"g2_evolucao"); plt.show()""")
md("""**Pergunta:** como ocupação e diária evoluíram nos dois anos, e os eventos aparecem?
**Por que este gráfico:** **linhas** são o padrão para série temporal (a ordem e a continuidade importam); dois painéis alinhados no mesmo eixo de tempo mostram que preço e ocupação sobem juntos; as faixas sombreadas marcam os eventos sem poluir.
**Conclusão:** o padrão anual **se repete quase idêntico em 2027 e 2028** (sem tendência de alta ou queda), com pico de verão e vale no começo do ano. As semanas de evento criam **picos curtos acima da curva sazonal**, mais visíveis em **Regatta Week** (ocupação média 91% e diária US$ 300 nas noites do evento). A diária acompanha a ocupação em todos os tiers; a economy é a série mais "achatada" em dólares apenas por estar na escala menor.""")

md("## Gráfico 3 · Mapa de posicionamento competitivo (quadrantes)")
co("""h = d.groupby("hotel_id")[["ari","mpi","rgi"]].mean().assign(tier=lambda x:x.index.map(TIER), nome=lambda x:x.index.map(NOME))
fig, ax = plt.subplots(figsize=(9.5,6.8))
ax.axhline(100, color="#374151", lw=1); ax.axvline(100, color="#374151", lw=1)
from adjustText import adjust_text
textos = []
for hid,row in h.iterrows():
    ax.scatter(row.ari, row.mpi, s=140, color=COR[row.tier], edgecolor="white", zorder=3)
    textos.append(ax.text(row.ari, row.mpi, f"{row.nome} (RGI {row.rgi:.0f})", fontsize=8))
ax.set_xlim(70,145); ax.set_ylim(93,108)
kw = dict(fontsize=9, color="#6b7280", style="italic")
ax.text(144,107.6,"PREÇO ACIMA · OCUPAÇÃO ACIMA\\n(premium bem-sucedido)",ha="right",va="top",**kw); ax.text(71,107.6,"PREÇO ABAIXO · OCUPAÇÃO ACIMA\\n(volume)",va="top",**kw)
ax.text(144,93.3,"PREÇO ACIMA · OCUPAÇÃO ABAIXO\\n(preço pode estar alto demais)",ha="right",va="bottom",**kw); ax.text(71,93.3,"PREÇO ABAIXO · OCUPAÇÃO ABAIXO\\n(pior: barato e vazio)",va="bottom",**kw)
ax.set_xlabel("ARI: índice de diária vs concorrentes (100 = igual ao comp set)"); ax.set_ylabel("MPI: índice de ocupação vs concorrentes (100 = igual)")
ax.set_title("Só 5 de 14 hotéis cobram mais e ocupam mais que os pares; Foxglove é o mais barato e ainda assim vazio", loc="left")
for t in TIERS: ax.scatter([],[],color=COR[t],label=t,s=60)
ax.legend(title="Tier", loc="upper center", bbox_to_anchor=(0.5,-0.11), ncol=5, frameon=False, fontsize=8)
adjust_text(textos, ax=ax, expand=(1.4,1.8), arrowprops=dict(arrowstyle="-", color="#9ca3af", lw=.7))
plt.tight_layout(); salvar(fig,"g3_quadrantes"); plt.show()
quad = h.assign(q=lambda x: np.select([(x.ari>100)&(x.mpi>100),(x.ari<=100)&(x.mpi>100),(x.ari>100)&(x.mpi<=100),(x.ari<=100)&(x.mpi<=100)],["preço acima + ocupação acima","preço abaixo + ocupação acima","preço acima + ocupação abaixo","preço abaixo + ocupação abaixo"],"?"))
for q,g in quad.groupby("q"): print(f"{q} ({len(g)}): " + ", ".join(g.nome))""")
md("""**Pergunta:** quais hotéis cobram mais ou menos que seus concorrentes diretos e qual a ocupação resultante?
**Por que este gráfico:** **dispersão** com dois índices (ambos = 100 quando igual aos pares) mostra a relação preço × ocupação e as **linhas de 100 formam quadrantes** com leitura de negócio direta. Cada ponto é um hotel (média 2027–2028); cor = tier.
**Conclusão:** o quadrante "preço acima e ocupação acima" tem apenas **5 hotéis** (os pontos mais à direita e para cima), enquanto **The Foxglove** é o caso mais crítico: o **mais barato do mercado relativo (ARI 77)** e mesmo assim com **ocupação abaixo dos pares (MPI 98)**. O **Lantern House (ARI 138)** cobra 38% acima dos concorrentes e mantém ocupação igual à deles (MPI ≈ 100): a estratégia de preço premium está funcionando. Seis hotéis (Copper Meridian, Seabright Grand, Cedar & Salt, Foxglove, Ridgeline e Willowmere) estão no quadrante "preço abaixo e ocupação abaixo". Os índices variam pouco no eixo de ocupação (95 a 105) e muito no de preço (77 a 138): **a diferença entre os hotéis é de preço, não de ocupação**.""")

md("## Gráfico 4 · Posicionamento MARS: diária praticada × diária adequada ao mercado")
co("""d["na_banda"] = (d.adr>=d.mars_band_low)&(d.adr<=d.mars_band_high)
m = d.groupby("hotel_id").agg(adr=("adr","mean"), mars=("mars_rate","mean"), banda=("na_banda","mean"))
m["gap"] = (m.adr/m.mars-1)*100; m = m.assign(nome=m.index.map(NOME), tier=m.index.map(TIER)).sort_values("gap")
fig, ax = plt.subplots(figsize=(10,5.6))
ax.barh(m.nome, m.gap, color=[COR[t] for t in m.tier])
for i,(g,b) in enumerate(zip(m.gap,m.banda)): ax.text(g+(0.6 if g>=0 else -0.6), i, f"{g:+.1f}%  ·  {b:.0%} das noites na banda", va="center", ha="left" if g>=0 else "right", fontsize=8)
ax.axvline(0, color="#374151", lw=1); ax.set_xlim(-52,45); ax.set_xlabel("Diária praticada em relação ao MARS (%), média 2027–2028")
ax.set_title("Lantern House cobra 24% acima do MARS; Foxglove, 19% abaixo; Paloma Court e Alder & Quay ficam na banda quase todo o tempo", loc="left", fontsize=10)
ax.legend(handles=[Patch(color=COR[t],label=t) for t in TIERS], loc="lower right", frameon=False, fontsize=8); plt.tight_layout(); salvar(fig,"g4_mars"); plt.show()""")
md("""**Pergunta:** a diária que cada hotel pratica está acima ou abaixo da diária "adequada ao mercado" (MARS)?
**Por que este gráfico:** **barras divergentes** a partir de zero mostram imediatamente o **sentido e o tamanho** do desvio, ordenadas para formar um ranking; o texto acrescenta a % de noites dentro da banda MARS.
**Conclusão:** três grupos: (1) **acima do MARS**: Lantern House (+23,9%), Harborlight Suites (+13,2%), Northgate Inn (+6,4%), com 0% das noites na banda nos dois primeiros, ou seja, preço **sistematicamente** fora do que o mercado sustenta; (2) **no MARS**: Paloma Court (−0,7%), Alder & Quay (+1,2%), Seabright (−2,0%), com 96–99% das noites na banda; (3) **abaixo**: Foxglove (−18,6%) e Willowmere (−8,8%), que deixam dinheiro na mesa ou se posicionam como "baratos". *Cautela:* MARS é uma referência calculada pela mediana dos concorrentes ajustada pelo posicionamento; estar fora dela **não prova erro**, só aponta onde investigar (marca forte pode justificar prêmio).""")

md("## Gráfico 5 · Distribuição dos cenários de avaliação")
co("""cen = r.groupby("scenario_id").agg(n=("rating","size"), nota=("rating","mean")).join(sc.set_index("scenario_id")[["label","expected_sentiment"]]).sort_values("n")
cen["pct"] = cen.n/cen.n.sum()*100
COR_S = {"positive":"#16a34a","mixed":"#eab308","negative":"#dc2626"}
fig, ax = plt.subplots(figsize=(9.5,5))
ax.barh(cen.label, cen.pct, color=[COR_S[x] for x in cen.expected_sentiment])
for i,(p,n,nt) in enumerate(zip(cen.pct,cen.n,cen.nota)): ax.text(p+0.2, i, f"{p:.1f}% · {n:,} aval. · nota {nt:.2f}", va="center", fontsize=8.5)
ax.set_xlabel("% das 12.077 avaliações"); ax.set_xlim(0,24); ax.grid(axis="y", visible=False)
ax.set_title("6 dos 11 cenários são queixas operacionais e juntos geram ~52% das avaliações", loc="left")
ax.legend(handles=[Patch(color=v,label={"positive":"positivo","mixed":"misto","negative":"negativo"}[k]) for k,v in COR_S.items()], title="Sentimento do cenário", loc="lower right", frameon=False); plt.tight_layout(); salvar(fig,"g5_cenarios"); plt.show()
print("Cenários negativos:", cen[cen.expected_sentiment=="negative"].pct.sum().round(1), "% | positivos:", cen[cen.expected_sentiment=="positive"].pct.sum().round(1), "% | mistos:", cen[cen.expected_sentiment=="mixed"].pct.sum().round(1), "%")""")
md("""**Pergunta:** de que assuntos falam as avaliações e quanto cada um pesa?
**Por que este gráfico:** são **11 categorias** de uma variável nominal; **barras horizontais ordenadas** permitem ler os rótulos longos e comparar tamanhos. Uma pizza com 11 fatias seria ilegível. A cor codifica o sentimento esperado do cenário.
**Conclusão:** o cenário mais comum é o **elogio (`delight`, 15,2%)**, mas as **6 queixas operacionais** (condição do quarto, ruído, check-in, cobrança, limpeza, wifi) somam mais da metade das avaliações. Os campeões de volume negativo são **condição do quarto (11,6%) e ruído (10,4%)**, ambos controláveis por manutenção.""")

md("## Gráfico 6 · Fluxo das avaliações (Sankey): cenário → faixa de nota → resposta")
co("""FAIXA = {1:"1–2 ★",2:"1–2 ★",3:"3 ★",4:"4–5 ★",5:"4–5 ★"}
x = r.assign(faixa=r.rating.map(FAIXA), resp=np.where(r.response_text.fillna("")!="","Respondida","Sem resposta"), cen=r.scenario_id.map(sc.set_index("scenario_id").label))
ordem_cen = x.groupby("cen").size().sort_values(ascending=False).index.tolist()
nos = ordem_cen + ["1–2 ★","3 ★","4–5 ★"] + ["Respondida","Sem resposta"]; ix = {n:i for i,n in enumerate(nos)}
l1 = x.groupby(["cen","faixa"]).size().reset_index(name="n"); l2 = x.groupby(["faixa","resp"]).size().reset_index(name="n")
src = [ix[a] for a in l1.cen]+[ix[a] for a in l2.faixa]; dst = [ix[b] for b in l1.faixa]+[ix[b] for b in l2.resp]; val = list(l1.n)+list(l2.n)
cor_no = ["#94a3b8"]*len(ordem_cen)+["#dc2626","#eab308","#16a34a","#2563eb","#9ca3af"]
cor_lk = [("rgba(220,38,38,.30)" if b=="1–2 ★" else "rgba(234,179,8,.30)" if b=="3 ★" else "rgba(22,163,74,.30)") for b in l1.faixa] + [("rgba(37,99,235,.30)" if b=="Respondida" else "rgba(156,163,175,.35)") for b in l2.resp]
fig = go.Figure(go.Sankey(arrangement="snap", node=dict(label=nos, color=cor_no, pad=14, thickness=16), link=dict(source=src, target=dst, value=val, color=cor_lk)))
fig.update_layout(title="Cenário → faixa de nota → resposta do hotel (nº de avaliações)", height=560, font_size=11, margin=dict(l=10,r=10,t=60,b=10))
fig.write_html("../graficos/g6_sankey.html", include_plotlyjs="cdn"); fig.show()
print(pd.crosstab(x.faixa, x.resp, margins=True)); print(); print((x[x.faixa=="1–2 ★"].cen.value_counts(normalize=True)*100).round(1).rename("% das avaliações 1–2★ por cenário").to_string())""")
md("""**Pergunta:** como as avaliações fluem dos assuntos para as notas e daí para a resposta do hotel?
**Por que este gráfico:** o **Sankey** mostra **fluxos entre etapas** de um processo, e a largura é proporcional ao volume. Aqui há 3 etapas (assunto → nota → resposta). Permite ver, de relance, de onde vêm as notas baixas e o que acontece com elas.
**Conclusão:** **82% das notas 1–2★ vêm de quatro cenários** (cobrança 26%, limpeza 21%, condição do quarto 18% e ruído 17%), e check-in e wifi respondem pelo restante; `delight`, `location` e `group_trip` nunca geram 1–2★ (só 4–5★ ou 3★). No final do fluxo, **100% das avaliações de 1 a 3★ são respondidas**, e só uma minoria das de 4–5★. Ou seja, o hotel **responde ao que dói**, mas as causas das notas baixas estão em poucos temas operacionais concretos. *(Gráfico interativo: passe o mouse sobre os fluxos; também salvo em `graficos/g6_sankey.html`.)*""")

md("## Gráfico 7 · Nuvem de palavras: avaliações positivas × negativas")
co("""STOP = set(\"\"\"the a an and or of to in on at for with was were is are it its this that we our my i you your they their be been had have has not no but as from by so very there than then them us me did when out\"\"\".split()) | {"hotel","stay","stayed","room"}
tok = lambda s: [w for w in re.findall(r"[a-z']+", s.lower()) if w not in STOP and len(w)>2]
pos = collections.Counter(w for t in r[r.rating>=4].text for w in tok(t)); neg = collections.Counter(w for t in r[r.rating<=2].text for w in tok(t))
fig, ax = plt.subplots(1,2, figsize=(13,4.6))
for a,cnt,cmap,tit in [(ax[0],pos,"Greens",f"Positivas (4–5★, n = {(r.rating>=4).sum():,})"),(ax[1],neg,"Reds",f"Negativas (1–2★, n = {(r.rating<=2).sum():,})")]:
    a.imshow(WordCloud(width=900,height=500,background_color="white",colormap=cmap,max_words=70,prefer_horizontal=.95,random_state=1).generate_from_frequencies(cnt), interpolation="bilinear"); a.axis("off"); a.set_title(tit)
fig.suptitle("Elogios falam de café da manhã, balsa e tranquilidade; queixas falam de recepção (desk), banheiro e tarifa", y=1.0, fontweight="bold", fontsize=11)
plt.tight_layout(); salvar(fig,"g7_nuvem"); plt.show()
# Frequência bruta engana (palavras genéricas aparecem nos dois lados). Termos DISTINTIVOS = % das avaliações de cada grupo que contêm o termo.
tokset = lambda s: set(tok(s))
dp = pd.Series([w for t in r[r.rating>=4].text for w in tokset(t)]).value_counts()/ (r.rating>=4).sum()*100
dn = pd.Series([w for t in r[r.rating<=2].text for w in tokset(t)]).value_counts()/ (r.rating<=2).sum()*100
dist = pd.DataFrame({"% das positivas":dp,"% das negativas":dn}).fillna(0); dist["diferença (p.p.)"] = dist.iloc[:,0]-dist.iloc[:,1]
print("Termos mais típicos das POSITIVAS:"); display(dist.sort_values("diferença (p.p.)",ascending=False).head(8).round(1))
print("Termos mais típicos das NEGATIVAS:"); display(dist.sort_values("diferença (p.p.)").head(8).round(1))""")
md("""**Pergunta:** que palavras caracterizam as avaliações boas e as ruins?
**Por que este gráfico:** a **nuvem de palavras** dá uma visão rápida do vocabulário (tamanho = frequência) e **duas nuvens lado a lado** permitem o contraste. Como a frequência bruta repete palavras comuns, acrescento a tabela dos termos **mais distintivos** de cada lado (% das avaliações do grupo que contêm o termo).
**Conclusão:** **21% das positivas citam *breakfast*** e muitas falam de *best, excellent, ferry, quiet, market* (experiência, tranquilidade e localização); já **46% das negativas citam *desk*** (recepção), 30% *asked*, 26% *rate*, 24% *full* e 24% *nobody*, além de *bathroom* e *poor* (**recepção/atendimento, tarifa, lotação e banheiro**). Isso confirma o que os cenários mostram: **as queixas são concretas e operacionais**.
*Ressalva honesta:* as avaliações são **texto sintético gerado por modelos de frase** (apenas ~6.600 textos distintos em 12.077 avaliações), então a nuvem reflete o gerador, não a linguagem espontânea de hóspedes reais. Neutras (3★) ficaram de fora para o contraste ser nítido.""")

md("## Gráfico 8 · Gráficos interativos (Plotly)")
md("### 8a · Cada ponto é um hotel-semana: ocupação × ADR, com tooltip")
co("""wk = w.assign(hotel=w.hotel_id.map(NOME), semana=w.week_start.dt.strftime("%d/%m/%Y"), nota=w.mean_rating.round(2))
fig = go.Figure()
for t in TIERS:
    g = wk[wk.tier==t]
    fig.add_trace(go.Scatter(x=g.occupancy*100, y=g.adr, mode="markers", name=t, marker=dict(color=COR[t], size=6, opacity=.55),
        customdata=np.stack([g.hotel, g.semana, g.revpar.round(0), g.rgi.round(0), g.nota.fillna(-1)], axis=-1),
        hovertemplate="<b>%{customdata[0]}</b><br>Semana de %{customdata[1]}<br>Ocupação: %{x:.1f}%<br>ADR: US$ %{y:.0f}<br>RevPAR: US$ %{customdata[2]}<br>RGI: %{customdata[3]}<br>Nota média: %{customdata[4]}<extra>"+t+"</extra>"))
fig.update_layout(title="Ocupação × diária por hotel-semana (clique na legenda para isolar um tier)", xaxis_title="Ocupação semanal (%)", yaxis_title="ADR semanal (US$)", height=520, template="plotly_white", legend_title="Tier")
fig.write_html("../graficos/g8a_interativo_dispersao.html", include_plotlyjs="cdn"); fig.show()""")
md("### 8b · RevPAR do hotel × RevPAR dos concorrentes, semana a semana (escolha o hotel)")
co("""fig = go.Figure(); hids = sorted(NOME)
for i,hid in enumerate(hids):
    g = w[w.hotel_id==hid].sort_values("week_start")
    fig.add_trace(go.Scatter(x=g.week_start, y=g.revpar, name=NOME[hid], line=dict(color=COR[TIER[hid]], width=2), visible=(i==0), hovertemplate="Semana de %{x|%d/%m/%Y}<br>Hotel: US$ %{y:.0f}<extra>"+NOME[hid]+"</extra>"))
    fig.add_trace(go.Scatter(x=g.week_start, y=g.comp_set_revpar, name="Concorrentes (comp set)", line=dict(color="#9ca3af", dash="dash", width=2), visible=(i==0), hovertemplate="Semana de %{x|%d/%m/%Y}<br>Concorrentes: US$ %{y:.0f}<extra></extra>"))
bot = [dict(label=f"{NOME[h]} ({TIER[h]})", method="update", args=[{"visible":[j//2==i for j in range(2*len(hids))]}, {"title":f"RevPAR semanal: {NOME[h]} vs. concorrentes (RGI médio {w[w.hotel_id==h].rgi.mean():.0f})"}]) for i,h in enumerate(hids)]
fig.update_layout(updatemenus=[dict(buttons=bot, x=0, xanchor="left", y=1.18, yanchor="top")], title=f"RevPAR semanal: {NOME[hids[0]]} vs. concorrentes (RGI médio {w[w.hotel_id==hids[0]].rgi.mean():.0f})",
                  yaxis_title="RevPAR (US$)", xaxis_title="Semana", height=480, template="plotly_white", legend=dict(orientation="h", y=-0.2))
fig.write_html("../graficos/g8b_interativo_revpar.html", include_plotlyjs="cdn"); fig.show()""")
md("""**Pergunta:** (8a) onde cada hotel-semana se situa em ocupação e preço, e que hotel é? (8b) um hotel específico está acima ou abaixo dos concorrentes ao longo do tempo?
**Por que gráficos interativos:** com 1.456 pontos e 14 hotéis, o **tooltip** entrega o detalhe (hotel, semana, RevPAR, RGI, nota) sem poluir o gráfico, e a **legenda/dropdown** permitem filtrar sem criar 14 figuras. É a antecipação do que o dashboard fará.
**Conclusão:** (8a) os tiers formam **faixas de preço bem separadas**, e dentro de cada uma a diária sobe com a ocupação (como visto na correlação do notebook 02). (8b) escolhendo **The Foxglove** vê-se a linha do hotel **abaixo da dos concorrentes em todas as semanas**; escolhendo **Lantern House**, **acima em todas**: o desempenho relativo é persistente, não pontual.""")

md("""## Resumo das 8 visualizações
| # | Visualização | Pergunta | Tipo | Arquivo |
|---|---|---|---|---|
| 1 | Comparação entre tiers | como diferem ocupação, ADR e RevPAR? | barras em painéis | `graficos/g1_tiers.png` |
| 2 | Evolução temporal | como evoluem e onde estão os eventos? | linhas + faixas de evento | `g2_evolucao.png` |
| 3 | Posicionamento competitivo | quem cobra mais/menos e ocupa mais/menos? | dispersão com quadrantes | `g3_quadrantes.png` |
| 4 | Posicionamento MARS | a diária está acima ou abaixo do mercado? | barras divergentes | `g4_mars.png` |
| 5 | Cenários de avaliação | quais assuntos dominam? | barras horizontais | `g5_cenarios.png` |
| 6 | Fluxo das avaliações | de onde vêm as notas baixas e quem responde? | Sankey (Plotly) | `g6_sankey.html` |
| 7 | Nuvem de palavras | que palavras distinguem positivas e negativas? | nuvem + tabela | `g7_nuvem.png` |
| 8 | Interativos | detalhe sob demanda e comparação com pares | Plotly com tooltip/dropdown | `g8a_*.html`, `g8b_*.html` |

**Padrão visual comum:** cor por tier, títulos com conclusão, unidades nos eixos, sem 3D nem decoração.""")
build("notebooks/04_visualizacao.ipynb", C)
