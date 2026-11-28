from _nb import build
C=[]
md=lambda s:C.append(("md",s)); co=lambda s:C.append(("code",s))
md("""# 02 · Análise estatística
**Objetivo:** investigar padrões, relações e variações dos 14 hotéis de Port Alder em 2027–2028 e responder às perguntas do enunciado, **justificando cada medida escolhida**.

**Cuidados metodológicos (do enunciado/README):** (1) comparar preços **dentro do tier**; (2) não misturar granularidade diária e semanal; (3) correlação não é causalidade; (4) os dados são **sintéticos**: conclusões valem para Port Alder, não para o mercado real.""")
co("""import pandas as pd, numpy as np, matplotlib.pyplot as plt
from scipy import stats
pd.set_option("display.width",170); pd.set_option("display.max_columns",40)
plt.rcParams.update({"figure.dpi":110,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.25})
TIERS = ["luxury","upscale","boutique","midscale","economy"]   # ordem do mais caro ao mais barato
COR = {"luxury":"#4c1d95","upscale":"#2563eb","boutique":"#0d9488","midscale":"#d97706","economy":"#6b7280"}

def carregar(nome, datas=()):
    \"\"\"Lê um JSONL e converte as colunas de data (as mesmas decisões do notebook 01).\"\"\"
    df = pd.read_json(f"../dados/{nome}.jsonl", lines=True)
    for c in datas: df[c] = pd.to_datetime(df[c])
    return df

hot = carregar("hotels")
d = carregar("daily_market", ["date"]);  w = carregar("weekly_performance", ["week_start"]);  r = carregar("reviews", ["review_date","stay_date","week_start"])
d["receita_total"] = d.room_revenue + d.ancillary_revenue
d["evento"] = d.demand_event != ""
d["ano"] = d.date.dt.year
print(d.shape, w.shape, r.shape)""")

md("## 1. Retrato do mercado")
md("""### 1.1 Ocupação típica por tier: média ou mediana?
**Unidade de análise:** a noite de cada hotel (`daily_market`, n = 10.192), agrupada por tier. Comparo média e mediana, o desvio-padrão e a **assimetria** (*skew*): se a distribuição for simétrica, média e mediana coincidem; se houver cauda longa (picos de evento, por exemplo), a média é puxada para cima e a mediana descreve melhor a noite "típica".""")
co("""occ = d.groupby("tier").occupancy.agg(média="mean", mediana="median", desvio="std", mín="min", máx="max", assimetria="skew").loc[TIERS]
occ["média−mediana (p.p.)"] = ((occ["média"]-occ["mediana"])*100).round(2)
(occ.round(3))""")
co("""fig, ax = plt.subplots(figsize=(7,3.6))
ax.boxplot([d.loc[d.tier==t,"occupancy"]*100 for t in TIERS], tick_labels=TIERS, showmeans=True)
ax.set_ylabel("Ocupação diária (%)"); ax.set_title("Ocupação por tier: caixa = quartis, triângulo = média"); plt.show()""")
md("""**Escolha:** em todos os tiers a média fica ligeiramente **acima** da mediana (assimetria positiva: 0,20 a 0,41), porque as noites de evento e o verão criam uma cauda de ocupação alta. Como a diferença é pequena (0,3 a 0,9 p.p.), as duas medidas contam a mesma história, mas **adoto a mediana** como "ocupação típica": ela não é puxada pelos picos e responde à pergunta "como é uma noite normal neste tier?". A economy é o caso com maior assimetria (0,41) e, portanto, onde a escolha mais importa. Ordem típica: boutique (≈75%) > upscale ≈ luxury (≈72%) > midscale (≈67%) > economy (≈62%).""")

md("""### 1.2 Qual tier tem a diária (ADR) mais variável?
O **desvio-padrão** em dólares não serve para comparar tiers, porque um tier de ADR alto terá desvio alto só por estar numa escala maior. O correto é o **coeficiente de variação (CV = desvio ÷ média)**, que é adimensional. Calculo de duas formas:
- **CV agrupado (pooled):** todas as noites do tier juntas. Mistura variação *ao longo do ano* com diferença *entre hotéis* do mesmo tier.
- **CV dentro do hotel:** calculo o CV de cada hotel e tiro a média por tier. Isola a variação **ao longo do tempo**, que é o que a pergunta pede.""")
co("""cv_pool = d.groupby("tier").adr.agg(lambda s: s.std()/s.mean())
cv_hotel = d.groupby(["tier","hotel_id"]).adr.agg(lambda s: s.std()/s.mean()).groupby("tier").mean()
adr_t = pd.DataFrame({"ADR médio (US$)": d.groupby("tier").adr.mean(), "desvio (US$)": d.groupby("tier").adr.std(),
                      "CV agrupado": cv_pool, "CV médio dentro do hotel": cv_hotel}).loc[TIERS]
adr_t.round(3)""")
co("""# Quanto da diferença do 'boutique' vem de os hotéis do tier terem preços-base diferentes entre si?
print(hot[hot.tier=="boutique"][["hotel_id","name","base_rate"]].to_string(index=False))
print(hot.groupby("tier").base_rate.agg(lambda s: s.std()/s.mean()).round(3).loc[TIERS].rename("CV do preço-base entre hotéis do tier"))""")
md("""**Leitura:** o CV agrupado aponta o **boutique (0,24)** como o mais variável, mas isso é um **artefato de composição**: os três hotéis boutique têm preços-base bem diferentes entre si, e essa diferença entra no desvio. Medindo a variação **ao longo do ano dentro de cada hotel**, os cinco tiers ficam praticamente iguais (CV ≈ 0,17 a 0,18). A resposta honesta é: **nenhum tier se destaca em variabilidade temporal**; o boutique só parece o mais variável quando se misturam hotéis de preços distintos. (Medida correta: CV, e para a pergunta temporal, o CV *dentro do hotel*.)""")

md("""### 1.3 Distribuição de frequências das notas (1–5 estrelas)
Variável **ordinal discreta** (1 a 5), `reviews.rating`, n = 12.077 avaliações. Frequência absoluta (contagem), relativa (proporção) e acumulada (proporção até aquela nota).""")
co("""fa = r.rating.value_counts().sort_index()
tab = pd.DataFrame({"freq. absoluta": fa, "freq. relativa (%)": (fa/fa.sum()*100).round(2)})
tab["freq. acumulada (%)"] = tab["freq. relativa (%)"].cumsum().round(2)
tab.loc["Total"] = [fa.sum(), 100.0, np.nan]
display(tab)
ate3 = (r.rating<=3).mean()*100
print(f"Avaliações com até 3 estrelas: {ate3:.1f}%  ({(r.rating<=3).sum():,} de {len(r):,})")
print(f"Nota média: {r.rating.mean():.2f} | mediana: {r.rating.median():.0f} | moda: {r.rating.mode()[0]}")""")
co("""fig, ax = plt.subplots(figsize=(6.5,3.4))
ax.bar(fa.index, fa.values, color="#2563eb"); ax.set_xlabel("Nota (estrelas)"); ax.set_ylabel("Nº de avaliações")
ax.set_title("55,8% das avaliações têm até 3 estrelas"); 
for x,v in fa.items(): ax.text(x, v+40, f"{v/fa.sum()*100:.1f}%", ha="center", fontsize=9)
plt.show()""")
md("""**Leitura:** **55,8%** das avaliações têm 3 estrelas ou menos; 29,2% têm 1 ou 2. A distribuição é **achatada e levemente bimodal** (picos em 3 e 5), não uma curva em sino: o "meio" (3 estrelas) é a nota mais comum, mas 25% dão 5. Como é variável ordinal, a **mediana (3)** e a moda são mais adequadas que a média (3,31) para descrever a nota "típica". Esse resultado também é consequência da geração sintética por cenários.""")

md("## 2. Sazonalidade e eventos")
md("""### 2.1 Meses e dias da semana
Cada mês/dia da semana contém os 14 hotéis na mesma proporção, então a média geral por mês é comparável (sem viés de composição de tier para ocupação). Para a diária, uso o **índice sobre a média do próprio hotel** (ADR ÷ ADR médio do hotel), que remove a diferença de escala entre luxo e economy.""")
co("""d["adr_idx"] = d.adr / d.groupby("hotel_id").adr.transform("mean")
mes = d.groupby("month").agg(ocupação=("occupancy","mean"), ADR_US=("adr","mean"), ADR_índice=("adr_idx","mean")).round(3)
mes["ocupação"] = (mes["ocupação"]*100).round(1)
nomes = ["Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez"]; mes.index = nomes
display(mes.T)
ordem = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
dia = d.groupby("weekday").agg(ocupação=("occupancy","mean"), ADR_US=("adr","mean"), ADR_índice=("adr_idx","mean")).loc[ordem].round(3)
dia["ocupação"] = (dia["ocupação"]*100).round(1)
display(dia.T)""")
co("""fig, ax = plt.subplots(1,2, figsize=(11,3.6))
ax[0].plot(nomes, mes["ocupação"], marker="o", color="#2563eb"); ax[0].set_ylabel("Ocupação média (%)"); ax[0].set_title("Ocupação por mês (pico em agosto)")
ax[1].bar(["Seg","Ter","Qua","Qui","Sex","Sáb","Dom"], dia["ocupação"], color="#0d9488"); ax[1].set_ylabel("Ocupação média (%)"); ax[1].set_title("Ocupação por dia da semana (pico no sábado)")
ax[1].set_ylim(50,85); plt.tight_layout(); plt.show()""")
md("""**Leitura:** a ocupação sobe de ~61% em janeiro para **84% em agosto** (menor: janeiro, 60,6%); a diária acompanha: de US$ 171 em janeiro para **US$ 264 em agosto**, ou seja, a sazonalidade move preço e ocupação juntos. Na semana, o **sábado** (79,8%) e a **sexta** (75,6%) lideram, e domingo (63,4%) e segunda (63,3%) são os dias mais fracos. Quanto à diária, o sábado (US$ 241) e a sexta (US$ 226) são os mais caros e o domingo (US$ 175) o mais barato. Janeiro de 2027 começa no dia 4, o que não distorce as médias por noite.""")

md("""### 2.2 Noites com evento × noites comuns
Uma noite tem evento quando `demand_event` não está vazio (658 noites de 10.192; 6 eventos recorrentes). Comparo **dentro de cada tier** e calculo a diferença absoluta (p.p. de ocupação, US$ de diária) e relativa (%).""")
co("""ev = d.groupby(["tier","evento"]).agg(occ=("occupancy","mean"), adr=("adr","mean")).unstack()
res = pd.DataFrame({
 "ocup. comum (%)": ev[("occ",False)]*100, "ocup. evento (%)": ev[("occ",True)]*100,
 "Δ ocupação (p.p.)": (ev[("occ",True)]-ev[("occ",False)])*100,
 "ADR comum (US$)": ev[("adr",False)], "ADR evento (US$)": ev[("adr",True)],
 "Δ ADR (US$)": ev[("adr",True)]-ev[("adr",False)], "Δ ADR (%)": (ev[("adr",True)]/ev[("adr",False)]-1)*100}).loc[TIERS]
tot = d.groupby("evento").agg(occ=("occupancy","mean"), adr=("adr","mean"))
print(f"Mercado todo: ocupação {tot.occ[False]*100:.1f}% → {tot.occ[True]*100:.1f}% (+{(tot.occ[True]-tot.occ[False])*100:.1f} p.p.) | ADR US$ {tot.adr[False]:.0f} → {tot.adr[True]:.0f} (+{(tot.adr[True]/tot.adr[False]-1)*100:.1f}%)")
res.round(1)""")
co("""print(d[d.evento].groupby("demand_event").agg(noites=("adr","size"), ocup=("occupancy","mean"), adr=("adr","mean")).round(3).sort_values("ocup", ascending=False))""")
md("""**Leitura:** em média, uma noite com evento tem **+10 p.p. de ocupação** (70,3% → 80,2%) e **+20,5% na diária**. O efeito em **ocupação é parecido em todos os tiers** (+9 a +10 p.p.), mas em **dólares** o impacto na diária é bem maior no luxury (+US$ 75) do que na economy (+US$ 18), embora em **percentual** o ganho de diária fique em torno de **+20% a +21%** em todos. Ou seja: o evento é proporcionalmente igual, e o valor absoluto cresce com o patamar do hotel. *Ressalva:* os eventos coincidem com épocas específicas do ano (Regatta Week no verão, por exemplo), então parte da diferença pode ser sazonalidade, não só o evento.""")

md("## 3. Relações entre variáveis")
md("""### 3.1 Ocupação × diária: no mercado inteiro e por tier
Uso a correlação de Pearson (`r`) entre `occupancy` e `adr` nas noites. Comparo: mercado todo, por tier e por hotel.""")
co("""r_all = d.occupancy.corr(d.adr)
r_tier = d.groupby("tier").apply(lambda g: g.occupancy.corr(g.adr)).loc[TIERS]
r_hotel = d.groupby("hotel_id").apply(lambda g: g.occupancy.corr(g.adr))
print(f"Mercado inteiro: r = {r_all:.2f}")
display(r_tier.round(2).rename("r por tier").to_frame().T)
print("Por hotel: mín", r_hotel.min().round(2), "| máx", r_hotel.max().round(2))""")
co("""fig, ax = plt.subplots(1,2, figsize=(11,3.8), sharey=False)
ax[0].scatter(d.occupancy*100, d.adr, s=3, alpha=.25, color="#6b7280"); ax[0].set_title(f"Mercado inteiro: r = {r_all:.2f}")
for t in TIERS:
    g = d[d.tier==t]; ax[1].scatter(g.occupancy*100, g.adr, s=3, alpha=.25, color=COR[t], label=t)
ax[1].set_title("Mesmos dados separados por tier"); ax[1].legend(markerscale=4)
for a in ax: a.set_xlabel("Ocupação (%)"); a.set_ylabel("ADR (US$)")
plt.tight_layout(); plt.show()""")
md("""**Leitura:** a correlação é **positiva** nos dois casos, mas muda de força: **r = 0,60** no mercado inteiro e **≈ 0,95 a 0,97** dentro dos tiers (boutique é a exceção, 0,72; por hotel, 0,97 a 0,98). O mercado inteiro **subestima** a relação porque mistura hotéis de escalas de preço muito diferentes: no gráfico da esquerda, o luxo tem diária alta *mesmo com ocupação média*, o que borra a nuvem. Dentro de um tier, a relação aparece limpa: **noites mais cheias têm preço mais alto**.

*Cuidado interpretativo:* esse r tão alto é **consequência de como o dataset foi gerado** (o README diz que a ADR segue "a pressão de ocupação da noite"). Num mercado real, a relação seria bem mais ruidosa. E correlação não diz o sentido: a ocupação alta puxa o preço (revenue management) ou o preço sobe porque é alta temporada? Provavelmente os dois, mediados por sazonalidade e eventos.""")

md("""### 3.2 Nota média semanal × desempenho financeiro (mesma semana)
Unidade: **hotel-semana** (`weekly_performance`, n = 1.429 semanas com nota; 27 semanas sem avaliação ficam de fora, por não haver nota). Primeiro a correlação **geral**; depois **dentro de cada tier**; e por fim **dentro de cada hotel** (subtraindo a média do próprio hotel), para ver se, no mesmo hotel, semanas de nota melhor são semanas de receita melhor.""")
co("""ww = w.dropna(subset=["mean_rating"]).copy()
FIN = ["occupancy","adr","revpar","goppar"]
geral = {c: ww.mean_rating.corr(ww[c]) for c in FIN}
tier_ = pd.DataFrame({t: {c: g.mean_rating.corr(g[c]) for c in FIN} for t,g in ww.groupby("tier")}).T.loc[TIERS]
# dentro do hotel: tira a média do hotel de cada variável
for c in FIN+["mean_rating"]: ww[c+"_dm"] = ww[c] - ww.groupby("hotel_id")[c].transform("mean")
hotel_ = {c: ww.mean_rating_dm.corr(ww[c+"_dm"]) for c in FIN}
cmp = pd.concat([pd.Series(geral,name="geral (14 hotéis juntos)"), tier_.mean().rename("média das correlações por tier"), pd.Series(hotel_,name="dentro do hotel")],axis=1)
display(cmp.round(3)); display(tier_.round(2))
print("n semanas:", len(ww))
print("Nota média semanal por tier:", ww.groupby("tier").mean_rating.mean().round(2).loc[TIERS].to_dict())
print("RevPAR médio semanal por tier (US$):", w.groupby("tier").revpar.mean().round(0).loc[TIERS].to_dict())
print("Avaliações por hotel-semana: média %.1f, mín %d, máx %d" % (w.review_count.mean(), w.review_count.min(), w.review_count.max()))""")
co("""fig, ax = plt.subplots(1,2, figsize=(11,3.8))
for t in TIERS:
    g = ww[ww.tier==t]; ax[0].scatter(g.mean_rating, g.revpar, s=6, alpha=.4, color=COR[t], label=t)
ax[0].set_xlabel("Nota média da semana"); ax[0].set_ylabel("RevPAR (US$)"); ax[0].set_title(f"Geral: r = {geral['revpar']:.2f}, mas por tier ≈ 0"); ax[0].legend()
ax[1].scatter(ww.mean_rating_dm, ww.revpar_dm, s=6, alpha=.35, color="#6b7280"); ax[1].set_xlabel("Nota − média do hotel"); ax[1].set_ylabel("RevPAR − média do hotel (US$)")
ax[1].set_title(f"Dentro do hotel: r = {hotel_['revpar']:.2f}"); plt.tight_layout(); plt.show()""")
md("""**Leitura (e por que a correlação é provavelmente espúria):** no mercado inteiro há correlação **positiva fraca** (r ≈ 0,22 com RevPAR; 0,25 com ADR). Mas **dentro de cada tier ela some** (|r| ≤ 0,09), e **dentro de cada hotel é praticamente zero** (≈ −0,02). A explicação é um **terceiro fator (variável de confusão)**: o **tier**. Hotéis de luxo têm, ao mesmo tempo, **notas mais altas** (média semanal ≈ 3,57 contra 2,97 na economy) e **RevPAR mais alto** (≈ US$ 272 contra US$ 58). A correlação geral só reflete "luxo é caro e bem avaliado", não que a nota *cause* receita (nem o contrário). Esse é o exemplo clássico de **correlação espúria por confusão** (tipo paradoxo de Simpson). Dentro de um mesmo hotel, semanas de nota melhor **não** são semanas de receita maior: o que sustenta a ausência de relação semanal nestes dados.

*Limites:* cada semana tem em média só ~8 avaliações (mín 0, máx 27), então a nota semanal é ruidosa, o que também enfraquece correlações; e a simulação pode não ter ligado nota a receita no nível semanal.""")

md("""### 3.3 Quais notas parciais andam mais com a nota geral?
Correlação (Pearson) entre `rating` e cada subnota (1–5), com n = 12.077 avaliações.""")
co("""SUB = ["cleanliness","comfort","service_score","location_score","value_score","sleep_quality"]
cs = r[SUB+["rating"]].corr()["rating"].drop("rating").sort_values(ascending=False)
display(cs.round(3).rename("r com a nota geral").to_frame())
fig, ax = plt.subplots(figsize=(6.5,3.2)); ax.barh(cs.index[::-1], cs.values[::-1], color="#2563eb"); ax.set_xlabel("Correlação com a nota geral (r)"); ax.set_title("Limpeza, conforto e serviço andam com a nota; localização quase não"); plt.show()
print("Subnotas entre si (mais alta):"); sm = r[SUB].corr(); print(sm.where(~np.eye(6,dtype=bool)).stack().sort_values(ascending=False).head(3).round(2))""")
md("""**Leitura:** **limpeza (0,90)**, **conforto (0,89)**, **serviço (0,88)** e **sono (0,87)** andam quase junto com a nota geral; **custo-benefício (0,81)** vem logo depois; **localização (0,17)** quase **não** se relaciona com a nota. Isso é coerente com o README: o cenário `location` gera só notas 4 e 5, e hotéis ruins em outros aspectos continuam com localização aceitável. Atenção: subnotas e nota geral vêm **da mesma avaliação**, então a relação é em parte "mecânica", e as quatro primeiras são altamente correlacionadas entre si (multicolinearidade), por isso não dá para dizer qual delas "pesa mais" só com este número.""")

md("## 4. Projeção para 2029: um hotel, extrapolação simples")
md("""**Hotel escolhido: H03 · Marisol Bay Resort** (luxury, 212 quartos), o maior em receita (cerca de 22% do total da associação). **Variável:** receita total (quartos + ancilares), por noite (`room_revenue + ancillary_revenue`).

**Primeiro, uma armadilha do calendário.** O período começa em 04/01/2027, então 2027 tem **362 noites** e 2028 (bissexto) tem **366**. Comparar os totais anuais embute +1,1% de crescimento só por ter mais dias. Verifico isso antes de extrapolar.""")
co("""h3 = d[d.hotel_id=="H03"]
ano = h3.groupby("ano").agg(noites=("date","count"), receita=("receita_total","sum"), ocup=("occupancy","mean"), adr=("adr","mean"))
ano["receita/noite"] = ano.receita/ano.noites
print(ano.round(1)); 
g_total = ano.receita[2028]/ano.receita[2027]-1; g_noite = ano["receita/noite"][2028]/ano["receita/noite"][2027]-1
tot_assoc = d.groupby("ano").receita_total.sum()
print(f"H03 = {ano.receita[2028]/tot_assoc[2028]*100:.1f}% da receita total da associação em 2028")
print(f"Crescimento do total anual: {g_total*100:+.2f}%  |  crescimento da receita POR NOITE: {g_noite*100:+.2f}%")""")
md("""**Método.** Extrapolação linear simples, em 3 passos:
1. Perfil sazonal: receita média **por noite** de cada mês em 2028 (o ano mais recente e completo).
2. Tendência: aplico a variação da receita **por noite** entre 2027 e 2028 (a única tendência que os dados permitem medir).
3. Multiplico pelo número de noites de cada mês em 2029 (365, não bissexto).

Comparo com a extrapolação **ingênua** (total de 2028 × (1 + crescimento do total)), que carregaria o efeito calendário.""")
co("""h3 = h3.assign(mes=h3.date.dt.month)
rpn = h3.groupby(["ano","mes"]).receita_total.sum() / h3.groupby(["ano","mes"]).size()   # receita por noite, por mês e ano
noites_2029 = pd.Series([pd.Period(f"2029-{m:02d}").days_in_month for m in range(1,13)], index=range(1,13))
def proj(g): return (rpn[2028]*(1+g)*noites_2029)
base = proj(g_noite)
ingenuo = ano.receita[2028]*(1+g_total)
cen = pd.DataFrame({"hipótese de variação da receita/noite": ["−3%", f"observada ({g_noite*100:+.2f}%)", "+3%"],
                    "receita 2029 (US$ milhões)": [proj(-0.03).sum()/1e6, base.sum()/1e6, proj(0.03).sum()/1e6]}).round(2)
display(cen)
print(f"Receita 2028 real: US$ {ano.receita[2028]/1e6:.2f} mi | 2027: US$ {ano.receita[2027]/1e6:.2f} mi")
print(f"Projeção 2029 (método calendário-ajustado): US$ {base.sum()/1e6:.2f} mi  ({(base.sum()/ano.receita[2028]-1)*100:+.2f}% vs 2028)")
print(f"Projeção ingênua (total×(1+g)):              US$ {ingenuo/1e6:.2f} mi  ({(ingenuo/ano.receita[2028]-1)*100:+.2f}% vs 2028)")""")
co("""fig, ax = plt.subplots(figsize=(9,3.6))
x = np.arange(1,13)
ax.plot(x, rpn[2027].reindex(x).values*noites_2029.values/1e6, marker="o", color="#9ca3af", label="2027 (receita/noite × nº de noites de 2029)")
ax.plot(x, rpn[2028].reindex(x)*noites_2029.values/1e6, marker="o", color="#2563eb", label="2028 (idem)")
ax.plot(x, base.values/1e6, marker="s", ls="--", color="#d97706", label="2029 projetado")
ax.set_xticks(x, nomes); ax.set_ylabel("Receita mensal (US$ milhões)"); ax.set_title("H03: o perfil sazonal de 2029 repete o de 2028 (variação mínima)"); ax.legend(fontsize=8); plt.show()""")
md("""**Resultado:** a receita por noite praticamente **não cresceu** entre 2027 e 2028 (variação de −0,1%), de modo que a projeção de 2029 fica **em torno de US$ 26,3 milhões**, ou seja, **estável**, próxima à de 2028. A projeção ingênua daria US$ 26,65 mi (+1,0% sobre 2028), mas esse "crescimento" é um **efeito de calendário** (366 noites contra 362).

**Limitações (o que torna essa projeção frágil):**
- **Só 2 pontos anuais** (e o 1º ano está incompleto, começa em 4/1): impossível separar tendência real de ruído.
- Uma **linha reta** assume que o futuro repete o passado: não há choque de demanda, novos concorrentes, obras, mudança de preço-base.
- **Dados sintéticos:** o "crescimento" depende do gerador, não de um mercado real.
- **Eventos** e sazonalidade são tratados como fixos; se Regatta Week mudar de data, a projeção mensal erra.
- O intervalo de ±3% é uma **sensibilidade ilustrativa**, não um intervalo de confiança estatístico.

Isto é uma **extrapolação**, não uma previsão garantida.""")

md("## 5. Conclusão estatística")
md("""**Mercado.** A noite típica (mediana) tem ocupação de ~75% no boutique, ~72% no upscale e luxury, ~67% no midscale e ~62% na economy. A diária parece mais variável no boutique (CV 0,24), mas isso vem da diferença entre hotéis; **ao longo do ano e dentro de cada hotel a variabilidade é igual em todos os tiers (CV ≈ 0,18)**. Entre as avaliações, **55,8% têm até 3 estrelas** e 29,2% têm 1 ou 2; a nota típica é 3.

**Sazonalidade.** Agosto é o pico (84% de ocupação, diária média de US$ 264) e janeiro o vale (61%, US$ 171); o sábado é o dia mais forte e domingo/segunda os mais fracos. Noites com evento têm **+10 p.p. de ocupação e +20% de diária**, com efeito percentual semelhante em todos os tiers (em dólares, o luxo ganha mais).

**Relações.** Ocupação e diária se movem juntas (r = 0,60 no mercado; ≈ 0,95 dentro dos tiers), em boa parte porque o gerador dos dados as acopla. A relação entre **nota semanal e receita** (r ≈ 0,22) **desaparece dentro de cada tier e de cada hotel**: é uma **correlação espúria** causada pelo fato de hotéis caros terem notas mais altas. Entre as subnotas, **limpeza, conforto, serviço e sono** acompanham a nota geral (r ≈ 0,87–0,90); a localização quase não.

**Projeção.** Para o H03, a receita de 2029 fica estável, em torno de US$ 26,3 mi; o aparente crescimento anual de ~1% é efeito de 2028 ser bissexto e de 2027 começar em 4/1. A extrapolação tem forte fragilidade (2 anos de dados, dados sintéticos) e **não é previsão**.

**Limite geral:** o dataset é sintético; as conclusões valem para Port Alder simulada e não provam causalidade.""")
build("notebooks/02_estatistica.ipynb", C)
