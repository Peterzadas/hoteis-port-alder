"""Valida KPIs do dashboard contra o banco SQLite (notebook 03). Executa as MESMAS funções do script.js via Node."""
import json, sqlite3, subprocess, os, textwrap
AQUI = os.path.dirname(os.path.abspath(__file__)); DB = os.path.join(AQUI, "..", "banco", "database.db")
con = sqlite3.connect(DB); q = lambda s: con.execute(s).fetchone()[0]
# (nome, filtro, valor esperado via SQL no banco, função JS para o valor do dashboard, formatação)
testes = [
 ("Receita total (US$)", "todos os hotéis, 2027+2028", q("SELECT SUM(room_revenue+ancillary_revenue) FROM daily_market"), "kpisGrupo(D,ALL,'all').receita", "{:,.0f}"),
 ("Receita total (US$)", "H03 Marisol Bay, 2027", q("SELECT SUM(room_revenue+ancillary_revenue) FROM daily_market WHERE hotel_id='H03' AND year=2027"), "kpisGrupo(D,['H03'],'2027').receita", "{:,.0f}"),
 ("Ocupação (%)", "tier luxury, 2027+2028", 100*q("SELECT SUM(d.rooms_sold)*1.0/SUM(d.rooms_available) FROM daily_market d JOIN hotels h USING(hotel_id) WHERE h.tier='luxury'"), "kpisGrupo(D,['H03','H05'],'all').occ*100", "{:.3f}"),
 ("RevPAR (US$)", "tier economy, 2028", q("SELECT SUM(d.room_revenue)*1.0/SUM(d.rooms_available) FROM daily_market d JOIN hotels h USING(hotel_id) WHERE h.tier='economy' AND d.year=2028"), "kpisGrupo(D,['H08','H12'],'2028').revpar", "{:.3f}"),
 ("Nota média (★)", "todos os hotéis", q("SELECT AVG(rating) FROM reviews"), "kpisGrupo(D,ALL,'all').nota", "{:.4f}"),
 ("% avaliações 1–2★", "H08 Northgate Inn", 100*q("SELECT AVG(rating<=2) FROM reviews WHERE hotel_id='H08'"), "kpisGrupo(D,['H08'],'all').pct12*100", "{:.3f}"),
]
tier = {h['id']: h['tier'] for h in json.load(open(os.path.join(AQUI,"dados.json")))["hoteis"]}
assert [i for i,t in tier.items() if t=='luxury']==['H03','H05'] and sorted(i for i,t in tier.items() if t=='economy')==['H08','H12'], "ids de tier mudaram"
js = "const C=require('./script.js');const D=JSON.parse(require('fs').readFileSync('dados.json','utf8'));const ALL=D.hoteis.map(h=>h.id);const {kpisGrupo}=C;console.log(JSON.stringify([" + ",".join(t[3] for t in testes) + "]))"
dash = json.loads(subprocess.check_output(["node","-e",js],cwd=AQUI,text=True))
linhas = ["| KPI | Filtro | Notebook / banco (SQL) | Dashboard | Diferença | OK |","|---|---|---:|---:|---:|:--:|"]
ok_all = True
for (nome,filtro,esp,_,fmt),got in zip(testes,dash):
    dif = got-esp; ok = abs(dif) <= max(1e-6*abs(esp), 0.5 if abs(esp)>1000 else 1e-6)   # tolera arredondamento de centavos nos totais
    ok_all &= ok
    linhas.append(f"| {nome} | {filtro} | {fmt.format(esp)} | {fmt.format(got)} | {dif:+.6f} | {'✅' if ok else '❌'} |")
txt = "\n".join(linhas); print(txt); print("\nTODOS OK" if ok_all else "\nHÁ DIFERENÇAS")
open(os.path.join(AQUI,"VALIDACAO.md"),"w",encoding="utf-8").write("# Validação numérica do dashboard\n\nValores do dashboard (funções de `script.js` executadas em Node sobre `dados.json`) comparados com consultas SQL independentes no `banco/database.db` (notebook 03).\n\n"+txt+"\n\n**Nota:** a ocupação média simples do README (70,9%) é a média das ocupações diárias; o dashboard usa a definição ponderada por quartos (Σ vendidos ÷ Σ disponíveis = 70,7%). As duas estão corretas e respondem a perguntas ligeiramente diferentes; o painel usa a ponderada porque é a que se agrega corretamente sob qualquer filtro.\n")
