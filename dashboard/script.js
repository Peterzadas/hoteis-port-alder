/* Painel Port Alder — lógica de dados + renderização.
   Parte 1 (funções puras): agregação e KPIs — testáveis fora do navegador.
   Parte 2: filtros, gráficos (Chart.js) e tabelas. */
(function (global) {
  "use strict";

  /* ============ PARTE 1 · CÁLCULO (puro) ============ */
  function somar(rows, campos) {
    var s = {}; campos.forEach(function (c) { s[c] = 0; });
    rows.forEach(function (r) { campos.forEach(function (c) { s[c] += r[c]; }); });
    return s;
  }
  var CAMPOS_M = ["n", "qd", "qv", "rq", "ra", "gop", "rgi", "ari", "mpi", "adr_s", "mars_s", "banda"];
  function div(a, b) { return b ? a / b : null; }
  function metricas(s) {
    return {
      receita: s.rq + s.ra, occ: div(s.qv, s.qd), adr: div(s.rq, s.qv), revpar: div(s.rq, s.qd), goppar: div(s.gop, s.qd),
      rgi: div(s.rgi, s.n), ari: div(s.ari, s.n), mpi: div(s.mpi, s.n),
      gapMars: s.mars_s ? s.adr_s / s.mars_s - 1 : null, banda: div(s.banda, s.n)
    };
  }
  function filtrarPorAno(rows, ano) { return ano === "all" ? rows : rows.filter(function (r) { return String(r.a) === String(ano); }); }
  function desempenhoHotel(D, id, ano) {
    var rows = filtrarPorAno(D.mensal.filter(function (r) { return r.h === id; }), ano);
    return metricas(somar(rows, CAMPOS_M));
  }
  function notasAgg(D, ids, ano) {
    var set = new Set(ids), c = [0, 0, 0, 0, 0], n = 0, s = 0, r = 0;
    filtrarPorAno(D.notas.filter(function (x) { return set.has(x.h); }), ano).forEach(function (x) {
      for (var i = 0; i < 5; i++) { c[i] += x.c[i]; n += x.c[i]; } s += x.s; r += x.r;
    });
    return { c: c, n: n, media: div(s, n), pct12: div(c[0] + c[1], n), resp: div(r, n) };
  }
  function cenariosAgg(D, ids, ano) {
    var set = new Set(ids), m = {};
    filtrarPorAno(D.cenarios.filter(function (x) { return set.has(x.h); }), ano).forEach(function (x) {
      m[x.c] = m[x.c] || { n: 0, s: 0 }; m[x.c].n += x.n; m[x.c].s += x.s;
    });
    return m;
  }
  function decisoesAgg(D, ids, ano) {
    var set = new Set(ids), m = {};
    filtrarPorAno(D.decisoes.filter(function (x) { return set.has(x.h); }), ano).forEach(function (x) {
      m[x.ac] = m[x.ac] || { better: 0, "in line": 0, worse: 0, n: 0 }; m[x.ac][x.rs] += x.n; m[x.ac].n += x.n;
    });
    return m;
  }
  function kpisGrupo(D, ids, ano) {
    var set = new Set(ids);
    var rows = filtrarPorAno(D.mensal.filter(function (r) { return set.has(r.h); }), ano);
    var m = metricas(somar(rows, CAMPOS_M)); var nt = notasAgg(D, ids, ano);
    m.nota = nt.media; m.pct12 = nt.pct12; m.nAval = nt.n; return m;
  }
  var CALC = { somar: somar, metricas: metricas, desempenhoHotel: desempenhoHotel, notasAgg: notasAgg, cenariosAgg: cenariosAgg, decisoesAgg: decisoesAgg, kpisGrupo: kpisGrupo, CAMPOS_M: CAMPOS_M, filtrarPorAno: filtrarPorAno };
  global.PA_CALC = CALC;
  if (typeof module !== "undefined" && module.exports) { module.exports = CALC; }
  if (typeof document === "undefined") return;

  /* ============ PARTE 2 · INTERFACE ============ */
  var D = global.DADOS;

  var TIERS = ["luxury", "upscale", "boutique", "midscale", "economy"];
  var COR = { luxury: "#4c1d95", upscale: "#2563eb", boutique: "#0d9488", midscale: "#d97706", economy: "#6b7280" };
  var MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"];
  var SENT = { positive: "#16a34a", mixed: "#eab308", negative: "#dc2626" };
  var state = { tier: "all", hotel: "all", ano: "all", desemp: "all", sort: { col: "revpar", dir: -1 } };
  var charts = {};
  var $ = function (id) { return document.getElementById(id); };
  var nf = function (d) { return new Intl.NumberFormat("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d }); };
  var f0 = nf(0), f1 = nf(1), f2 = nf(2);
  var pct = function (v, d) { return v == null ? "—" : nf(d == null ? 1 : d).format(v * 100) + "%"; };
  var usd = function (v, d) { return v == null ? "—" : "US$ " + nf(d == null ? 0 : d).format(v); };
  var usdMi = function (v) { return v == null ? "—" : "US$ " + f1.format(v / 1e6) + " mi"; };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var hotelPorId = function (id) { return D.hoteis.filter(function (h) { return h.id === id; })[0]; };

  function iniciar() {
    // popula selects
    var st = $("f-tier"); st.innerHTML = '<option value="all">Todos os tiers</option>' + TIERS.map(function (t) { return '<option value="' + t + '">' + t + "</option>"; }).join("");
    popularHoteis();
    $("f-tier").addEventListener("change", function (e) { state.tier = e.target.value; if (state.hotel !== "all" && hotelPorId(state.hotel).tier !== state.tier && state.tier !== "all") state.hotel = "all"; popularHoteis(); render(); });
    $("f-hotel").addEventListener("change", function (e) { state.hotel = e.target.value; render(); });
    $("f-ano").addEventListener("change", function (e) { state.ano = e.target.value; render(); });
    $("f-desemp").addEventListener("change", function (e) { state.desemp = e.target.value; render(); });
    $("f-limpar").addEventListener("click", limpar); $("vazio-limpar").addEventListener("click", limpar);
    render();
  }
  function limpar() {
    state.tier = "all"; state.hotel = "all"; state.ano = "all"; state.desemp = "all";
    $("f-tier").value = "all"; $("f-ano").value = "all"; $("f-desemp").value = "all"; popularHoteis(); render();
  }
  function popularHoteis() {
    var lista = D.hoteis.filter(function (h) { return state.tier === "all" || h.tier === state.tier; });
    $("f-hotel").innerHTML = '<option value="all">Todos os hotéis (' + lista.length + ")</option>" + lista.map(function (h) { return '<option value="' + h.id + '">' + esc(h.nome) + "</option>"; }).join("");
    $("f-hotel").value = state.hotel;
  }
  function hoteisFiltrados() {
    var l = D.hoteis.filter(function (h) { return state.tier === "all" || h.tier === state.tier; });
    if (state.hotel !== "all") l = l.filter(function (h) { return h.id === state.hotel; });
    if (state.desemp !== "all") l = l.filter(function (h) { var acima = desempenhoHotel(D, h.id, state.ano).rgi >= 100; return state.desemp === "acima" ? acima : !acima; });
    return l;
  }

  /* ---------- gráficos ---------- */
  function alturaBarras(id, n) { $(id).parentElement.style.height = Math.max(300, n * 26 + 90) + "px"; }
  function criar(id, cfg) { if (charts[id]) charts[id].destroy(); charts[id] = new Chart($(id), cfg); }
  var linhaRef = { id: "linhaRef", afterDatasetsDraw: function (chart, a, opt) {
    if (!opt) return; var x = chart.scales.x, y = chart.scales.y, c = chart.ctx; c.save(); c.strokeStyle = "#111827"; c.lineWidth = 1.2; c.setLineDash([5, 4]);
    if (opt.x != null && x.min <= opt.x && x.max >= opt.x) { var px = x.getPixelForValue(opt.x); c.beginPath(); c.moveTo(px, y.top); c.lineTo(px, y.bottom); c.stroke(); }
    if (opt.y != null && y.min <= opt.y && y.max >= opt.y) { var py = y.getPixelForValue(opt.y); c.beginPath(); c.moveTo(x.left, py); c.lineTo(x.right, py); c.stroke(); }
    c.restore(); } };
  var base = { responsive: true, maintainAspectRatio: false, animation: { duration: 250 }, plugins: { legend: { labels: { boxWidth: 12, font: { size: 12 } } } } };
  Chart.defaults.font.family = 'system-ui,-apple-system,"Segoe UI",Roboto,sans-serif'; Chart.defaults.color = "#374151";

  function render() {
    var hs = hoteisFiltrados(), ids = hs.map(function (h) { return h.id; });
    var vazio = ids.length === 0;
    $("vazio").hidden = !vazio; $("conteudo").hidden = vazio;
    var nomeAno = state.ano === "all" ? "2027 + 2028" : state.ano;
    $("resumo-filtro").textContent = vazio ? "Nenhum hotel selecionado." : hs.length + " de " + D.hoteis.length + " hotéis · " + (state.tier === "all" ? "todos os tiers" : "tier " + state.tier) + " · período: " + nomeAno;
    if (vazio) return;
    var K = kpisGrupo(D, ids, state.ano), A = kpisGrupo(D, D.hoteis.map(function (h) { return h.id; }), state.ano);
    renderKPIs(K, A, hs); renderTempo(ids); renderTabela(hs); renderConc(hs); renderPrecos(hs, ids, K); renderHospedes(ids, K);
  }

  function kpiCard(rot, val, ref, cor, dif) {
    return '<div class="kpi" style="border-top-color:' + cor + '"><div class="rot">' + rot + '</div><div class="val">' + val + '</div><div class="ref">' + ref + (dif || "") + "</div></div>";
  }
  function difHtml(txt, bom) { return ' · <span class="dif ' + (bom ? "pos" : "neg") + '">' + txt + "</span>"; }
  function renderKPIs(K, A, hs) {
    var tudo = hs.length === D.hoteis.length;
    var ref = function (txt) { return tudo ? "conjunto da associação" : "associação: " + txt; };
    var dOcc = (K.occ - A.occ) * 100, dRev = K.revpar / A.revpar - 1, dAdr = K.adr / A.adr - 1, dNota = K.nota - A.nota;
    var h = "";
    h += kpiCard("Receita total", usdMi(K.receita), tudo ? "quartos + ancilares" : "associação: " + usdMi(A.receita), "#1e1b4b");
    h += kpiCard("Ocupação", pct(K.occ), ref(pct(A.occ)), "#2563eb", tudo ? "" : difHtml((dOcc >= 0 ? "+" : "") + f1.format(dOcc) + " p.p.", dOcc >= 0));
    h += kpiCard("ADR (diária média)", usd(K.adr), ref(usd(A.adr)), "#0d9488", tudo ? "" : difHtml((dAdr >= 0 ? "+" : "") + f1.format(dAdr * 100) + "%", dAdr >= 0));
    h += kpiCard("RevPAR", usd(K.revpar), ref(usd(A.revpar)), "#d97706", tudo ? "" : difHtml((dRev >= 0 ? "+" : "") + f1.format(dRev * 100) + "%", dRev >= 0));
    h += kpiCard("RGI vs concorrentes", f1.format(K.rgi), "100 = igual aos concorrentes", K.rgi >= 100 ? "#16a34a" : "#dc2626", difHtml(K.rgi >= 100 ? "acima do comp set" : "abaixo do comp set", K.rgi >= 100));
    h += kpiCard("Nota média dos hóspedes", f2.format(K.nota) + " ★", pct(K.pct12) + " com 1–2★ · " + f0.format(K.nAval) + " aval.", "#7c3aed", tudo ? "" : difHtml((dNota >= 0 ? "+" : "") + f2.format(dNota) + " vs assoc.", dNota >= 0));
    $("kpis").innerHTML = h;
    var sel = hs.length === 1 ? hs[0].nome : hs.length + " hotéis";
    $("leitura-visao").textContent = sel + ": ocupação de " + pct(K.occ) + ", ADR de " + usd(K.adr) + " e RevPAR de " + usd(K.revpar) + ", com receita total de " + usdMi(K.receita) + " no período (" + (state.ano === "all" ? "2027–2028" : state.ano) + ").";
  }

  function renderTempo(ids) {
    var set = new Set(ids), per = {};
    filtrarPorAno(D.mensal.filter(function (r) { return set.has(r.h); }), state.ano).forEach(function (r) {
      var k = r.a * 100 + r.m; per[k] = per[k] || { n: 0, qd: 0, qv: 0, rq: 0 }; per[k].qd += r.qd; per[k].qv += r.qv; per[k].rq += r.rq;
    });
    var ks = Object.keys(per).map(Number).sort(function (a, b) { return a - b; });
    var lab = ks.map(function (k) { return MESES[k % 100 - 1] + "/" + String(Math.floor(k / 100)).slice(2); });
    criar("g-tempo", { type: "line", data: { labels: lab, datasets: [
      { label: "Ocupação (%)", data: ks.map(function (k) { return +(per[k].qv / per[k].qd * 100).toFixed(1); }), borderColor: "#2563eb", backgroundColor: "#2563eb", yAxisID: "y", tension: .25, pointRadius: 3 },
      { label: "ADR (US$)", data: ks.map(function (k) { return +(per[k].rq / per[k].qv).toFixed(0); }), borderColor: "#d97706", backgroundColor: "#d97706", yAxisID: "y1", tension: .25, pointRadius: 3 }] },
      options: Object.assign({}, base, { interaction: { mode: "index", intersect: false }, scales: {
        y: { position: "left", title: { display: true, text: "Ocupação (%)" }, suggestedMin: 40, suggestedMax: 100 },
        y1: { position: "right", title: { display: true, text: "ADR (US$)" }, grid: { drawOnChartArea: false } } } }) });
  }

  var COLS = [["nome", "Hotel", false], ["tier", "Tier", false], ["quartos", "Quartos", true], ["occ", "Ocupação", true], ["adr", "ADR", true], ["revpar", "RevPAR", true], ["goppar", "GOPPAR", true], ["rgi", "RGI", true], ["ari", "ARI", true], ["mpi", "MPI", true], ["gapMars", "Δ MARS", true], ["nota", "Nota", true], ["pct12", "% 1–2★", true]];
  function linhasHoteis(hs) {
    return hs.map(function (h) {
      var m = desempenhoHotel(D, h.id, state.ano), n = notasAgg(D, [h.id], state.ano);
      return Object.assign({ id: h.id, nome: h.nome, tier: h.tier, quartos: h.quartos, nota: n.media, pct12: n.pct12 }, m);
    });
  }
  function renderTabela(hs) {
    var L = linhasHoteis(hs), s = state.sort;
    L.sort(function (a, b) { var x = a[s.col], y = b[s.col]; return (typeof x === "string" ? x.localeCompare(y) : (x - y)) * s.dir; });
    $("tabela-hoteis").querySelector("thead").innerHTML = "<tr>" + COLS.map(function (c) { return '<th data-col="' + c[0] + '" class="' + (c[2] ? "num" : "") + '">' + c[1] + (s.col === c[0] ? (s.dir > 0 ? " ▲" : " ▼") : "") + "</th>"; }).join("") + "</tr>";
    $("tabela-hoteis").querySelector("tbody").innerHTML = L.map(function (r) {
      return '<tr data-id="' + r.id + '"><td><strong>' + esc(r.nome) + '</strong></td><td><span class="chip t-' + r.tier + '">' + r.tier + '</span></td><td class="num">' + r.quartos + '</td><td class="num">' + pct(r.occ) + '</td><td class="num">' + usd(r.adr) + '</td><td class="num">' + usd(r.revpar) + '</td><td class="num">' + usd(r.goppar) + '</td><td class="num ' + (r.rgi >= 100 ? "bom" : "ruim") + '">' + f1.format(r.rgi) + '</td><td class="num">' + f1.format(r.ari) + '</td><td class="num">' + f1.format(r.mpi) + '</td><td class="num">' + (r.gapMars >= 0 ? "+" : "") + f1.format(r.gapMars * 100) + '%</td><td class="num">' + f2.format(r.nota) + '</td><td class="num">' + pct(r.pct12) + "</td></tr>";
    }).join("");
    Array.prototype.forEach.call($("tabela-hoteis").querySelectorAll("th"), function (th) { th.onclick = function () { var c = th.getAttribute("data-col"); state.sort = { col: c, dir: state.sort.col === c ? -state.sort.dir : (c === "nome" || c === "tier" ? 1 : -1) }; renderTabela(hs); }; });
    Array.prototype.forEach.call($("tabela-hoteis").querySelectorAll("tbody tr"), function (tr) { tr.onclick = function () { var id = tr.getAttribute("data-id"); state.hotel = id; state.tier = hotelPorId(id).tier; $("f-tier").value = state.tier; popularHoteis(); $("f-hotel").value = id; render(); }; });
  }

  function renderConc(hs) {
    var L = linhasHoteis(hs).sort(function (a, b) { return b.rgi - a.rgi; });
    alturaBarras("g-rgi", L.length); alturaBarras("g-mapa", L.length);
    criar("g-rgi", { type: "bar", data: { labels: L.map(function (r) { return r.nome; }), datasets: [{ label: "RGI", data: L.map(function (r) { return +r.rgi.toFixed(1); }), backgroundColor: L.map(function (r) { return r.rgi >= 100 ? "#16a34a" : "#dc2626"; }) }] },
      options: Object.assign({}, base, { indexAxis: "y", plugins: { legend: { display: false }, linhaRef: { x: 100 }, tooltip: { callbacks: { label: function (c) { return "RGI " + f1.format(c.parsed.x) + (c.parsed.x >= 100 ? " (acima dos concorrentes)" : " (abaixo dos concorrentes)"); } } } }, scales: { y: { ticks: { autoSkip: false } }, x: { min: Math.min(60, Math.floor(Math.min.apply(null, L.map(function (r) { return r.rgi; })) / 10) * 10), title: { display: true, text: "RGI (100 = igual aos concorrentes)" } } } }), plugins: [linhaRef] });
    var xs = L.map(function (r) { return r.ari; }), ys = L.map(function (r) { return r.mpi; });
    criar("g-mapa", { type: "scatter", data: { datasets: TIERS.map(function (t) { return { label: t, backgroundColor: COR[t], pointRadius: 7, pointHoverRadius: 9, data: L.filter(function (r) { return r.tier === t; }).map(function (r) { return { x: +r.ari.toFixed(1), y: +r.mpi.toFixed(1), nome: r.nome, rgi: r.rgi }; }) }; }).filter(function (ds) { return ds.data.length; }) },
      options: Object.assign({}, base, { plugins: { legend: { labels: { boxWidth: 10, font: { size: 11 } } }, linhaRef: { x: 100, y: 100 }, tooltip: { callbacks: { label: function (c) { var p = c.raw; return p.nome + " · ARI " + f1.format(p.x) + " · MPI " + f1.format(p.y) + " · RGI " + f1.format(p.rgi); } } } },
        scales: { x: { min: Math.floor(Math.min(95, Math.min.apply(null, xs) - 5) / 5) * 5, max: Math.ceil(Math.max(105, Math.max.apply(null, xs) + 5) / 5) * 5, title: { display: true, text: "ARI: preço vs. concorrentes (→ mais caro)" } },
          y: { min: Math.floor(Math.min(98, Math.min.apply(null, ys) - 1)), max: Math.ceil(Math.max(102, Math.max.apply(null, ys) + 1)), title: { display: true, text: "MPI: ocupação vs. concorrentes (↑ mais cheio)" } } } }), plugins: [linhaRef] });
    var acima = L.filter(function (r) { return r.rgi >= 100; }).length, top = L[0], bot = L[L.length - 1];
    $("leitura-conc").textContent = acima + " de " + L.length + " hotéis estão acima dos concorrentes (RGI ≥ 100). Maior RGI: " + top.nome + " (" + f1.format(top.rgi) + "); menor: " + bot.nome + " (" + f1.format(bot.rgi) + "). O mapa mostra se o desvio vem de preço (eixo X) ou de ocupação (eixo Y).";
  }

  function renderPrecos(hs, ids, K) {
    var L = linhasHoteis(hs).sort(function (a, b) { return b.gapMars - a.gapMars; });
    alturaBarras("g-mars", L.length); alturaBarras("g-decisoes", L.length);
    criar("g-mars", { type: "bar", data: { labels: L.map(function (r) { return r.nome; }), datasets: [{ label: "Diária vs MARS (%)", data: L.map(function (r) { return +(r.gapMars * 100).toFixed(1); }), backgroundColor: L.map(function (r) { return COR[r.tier]; }) }] },
      options: Object.assign({}, base, { indexAxis: "y", plugins: { legend: { display: false }, linhaRef: { x: 0 }, tooltip: { callbacks: { label: function (c) { return (c.parsed.x >= 0 ? "+" : "") + f1.format(c.parsed.x) + "% vs MARS · " + pct(L[c.dataIndex].banda, 0) + " das noites dentro da banda MARS"; } } } }, scales: { y: { ticks: { autoSkip: false } }, x: { title: { display: true, text: "Diária praticada em relação ao MARS (%)" } } } }), plugins: [linhaRef] });
    var dec = decisoesAgg(D, ids, state.ano), acoes = [["raise", "Aumentar"], ["hold", "Manter"], ["lower", "Reduzir"]];
    var pr = function (a, k) { return dec[a] && dec[a].n ? +(dec[a][k] / dec[a].n * 100).toFixed(1) : 0; };
    criar("g-decisoes", { type: "bar", data: { labels: acoes.map(function (a) { return a[1] + (dec[a[0]] ? " (n = " + dec[a[0]].n + ")" : " (n = 0)"); }), datasets: [
      { label: "Melhor", data: acoes.map(function (a) { return pr(a[0], "better"); }), backgroundColor: "#16a34a" },
      { label: "Em linha", data: acoes.map(function (a) { return pr(a[0], "in line"); }), backgroundColor: "#9ca3af" },
      { label: "Pior", data: acoes.map(function (a) { return pr(a[0], "worse"); }), backgroundColor: "#dc2626" }] },
      options: Object.assign({}, base, { scales: { x: { stacked: true }, y: { stacked: true, max: 100, title: { display: true, text: "% das decisões" } } }, plugins: { legend: { position: "bottom" }, tooltip: { callbacks: { label: function (c) { return c.dataset.label + ": " + f1.format(c.parsed.y) + "%"; } } } } }) });
    var gap = K.gapMars, ptxt = K.banda == null ? "" : " e " + pct(K.banda, 0) + " das noites ficaram dentro da banda MARS";
    var tot = acoes.reduce(function (s, a) { return s + (dec[a[0]] ? dec[a[0]].n : 0); }, 0);
    var r = dec.raise && dec.raise.n ? dec.raise.better / dec.raise.n : null, hd = dec.hold && dec.hold.n ? dec.hold.better / dec.hold.n : null;
    $("leitura-precos").textContent = "A diária média ficou " + f1.format(Math.abs(gap * 100)) + "% " + (gap >= 0 ? "acima" : "abaixo") + " do MARS" + ptxt + ". " + (r != null && hd != null ? "Após aumentos de preço, a semana seguinte foi melhor em " + pct(r, 0) + " dos casos, contra " + pct(hd, 0) + " após manter (" + f0.format(tot) + " decisões no filtro)." : "Não há decisões suficientes no filtro para comparar as ações.");
  }

  function renderHospedes(ids, K) {
    var nt = notasAgg(D, ids, state.ano), cores = ["#dc2626", "#f97316", "#eab308", "#84cc16", "#16a34a"];
    criar("g-notas", { type: "bar", data: { labels: ["1★", "2★", "3★", "4★", "5★"], datasets: [{ label: "% das avaliações", data: nt.c.map(function (v) { return nt.n ? +(v / nt.n * 100).toFixed(1) : 0; }), backgroundColor: cores }] },
      options: Object.assign({}, base, { plugins: { legend: { display: false }, tooltip: { callbacks: { label: function (c) { return f1.format(c.parsed.y) + "% (" + f0.format(nt.c[c.dataIndex]) + " avaliações)"; } } } }, scales: { y: { title: { display: true, text: "% das avaliações" }, beginAtZero: true } } }) });
    var ca = cenariosAgg(D, ids, state.ano), tot = Object.keys(ca).reduce(function (s, k) { return s + ca[k].n; }, 0);
    var arr = Object.keys(ca).map(function (k) { return { id: k, nome: D.cenarios_info[k].nome, sent: D.cenarios_info[k].sent, acao: D.cenarios_info[k].acao, n: ca[k].n, nota: ca[k].s / ca[k].n }; }).sort(function (a, b) { return b.n - a.n; });
    criar("g-cenarios", { type: "bar", data: { labels: arr.map(function (r) { return r.nome; }), datasets: [{ label: "% das avaliações", data: arr.map(function (r) { return +(r.n / tot * 100).toFixed(1); }), backgroundColor: arr.map(function (r) { return SENT[r.sent]; }) }] },
      options: Object.assign({}, base, { indexAxis: "y", plugins: { legend: { display: false }, tooltip: { callbacks: { label: function (c) { var r = arr[c.dataIndex]; return f1.format(c.parsed.x) + "% · " + f0.format(r.n) + " aval. · nota média " + f2.format(r.nota); } } } }, scales: { y: { ticks: { autoSkip: false } }, x: { title: { display: true, text: "% das avaliações do filtro" }, beginAtZero: true } } }) });
    $("tabela-cen").querySelector("tbody").innerHTML = arr.slice().sort(function (a, b) { return a.nota - b.nota; }).map(function (r) {
      return "<tr><td><span class='chip' style='background:" + SENT[r.sent] + "'>" + (r.sent === "positive" ? "positivo" : r.sent === "mixed" ? "misto" : "negativo") + "</span> " + esc(r.nome) + "</td><td class='num'>" + f0.format(r.n) + "</td><td class='num " + (r.nota < 3 ? "ruim" : r.nota >= 4 ? "bom" : "") + "'>" + f2.format(r.nota) + "</td><td>" + esc(r.acao) + "</td></tr>"; }).join("");
    var neg = arr.filter(function (r) { return r.sent === "negative"; }), pior = arr.slice().sort(function (a, b) { return a.nota - b.nota; })[0];
    var negShare = neg.reduce(function (s, r) { return s + r.n; }, 0) / tot;
    $("leitura-hosp").textContent = "Nota média de " + f2.format(K.nota) + " ★; " + pct(K.pct12) + " das avaliações têm 1–2★. Cenários negativos respondem por " + pct(negShare, 0) + " das avaliações; o pior em nota é “" + pior.nome + "” (" + f2.format(pior.nota) + "). Ver a ação recomendada na tabela.";
  }

  /* ---------- arranque (por último, depois de todas as definições) ---------- */
  if (!D) {
    // abriu via http(s): dados.js ausente → lê o JSON documentado
    fetch("dados.json").then(function (r) { return r.json(); }).then(function (j) { D = j; iniciar(); })
      .catch(function () { document.getElementById("conteudo").innerHTML = "<p class='aviso'>Não foi possível carregar os dados (dados.js / dados.json).</p>"; });
  } else { iniciar(); }
})(typeof window !== "undefined" ? window : globalThis);
