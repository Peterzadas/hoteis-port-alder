from _nb import build
from _sql import Q
C=[]
md=lambda s:C.append(("md",s)); co=lambda s:C.append(("code",s))
md("""# 03 · Modelagem e banco de dados
**Objetivo:** organizar os 7 arquivos em um banco relacional (SQLite), demonstrar integridade e responder às perguntas de negócio **somente com SQL**.

Ordem seguida: **modelar antes de criar** → analisar normalização → criar o banco com restrições → carregar via Python → verificar integridade → consultas.""")
co("""import sqlite3, os, sys, json, pandas as pd, numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
pd.set_option("display.width",170); pd.set_option("display.max_columns",40); pd.set_option("display.max_colwidth",60)
def carregar(n, datas=()):
    df = pd.read_json(f"../dados/{n}.jsonl", lines=True)
    for c in datas: df[c] = pd.to_datetime(df[c])
    return df
hot=carregar("hotels"); rt=carregar("room_types"); dm=carregar("daily_market",["date"]); wk=carregar("weekly_performance",["week_start"])
rd=carregar("rate_decisions",["week_start"]); rv=carregar("reviews",["review_date","stay_date","week_start"]); sc=carregar("review_scenarios")
print("tabelas carregadas:", len(hot),len(rt),len(dm),len(wk),len(rd),len(rv),len(sc))""")
md("""## 1. Modelagem: entidades, chaves e cardinalidades
| Entidade | Chave primária | Chaves estrangeiras | Granularidade |
|---|---|---|---|
| `hotels` | `hotel_id` | — | 1 hotel |
| `hotel_amenities` *(nova, vem da lista `amenities`)* | (`hotel_id`, `amenity`) | `hotel_id → hotels` | 1 hotel × 1 comodidade |
| `room_types` | `room_type_id` (+ única `hotel_id`,`room_type`) | `hotel_id → hotels` | 1 tipo de quarto de 1 hotel |
| `daily_market` | (`hotel_id`, `date`) | `hotel_id → hotels` | 1 hotel × 1 noite |
| `weekly_performance` | (`hotel_id`, `week_start`) | `hotel_id → hotels` | 1 hotel × 1 semana |
| `rate_decisions` | `decision_id` (+ única `hotel_id`,`week_start`) | (`hotel_id`,`week_start`) `→ weekly_performance` | 1 decisão semanal |
| `reviews` | `review_id` | `hotel_id → hotels`; `scenario_id → review_scenarios`; (`hotel_id`,`week_start`) `→ weekly_performance`; (`hotel_id`,`room_type`) `→ room_types` | 1 avaliação |
| `review_scenarios` | `scenario_id` | — | 1 cenário |

**Cardinalidades:** `hotels` 1:N `hotel_amenities`, `room_types`, `daily_market`, `weekly_performance`, `rate_decisions`, `reviews` · `review_scenarios` 1:N `reviews` · `weekly_performance` 1:N `reviews` · `weekly_performance` 1:(0..1) `rate_decisions` (a última semana de cada hotel não tem decisão: 104 semanas, 103 decisões) · `room_types` 1:N `reviews`.

Antes de fixar as FKs que o README não declara, **verifico nos dados** (e não presumo):""")
co("""# (hotel_id, room_type) das avaliações existe em room_types? A semana da avaliação existe na semanal?
k = set(zip(rt.hotel_id, rt.room_type)); print("reviews → room_types:", sum((a,b) in k for a,b in zip(rv.hotel_id, rv.room_type)), "de", len(rv), "casam")
print("room_types: (hotel_id, room_type) único?", not rt.duplicated(["hotel_id","room_type"]).any())
print("comp_set == tier em todos os hotéis?", (hot.tier==hot.comp_set).all())""")
md("### Diagrama Entidade-Relacionamento")
co("""def desenhar_er(caminho):
    fig, ax = plt.subplots(figsize=(17, 10)); ax.set_xlim(0,100); ax.set_ylim(0,66); ax.axis("off")
    W = 16.5
    E = {  # nome: (x, y_topo, cor, linhas)
     "hotels":            (37, 62, "#4c1d95", ["PK hotel_id","name, brand, tier, comp_set","rooms, opened_year, base_rate","positioning_index","distance_to_water_km","neighbourhood, city"]),
     "hotel_amenities":   (8,  62, "#6b7280", ["PK/FK hotel_id","PK amenity"]),
     "review_scenarios":  (83, 62, "#d97706", ["PK scenario_id","label, rating_band","trigger, expected_sentiment","recovery_action","share_of_reviews"]),
     "room_types":        (0.5, 34, "#0d9488", ["PK room_type_id","FK hotel_id","room_type (único c/ hotel)","rooms, max_occupancy","size_sqm, view","bar_rate, rate_premium_pct"]),
     "daily_market":      (20.5, 34, "#2563eb", ["PK/FK hotel_id","PK date","season, demand_event","rooms_sold/available","adr, occupancy, revpar...","mars_rate, rate_action","rgi, ari, mpi (+ ~35 cols)"]),
     "rate_decisions":    (40.5, 34, "#2563eb", ["PK decision_id","FK hotel_id + week_start","action, mars_rate","expected_revpar","realised_revpar","outcome"]),
     "weekly_performance":(60.5, 34, "#2563eb", ["PK/FK hotel_id","PK week_start","occupancy, adr, revpar","rgi, ari, mpi, goppar","mean_rating, response_rate","(+ ~25 colunas)"]),
     "reviews":           (83, 34, "#d97706", ["PK review_id","FK hotel_id","FK scenario_id","FK hotel_id + week_start","FK hotel_id + room_type","rating, 6 subnotas","text, sentiment, response_*"]),
    }
    box = {}
    for n,(x,y,cor,ls) in E.items():
        h = 6.5 + 1.85*len(ls)
        ax.add_patch(FancyBboxPatch((x,y-h),W,h,boxstyle="round,pad=0.2",fc="white",ec=cor,lw=2))
        ax.add_patch(FancyBboxPatch((x,y-4),W,4,boxstyle="round,pad=0.2",fc=cor,ec=cor))
        ax.text(x+W/2,y-2,n,color="white",ha="center",va="center",fontsize=11,fontweight="bold")
        for i,l in enumerate(ls): ax.text(x+0.8,y-6.2-i*1.85,l,fontsize=8.3,family="monospace",va="center")
        box[n]=(x,y,h)
    cx=lambda n: box[n][0]+W/2
    top=lambda n:(cx(n), box[n][1]); bot=lambda n:(cx(n), box[n][1]-box[n][2])
    midL=lambda n:(box[n][0], box[n][1]-box[n][2]/2); midR=lambda n:(box[n][0]+W, box[n][1]-box[n][2]/2)
    def linha(pts): ax.plot([p[0] for p in pts],[p[1] for p in pts],color="#374151",lw=1.4,zorder=0)
    def rot(x,y,t,ha="center"): ax.text(x,y,t,fontsize=10,fontweight="bold",color="#b91c1c",ha=ha,va="center",bbox=dict(fc="white",ec="none",pad=0.6))
    # hotels -> tabelas filhas (barramento horizontal)
    hb = bot("hotels"); ybus = hb[1]-3.5
    linha([hb,(hb[0],ybus)]); rot(hb[0]+1.2,hb[1]-1.6,"1")
    kids = ["room_types","daily_market","rate_decisions","weekly_performance","reviews"]
    linha([(cx(kids[0]),ybus),(cx(kids[-1]),ybus)])
    for n in kids:
        t=top(n); linha([(t[0],ybus),t]); rot(t[0],t[1]+1.8,"N")
    # hotels - hotel_amenities
    a=midR("hotel_amenities"); b=midL("hotels"); linha([a,b]); rot(a[0]+2,a[1]+1.4,"N"); rot(b[0]-2,b[1]+1.4,"1")
    # review_scenarios -> reviews (vertical direto, fora do barramento)
    s=(cx("review_scenarios"),box["review_scenarios"][1]-box["review_scenarios"][2]); r=(cx("reviews"),box["reviews"][1])
    # sobe o barramento até antes: o barramento termina no centro de reviews; a linha de scenarios usa x deslocado
    xs = cx("reviews")+5.5; linha([(xs,s[1]),(xs,r[1])]); rot(xs+1.2,s[1]-1.6,"1"); rot(xs+1.2,r[1]+1.8,"N")
    # rate_decisions - weekly_performance  e  weekly - reviews (ligações curtas)
    a=midR("rate_decisions"); b=midL("weekly_performance"); linha([a,b]); ax.text((a[0]+b[0])/2,a[1]+1.6,"0..1 : 1",fontsize=8.5,fontweight="bold",color="#b91c1c",ha="center")
    a=midR("weekly_performance"); b=midL("reviews"); linha([a,b]); ax.text((a[0]+b[0])/2,a[1]+1.6,"1 : N",fontsize=8.5,fontweight="bold",color="#b91c1c",ha="center")
    # reviews - room_types (por baixo)
    xr=box["reviews"][0]+4; xt=box["room_types"][0]+4; yb=min(box["reviews"][1]-box["reviews"][2], box["room_types"][1]-box["room_types"][2])-4
    linha([(xr,box["reviews"][1]-box["reviews"][2]),(xr,yb),(xt,yb),(xt,box["room_types"][1]-box["room_types"][2])])
    rot(xr,box["reviews"][1]-box["reviews"][2]-1.8,"N"); rot(xt,box["room_types"][1]-box["room_types"][2]-1.8,"1")
    ax.text(50,yb-1.5,"reviews (hotel_id, room_type) → room_types (hotel_id, room_type)",fontsize=8.5,ha="center",color="#374151")
    ax.set_title("Diagrama ER · Port Alder (SQLite) · PK = chave primária · FK = chave estrangeira · 1:N = um-para-muitos", fontsize=12, pad=6)
    plt.savefig(caminho, dpi=150, bbox_inches="tight", facecolor="white"); plt.show()
os.makedirs("../banco", exist_ok=True)
desenhar_er("../banco/diagrama_er.png")""")
md("""**Como ler:** `hotels` é o centro (1:N com todas as tabelas de fato). `weekly_performance` é o elo entre decisões e avaliações (as duas apontam para a mesma semana do mesmo hotel). `review_scenarios` explica *por que* a avaliação existe. A linha inferior liga `reviews` a `room_types` (tipo de quarto onde o hóspede ficou).""")
md("""## 2. Normalização: redundâncias e decisões
Procuro informação que está **repetida** porque já existe em outra tabela. Em vez de supor, **provo** com os dados.""")
co("""# (a) nome, tier e comp_set repetidos em daily_market e weekly_performance
for nome, df in [("daily_market",dm),("weekly_performance",wk)]:
    m = df.merge(hot[["hotel_id","name","tier","comp_set"]], on="hotel_id", suffixes=("","_h"))
    print(nome, "| nome igual ao cadastro:", (m.hotel_name==m.name).all(), "| tier igual:", (m.tier==m.tier_h).all(), "| comp_set igual:", (m.comp_set==m.comp_set_h).all())
# (b) tier repetido em room_types
print("room_types.tier == hotels.tier:", (rt.merge(hot[["hotel_id","tier"]],on="hotel_id",suffixes=("","_h")).eval("tier==tier_h")).all())
# (c) available_rooms é só um alias de rooms_available
print("daily: available_rooms == rooms_available:", (dm.available_rooms==dm.rooms_available).all())
# (d) agregados em hotels (review_count, lifetime_rating, shares) conferem com o que se calcula de reviews?
calc = rv.groupby("hotel_id").agg(n=("rating","size"), nota=("rating","mean"), s5=("rating",lambda s:(s==5).mean()), s12=("rating",lambda s:(s<=2).mean()))
cmp_ = hot.set_index("hotel_id")[["review_count","lifetime_rating","share_rating_5","share_rating_1_2"]].join(calc)
print("review_count igual:", (cmp_.review_count==cmp_.n).all(), "| nota máx. diferença:", (cmp_.lifetime_rating-cmp_.nota).abs().max().round(4),
      "| share5 máx. dif.:", (cmp_.share_rating_5-cmp_.s5).abs().max().round(4), "| share1-2 máx. dif.:", (cmp_.share_rating_1_2-cmp_.s12).abs().max().round(4))""")
md("""| # | Redundância encontrada | Decisão no banco | Justificativa |
|---|---|---|---|
| a | `hotel_name`, `tier`, `comp_set` em `daily_market` e `weekly_performance` (idênticos ao cadastro) | **Removidos** dessas tabelas; vêm do `JOIN` com `hotels` | Dependência transitiva (3FN): nome/tier dependem do hotel, não da noite. Repetir 10.192 + 1.456 vezes aumenta tamanho e risco de inconsistência (renomear um hotel exigiria milhares de updates). |
| b | `tier` em `room_types` | **Removido** | Mesma razão: é atributo do hotel. |
| c | `available_rooms` (alias de `rooms_available`) | **Removido** | Coluna duplicada, sem informação nova. |
| d | `review_count`, `lifetime_rating`, `share_rating_5`, `share_rating_1_2` em `hotels` | **Removidos**; calculados por *view* `v_hotel_avaliacoes` | São agregados derivados de `reviews` (conferem, a menos de arredondamento). Guardá-los exigiria atualizar a cada nova avaliação. |
| e | `comp_set` é igual a `tier` (14 de 14) | **Mantido** em `hotels` | É um conceito de negócio distinto (grupo de pares do MARS) que *hoje* coincide com o tier; pode divergir no futuro. |
| f | Lista `amenities` na célula | **Nova tabela** `hotel_amenities` | 1ª forma normal: valores atômicos. |
| g | Métricas derivadas (`revpar`, `trevpar`, `occupancy`...) em `daily`/`weekly` | **Mantidas** (desnormalização consciente) | São deriváveis de colunas da própria linha, mas (1) são lidas o tempo todo e recalcular em cada consulta é desperdício, (2) `rgi/ari/mpi` e `comp_set_*` usam **ponderações do README que não dá para recalcular** só com as outras colunas. Custo aceito: a consistência foi verificada na etapa 1. |
| h | `demand_event` como texto | **Mantido** | Só 6 nomes; uma tabela `eventos` seria 3FN "de livro", mas adicionaria um JOIN a toda análise de sazonalidade sem ganho real. |

**Resposta à pergunta do enunciado ("vale normalizar tudo?"):** não. Normalizar remove redundância *perigosa* (a, b, c, d, f: dados que podem divergir) e mantém a redundância *funcional* (g, h: velocidade e preservação de métricas que dependem de regras de negócio). Para quem consome, uma *view* devolve a visão "achatada" sem duplicar dados.""")
md("## 3. Criação do banco (SQLite) com restrições de integridade")
co("""def tipo(s):
    return "INTEGER" if (pd.api.types.is_bool_dtype(s) or pd.api.types.is_integer_dtype(s)) else ("REAL" if pd.api.types.is_float_dtype(s) else "TEXT")
def cols_ddl(df, drop=()):
    \"\"\"Gera 'coluna TIPO' para cada coluna do DataFrame (usada nas 2 tabelas largas de métricas).\"\"\"
    return ",\\n  ".join(f'"{c}" {tipo(df[c])}' for c in df.columns if c not in drop)

DDL = f'''
PRAGMA foreign_keys = ON;
CREATE TABLE hotels (
  hotel_id TEXT PRIMARY KEY, name TEXT NOT NULL, brand TEXT,
  tier TEXT NOT NULL CHECK (tier IN ('luxury','upscale','boutique','midscale','economy')),
  rooms INTEGER NOT NULL CHECK (rooms > 0), opened_year INTEGER, distance_to_water_km REAL,
  neighbourhood TEXT, comp_set TEXT NOT NULL, positioning_index REAL, base_rate REAL, city TEXT
);
CREATE TABLE hotel_amenities (
  hotel_id TEXT NOT NULL REFERENCES hotels(hotel_id), amenity TEXT NOT NULL,
  PRIMARY KEY (hotel_id, amenity)
);
CREATE TABLE room_types (
  room_type_id TEXT PRIMARY KEY, hotel_id TEXT NOT NULL REFERENCES hotels(hotel_id),
  room_type TEXT NOT NULL, rooms INTEGER CHECK (rooms > 0), max_occupancy INTEGER, size_sqm REAL,
  rate_premium_pct REAL, bar_rate REAL, "view" TEXT,
  UNIQUE (hotel_id, room_type)
);
CREATE TABLE review_scenarios (
  scenario_id TEXT PRIMARY KEY, label TEXT NOT NULL, share_of_reviews REAL, rating_band TEXT,
  "trigger" TEXT, expected_sentiment TEXT, recovery_action TEXT
);
CREATE TABLE weekly_performance (
  {cols_ddl(wk, drop=("hotel_name","tier","comp_set"))},
  PRIMARY KEY (hotel_id, week_start),
  FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id),
  CHECK (occupancy BETWEEN 0 AND 1)
);
CREATE TABLE daily_market (
  {cols_ddl(dm, drop=("hotel_name","tier","comp_set","available_rooms"))},
  PRIMARY KEY (hotel_id, "date"),
  FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id),
  CHECK (occupancy BETWEEN 0 AND 1),
  CHECK (rate_action IN ('raise','hold','lower'))
);
CREATE TABLE rate_decisions (
  {cols_ddl(rd)},
  PRIMARY KEY (decision_id), UNIQUE (hotel_id, week_start),
  FOREIGN KEY (hotel_id, week_start) REFERENCES weekly_performance(hotel_id, week_start),
  CHECK (action IN ('raise','hold','lower')), CHECK (outcome IN ('better','in line','worse'))
);
CREATE TABLE reviews (
  {cols_ddl(rv)},
  PRIMARY KEY (review_id),
  FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id),
  FOREIGN KEY (scenario_id) REFERENCES review_scenarios(scenario_id),
  FOREIGN KEY (hotel_id, week_start) REFERENCES weekly_performance(hotel_id, week_start),
  FOREIGN KEY (hotel_id, room_type) REFERENCES room_types(hotel_id, room_type),
  CHECK (rating BETWEEN 1 AND 5),
  CHECK (cleanliness BETWEEN 1 AND 5 AND comfort BETWEEN 1 AND 5 AND service_score BETWEEN 1 AND 5
         AND location_score BETWEEN 1 AND 5 AND value_score BETWEEN 1 AND 5 AND sleep_quality BETWEEN 1 AND 5)
);
CREATE INDEX ix_daily_date   ON daily_market(\\"date\\");
CREATE INDEX ix_reviews_hotel ON reviews(hotel_id, week_start);
CREATE VIEW v_hotel_avaliacoes AS
  SELECT hotel_id, COUNT(*) AS review_count, ROUND(AVG(rating),3) AS lifetime_rating,
         ROUND(AVG(rating = 5),3) AS share_rating_5, ROUND(AVG(rating <= 2),3) AS share_rating_1_2
  FROM reviews GROUP BY hotel_id;
CREATE VIEW v_daily AS
  SELECT d.*, h.name AS hotel_name, h.tier, h.comp_set FROM daily_market d JOIN hotels h USING (hotel_id);
'''
print(DDL[:1800], "\\n[...] (o restante é gerado por cols_ddl; DDL completo salvo em banco/schema.sql)")
os.makedirs("../banco", exist_ok=True)
open("../banco/schema.sql","w").write(DDL)""")
md("""**Restrições usadas e por quê:** `PRIMARY KEY` (identidade), `FOREIGN KEY` simples e **compostas** (`hotel_id`+`week_start`), `UNIQUE` (um tipo de quarto por nome em cada hotel), `NOT NULL` nos campos que não podem faltar, `CHECK` para domínios (ocupação 0–1, notas 1–5, ações permitidas), `PRAGMA foreign_keys = ON` (no SQLite as FKs só valem se ligadas **em cada conexão**). Colunas `view` e `trigger` são palavras reservadas do SQL, por isso vão entre aspas.""")
md("## 4. Carga dos dados via Python")
co("""DB = "../banco/database.db"
if os.path.exists(DB): os.remove(DB)
con = sqlite3.connect(DB); con.executescript(DDL)

def preparar(df):
    \"\"\"Datas → texto ISO (AAAA-MM-DD); booleanos → 0/1 (SQLite não tem tipos data/bool).\"\"\"
    df = df.copy()
    for c in df.columns:
        if str(df[c].dtype).startswith("datetime"): df[c] = df[c].dt.strftime("%Y-%m-%d")
        elif df[c].dtype == bool: df[c] = df[c].astype(int)
    return df

am = hot[["hotel_id","amenities"]].explode("amenities").rename(columns={"amenities":"amenity"})
# ordem importa: pais antes de filhos (por causa das FKs)
cargas = [("hotels", hot.drop(columns=["amenities","review_count","lifetime_rating","share_rating_5","share_rating_1_2"])),
          ("hotel_amenities", am), ("review_scenarios", sc), ("room_types", rt.drop(columns=["tier"])),
          ("weekly_performance", wk.drop(columns=["hotel_name","tier","comp_set"])),
          ("daily_market", dm.drop(columns=["hotel_name","tier","comp_set","available_rooms"])),
          ("rate_decisions", rd), ("reviews", rv)]
for nome, df in cargas:
    preparar(df).to_sql(nome, con, if_exists="append", index=False)
con.commit()
print(pd.read_sql_query("SELECT name AS tabela, (SELECT 1) AS ok FROM sqlite_master WHERE type='table' ORDER BY name", con).tabela.tolist())
cont = {n: con.execute(f"SELECT COUNT(*) FROM {n}").fetchone()[0] for n,_ in cargas}
esperado = {"hotels":14,"hotel_amenities":len(am),"review_scenarios":11,"room_types":42,"weekly_performance":1456,"daily_market":10192,"rate_decisions":1442,"reviews":12077}
pd.DataFrame({"linhas no banco":cont,"esperado":esperado}).assign(ok=lambda x:x["linhas no banco"]==x.esperado)""")
md("## 5. Verificação de integridade (com SQL)")
co("""fk = con.execute("PRAGMA foreign_key_check").fetchall()
print("PRAGMA foreign_key_check → violações:", len(fk))
orfaos = {
 "avaliações → hotel inexistente":     "SELECT COUNT(*) FROM reviews r LEFT JOIN hotels h ON h.hotel_id=r.hotel_id WHERE h.hotel_id IS NULL",
 "decisões → hotel inexistente":       "SELECT COUNT(*) FROM rate_decisions r LEFT JOIN hotels h ON h.hotel_id=r.hotel_id WHERE h.hotel_id IS NULL",
 "registros diários → hotel inexistente": "SELECT COUNT(*) FROM daily_market d LEFT JOIN hotels h ON h.hotel_id=d.hotel_id WHERE h.hotel_id IS NULL",
 "semanais → hotel inexistente":       "SELECT COUNT(*) FROM weekly_performance w LEFT JOIN hotels h ON h.hotel_id=w.hotel_id WHERE h.hotel_id IS NULL",
 "avaliações → cenário inexistente":   "SELECT COUNT(*) FROM reviews r LEFT JOIN review_scenarios s ON s.scenario_id=r.scenario_id WHERE s.scenario_id IS NULL",
 "avaliações → semana inexistente":    "SELECT COUNT(*) FROM reviews r LEFT JOIN weekly_performance w ON w.hotel_id=r.hotel_id AND w.week_start=r.week_start WHERE w.hotel_id IS NULL",
 "decisões → semana inexistente":      "SELECT COUNT(*) FROM rate_decisions r LEFT JOIN weekly_performance w ON w.hotel_id=r.hotel_id AND w.week_start=r.week_start WHERE w.hotel_id IS NULL",
 "avaliações → tipo de quarto inexistente": "SELECT COUNT(*) FROM reviews r LEFT JOIN room_types t ON t.hotel_id=r.hotel_id AND t.room_type=r.room_type WHERE t.hotel_id IS NULL",
}
pd.Series({k: con.execute(q).fetchone()[0] for k,q in orfaos.items()}, name="registros órfãos").to_frame()""")
co("""# As restrições realmente funcionam? Tento inserir dados inválidos (cada tentativa deve FALHAR) e desfaço.
con.execute("PRAGMA foreign_keys = ON")
testes = {"avaliação de hotel inexistente": "INSERT INTO reviews (review_id,hotel_id,week_start,scenario_id,rating,room_type) VALUES ('TESTE','H99','2027-01-04','delight',5,'x')",
          "nota 7 (fora de 1–5)":           "UPDATE reviews SET rating = 7 WHERE review_id = 'R000001'",
          "ação de preço inválida":          "UPDATE rate_decisions SET action = 'dobrar' WHERE decision_id = (SELECT MIN(decision_id) FROM rate_decisions)",
          "apagar hotel que tem filhos":     "DELETE FROM hotels WHERE hotel_id = 'H01'"}
for nome, sql in testes.items():
    try: con.execute(sql); print("⚠️ ACEITOU (problema!):", nome)
    except sqlite3.IntegrityError as e: print("✅ bloqueado:", nome, "→", e)
con.rollback()
print("v_hotel_avaliacoes confere com o cadastro original:", pd.read_sql_query("SELECT * FROM v_hotel_avaliacoes", con).set_index("hotel_id").review_count.equals(cmp_.review_count.rename("review_count")))""")
md("""**Conclusão da integridade:** zero órfãos em todas as relações, `PRAGMA foreign_key_check` vazio, e as restrições bloqueiam inserções inválidas. O banco é consistente com a documentação.""")
md("""## 6. Consultas de negócio (somente SQL)
Cada consulta traz **objetivo → SQL → resultado → interpretação**. Todas rodam em `banco/database.db`.""")
def consulta(n, titulo, objetivo, interp):
    md(f"### Consulta {n} · {titulo}\n**Objetivo:** {objetivo}")
    co(f'sql{n} = """{Q[n]}"""\nq{n} = pd.read_sql_query(sql{n}, con)\nq{n}')
    md(f"**Interpretação:** {interp}")
consulta(1,"Ranking de hotéis por receita total em cada ano",
 "Ordenar os 14 hotéis pela receita total (quartos + ancilares) por ano. `RANK() OVER (PARTITION BY ano)` numera dentro de cada ano. *Atenção:* 2027 tem 362 noites e 2028 tem 366 (a série começa em 04/01/2027).",
 "O **ranking é idêntico nos dois anos**. O **Marisol Bay Resort (luxury, 212 quartos) lidera com US$ 26,1 mi em 2027 e 26,4 mi em 2028**, 1,6× o segundo (Seabright Grand, upscale, 240 quartos). A receita acompanha o **tamanho e o tier**: o Copper Meridian (luxury, só 96 quartos) fica em 5º, atrás de hotéis upscale maiores. A pequena alta de 2027 para 2028 é em grande parte efeito das 4 noites a mais (ver notebook 02).")
consulta(2,"Ocupação e diária médias por tier e estação",
 "Mostrar a sazonalidade **dentro de cada tier** (sem misturar categorias). A ocupação é ponderada por quartos (`SUM(vendidos)/SUM(disponíveis)`); a diária é mostrada como média simples das noites e como média ponderada pelos quartos vendidos (`SUM(receita)/SUM(vendidos)`).",
 "**O verão é a alta temporada em todos os tiers** (ocupação de 71,8% na economy a 86,7% no boutique) e o **inverno é o vale** (54,0% na economy a 66,1% no boutique); primavera e outono são quase iguais. A diária acompanha: no luxury, de **US$ 313 no inverno para US$ 441 no verão (+41%)**; na economy, de US$ 79 para US$ 109 (+39%): a oscilação percentual é parecida entre tiers. A diária ponderada é maior que a média simples porque as noites cheias (mais quartos vendidos) são também as mais caras.")
consulta(3,"Hotéis com mais de 30% de avaliações de 1 ou 2 estrelas",
 "Identificar hotéis com proporção alta de insatisfação. `HAVING` filtra **grupos** (hotéis) depois do `GROUP BY`; `WHERE` não serve aqui porque a proporção só existe após agrupar.",
 "**Sete hotéis** passam de 30%: Northgate Inn (39,1%), Ridgeline Motor Inn (36,4%), Wren Rooms (35,6%), Kestrel Park (35,2%), Willowmere Lodge (32,5%), Cedar & Salt (31,6%) e Paloma Court (30,3%). Predominam **economy e midscale**, mas há também um boutique e um upscale. O corte é sensível: The Foxglove (29,9%) e Seabright Grand (29,1%) ficam **por pouco** de fora; vale olhar o ranking completo e não só a linha de corte.")
consulta(4,"Cenários de avaliação: volume, nota média e ação recomendada",
 "Juntar `reviews` a `review_scenarios` (JOIN) para ver quantas avaliações cada cenário gerou, a nota média e o que o hotel deve fazer. Usei `LEFT JOIN` a partir dos cenários para que um cenário sem avaliações aparecesse (nenhum ficou de fora: são os 11).",
 "Os cenários positivos (`delight` 4,84; `location` 4,58; `service_recovery` 4,33) dominam as notas altas. Os piores são **`billing` (1,63) e `cleanliness` (1,69)**, seguidos de `noise` (2,42) e `room_condition` (2,48). Esses quatro cenários somam **4.546 avaliações (≈ 38% do total)** e todos têm ação corretiva operacional clara (auditar a fatura, limpar de novo, trocar o quarto, abrir ordem de manutenção): são os temas com maior potencial de melhoria. Note que `service_recovery` tem nota 4,33: **resolver bem um problema durante a estadia** ainda gera avaliação alta.")
consulta(5,"Resultado da semana seguinte após aumentar, manter ou reduzir o preço",
 "Para cada ação de preço, qual proporção das decisões teve resultado `better` (RevPAR da semana seguinte > +1,5% sobre a semana da decisão)? **Atenção:** isto mede associação, **não causalidade**.",
 "As proporções de resultado **melhor** são parecidas: **raise 38,3%, hold 37,6%, lower 42,9%**; a proporção de **pior** é ~30–31% nas três. Um teste qui-quadrado de independência (célula abaixo) dá p ≈ 0,66: **não há evidência de que a ação de preço se associe ao resultado**. Há ainda duas razões para cautela: (1) o resultado compara semanas **consecutivas**, então a sazonalidade (subida de verão, queda de outono) contamina a comparação; (2) `lower` tem só 189 decisões, base menor. **Conclusão prudente:** não se pode afirmar que as decisões de preço estejam funcionando, nem que estejam erradas; o desenho observacional não permite isolar o efeito do preço.")
co("""from scipy.stats import chi2_contingency
tab = q5.set_index("decisao")[["melhor","em_linha","pior"]]
chi2, p, gl, _ = chi2_contingency(tab)
print(f"χ² = {chi2:.2f} | graus de liberdade = {gl} | p = {p:.2f}  → sem associação estatisticamente detectável entre ação e resultado")
print("Total de decisões:", int(q5.decisoes.sum()), "| % raise/hold/lower no banco:", (q5.decisoes/q5.decisoes.sum()*100).round(1).tolist(), "(o README resume 44,2 / 43,0 / 12,8)")""")
md("""*Nota de conferência:* os percentuais de ação no arquivo (44,0 / 42,9 / 13,1%) diferem em até 0,4 p.p. dos que o README resume (44,2 / 43,0 / 12,8%). Não consegui explicar a diferença só com os arquivos; uso os valores calculados aqui e registro a discrepância.""")
consulta(6,"Respostas dos hotéis por nota: percentual respondido e tempo médio",
 "Para cada nota de 1 a 5: quantas avaliações receberam resposta e em quantas horas, em média. `response_text` vazio = sem resposta; `AVG(response_hours)` ignora os nulos automaticamente (só entra quem respondeu).",
 "**Toda avaliação de 1, 2 ou 3 estrelas foi respondida (100%)**, enquanto só **28,8% (4★) e 29,9% (5★)** receberam resposta. O tempo médio é **praticamente o mesmo (~21 h)** em todas as notas. Ou seja, a política parece ser *\\\"responder a todo descontentamento e a uma minoria dos elogios\\\"*, com prazo uniforme (a ausência de resposta nos 4–5★ é comum, como diz o README).")
consulta(7,"Pergunta própria: hotéis abaixo dos concorrentes, mas bem avaliados",
 "**Pergunta:** *quais hotéis ficam, em média, abaixo do seu grupo de concorrentes em receita por quarto (RGI médio < 100) apesar de terem nota semanal média **acima da média geral** da associação (3,31)?* Exige `JOIN` (semanal × hotéis), `GROUP BY` (hotel), `HAVING` (filtro sobre agregados) e uma subconsulta para a média geral. Responde à pergunta 3 da diretoria: boa avaliação garante bom resultado frente aos pares?",
 "Três hotéis: **The Copper Meridian (luxury)**, **Seabright Grand (upscale)** e **The Foxglove (boutique)** têm RGI médio de **89,3**, **93,3** e **76,0** e ficaram **abaixo do comp set em 100% das semanas**, mas com nota acima de 3,31 (o Copper Meridian tem 3,60, uma das mais altas). **Ter ótima avaliação não bastou para superar os pares**, o que combina com a ausência de correlação nota×receita dentro do tier (notebook 02). Pode haver outros fatores (preço-base, porte, posicionamento); a consulta aponta onde olhar, não explica a causa.")
md("""## 7. Bônus: banco de documentos (MongoDB via Mongita)
Aqui as avaliações viram **documentos JSON**: cada avaliação carrega, aninhados, as subnotas e a resposta do hotel. O Mongita é um MongoDB embutido em Python (guarda em disco, sem servidor).""")
co("""from mongita import MongitaClientDisk
import shutil
caminho_mg = "../banco/avaliacoes_mongita"; shutil.rmtree(caminho_mg, ignore_errors=True)
cliente = MongitaClientDisk(host=caminho_mg); col = cliente.portalder.avaliacoes
def doc(r):
    resp = None if not r.response_text else {"texto": r.response_text, "horas": None if pd.isna(r.response_hours) else float(r.response_hours)}
    return {"_id": r.review_id, "hotel_id": r.hotel_id, "data": r.review_date.strftime("%Y-%m-%d"), "estadia": r.stay_date.strftime("%Y-%m-%d"),
            "cenario": r.scenario_id, "nota": int(r.rating), "titulo": r.title, "texto": r.text, "canal": r.channel, "segmento": r.segment,
            "tipo_quarto": r.room_type, "verificada": bool(r.verified_stay), "voltaria": bool(r.would_return), "sentimento": r.sentiment,
            "subnotas": {"limpeza": int(r.cleanliness), "conforto": int(r.comfort), "servico": int(r.service_score), "localizacao": int(r.location_score), "custo_beneficio": int(r.value_score), "sono": int(r.sleep_quality)},
            "resposta": resp}
col.insert_many([doc(r) for r in rv.itertuples()])
print("documentos:", col.count_documents({}))
print(json.dumps(col.find_one({"_id":"R000001"}), indent=1, ensure_ascii=False)[:900])""")
co("""# As mesmas perguntas, agora como consultas a documentos (o Mongita não tem 'aggregate', então a contagem é feita com filtros)
print("Avaliações com nota ≤ 3:", col.count_documents({"nota": {"$lte": 3}}), "| SQL deu:", con.execute("SELECT COUNT(*) FROM reviews WHERE rating<=3").fetchone()[0])
print("Sem resposta:", col.count_documents({"resposta": None}), "| SQL:", con.execute("SELECT COUNT(*) FROM reviews WHERE response_text=''").fetchone()[0])
print("Limpeza ≤ 2 (campo aninhado, ponto na chave):", col.count_documents({"subnotas.limpeza": {"$lte": 2}}), "| SQL:", con.execute("SELECT COUNT(*) FROM reviews WHERE cleanliness<=2").fetchone()[0])
print("Hotel H08 com nota 1:", col.count_documents({"hotel_id":"H08","nota":1}), "| SQL:", con.execute("SELECT COUNT(*) FROM reviews WHERE hotel_id='H08' AND rating=1").fetchone()[0])""")
md("""**Quando o banco de documentos seria mais vantajoso que o relacional?**
- **Esquema variável:** se cada canal (site de avaliação, OTA, pesquisa direta, rede social) trouxesse campos diferentes, o documento aceita isso sem `ALTER TABLE` nem colunas cheias de `NULL`.
- **Dado "de leitura por inteiro":** uma avaliação com subnotas e resposta aninhadas é lida como **uma unidade** (sem `JOIN`), ideal para exibir a avaliação numa página.
- **Escala e inserção em massa** de eventos semiestruturados (texto livre, metadados de plataforma).

**Onde o relacional continua melhor (e foi a escolha para o projeto):** análises que cruzam tabelas e agregam (ranking, `GROUP BY`/`HAVING`, junção com desempenho semanal), **integridade referencial** (FKs, `CHECK`) e métricas financeiras estruturadas e uniformes. Aqui a estrutura das avaliações é fixa e o valor está justamente em **cruzá-las** com hotéis, semanas e cenários; por isso o banco principal é o SQL e o Mongita é um complemento demonstrativo.""")
co("""con.close()
print("Banco:", os.path.getsize(DB)//1024, "KB | Mongita:", sum(os.path.getsize(os.path.join(dp,f)) for dp,_,fs in os.walk(caminho_mg) for f in fs)//1024, "KB")""")
build("notebooks/03_banco_de_dados.ipynb", C)
