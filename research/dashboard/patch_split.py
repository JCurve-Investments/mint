"""Adds Overall / Bitcoin / Gold / Archived views of the Unified Model to docs/paper/index.html (UI only).
Run from the repo root: python3 research/dashboard/patch_split.py"""
import sys
P = "docs/paper/index.html"
s = open(P, encoding="utf-8").read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f"expected {count} x, found {n}: {old[:90]!r}")
    s = s.replace(old, new)


# ---- data: load both portfolios, their reviews and the archived combined one
rep('''  let u = null; try { u = await getJSON(run === "validation" ? "validation/unified.json" : "unified.json"); } catch(e) { u = null; }
  let rv = null; try { rv = await getJSON(run === "validation" ? "validation/unified_review.json" : "unified_review.json"); } catch(e) { rv = null; }
  return {data, eq, run, u, rv};''', '''  const pre = run === "validation" ? "validation/" : "", get = async f => { try { return await getJSON(pre + f); } catch(e) { return null; } };
  const [btc, gold, arch, rbtc, rgold, rarch] = await Promise.all(["unified_btc.json", "unified_gold.json", "unified.json", "unified_btc_review.json", "unified_gold_review.json", "unified_review.json"].map(get));
  return {data, eq, run, uv:{btc, gold, arch}, rvv:{btc:rbtc, gold:rgold, arch:rarch}};''')
rep('''let D = null, EQ = null, UJ = null, RV = null, RUN = "official", PTS = [], first = true;''',
    '''let D = null, EQ = null, UJ = null, RV = null, RUN = "official", PTS = [], first = true, UV = {}, RVV = {};
const VIEWS = {all:{tab:"Overall", h:"Unified Model", name:"Unified Model", intro:"Two independent portfolios, Bitcoin and gold, each trading with its own $10,000 of virtual money and its own model, learning only from evidence."},
  btc:{tab:"Bitcoin", h:"Unified Model · Bitcoin", name:"Unified · Bitcoin", intro:"Trades Bitcoin only, with its own $10,000, its own weights and its own learning."},
  gold:{tab:"Gold", h:"Unified Model · Gold", name:"Unified · Gold", intro:"Trades gold only, with its own $10,000, its own weights and its own learning."},
  arch:{tab:"Archived", h:"Combined model · archived", name:"Combined (archived)", intro:"The first Unified Model traded Bitcoin and gold from one $10,000 account. It stopped at the split; its full history is kept here unchanged."}};
const UC = () => (UJ && UJ.start_capital) || START_CASH;
function combineU(list){
  list = list.filter(Boolean); if (!list.length) return null; if (list.length === 1) return list[0];
  const sum = k => list.reduce((a, u) => a + (u[k] || 0), 0), cap = sum("start_capital"), times = [...new Set(list.flatMap(u => (u.equity || []).map(p => p[0])))].sort();
  const ptr = list.map(() => -1), eq = times.map(t => { const tt = new Date(t).getTime(); return [t, list.reduce((a, u, i) => { const e = u.equity || []; while (ptr[i] + 1 < e.length && new Date(e[ptr[i]+1][0]).getTime() <= tt) ptr[i]++; return a + (ptr[i] >= 0 ? e[ptr[i]][1] : u.start_capital); }, 0)]; });
  const now = sum("equity_now"); let peak = cap, dd = 0; eq.map(p => p[1]).concat([now]).forEach(v => { peak = Math.max(peak, v); dd = Math.max(dd, 1 - v / peak); });
  const byT = (a, b) => new Date(a.time || a.exit_time) - new Date(b.time || b.exit_time);
  return {portfolio:"U", name:"Unified Model", combined:true, generated:list.map(u => u.generated).sort().pop(), inception:list.map(u => u.inception).sort()[0], start_capital:cap, equity_now:now,
    return_pct:(now / cap - 1) * 100, closed_trades:sum("closed_trades"), wins:sum("wins"), realized:sum("realized"), fees:sum("fees"), funding:sum("funding"), slippage:sum("slippage"), max_drawdown_pct:dd * 100,
    open_positions:list.flatMap(u => u.open_positions || []), trades:list.flatMap(u => u.trades || []).sort(byT), decisions:list.flatMap(u => u.decisions || []).sort(byT), equity:eq, model:null, learning:[]};
}
function setView(){
  const v = S.view; UJ = v === "all" ? combineU([UV.btc, UV.gold]) : UV[v]; RV = v === "all" ? null : RVV[v];
  STRATS[0].name = VIEWS[v].name; BNAME.U = VIEWS[v].name;
}''')
rep('''const S = {sel:null, range:"ALL",''', '''const S = {view:({"#bitcoin":"btc", "#gold":"gold", "#archived":"arch"})[location.hash] || "all", sel:null, range:"ALL",''')
# ---- capital of the viewed portfolio (overall = $20,000) instead of the fixed $10,000, for Unified series only
rep('''const uMetric = () => { const u = UJ || {}; return {equity: u.equity_now ?? START_CASH,''', '''const uMetric = () => { const u = UJ || {}; return {equity: u.equity_now ?? UC(),''')
rep('''p.U = j >= 0 ? ue[j][1] : p.t >= t0 ? START_CASH : null; });''', '''p.U = j >= 0 ? ue[j][1] : p.t >= t0 ? UC() : null; });''')
rep('''cur = equity("U"), from = S.range === "ALL" ? START_CASH : (atRaw("U", t0) ?? START_CASH)''', '''cur = equity("U"), from = S.range === "ALL" ? UC() : (atRaw("U", t0) ?? UC())''')
rep('''label:"Unified Model · portfolio value", cur''', '''label:VIEWS[S.view].name + " · portfolio value", cur''')
rep('''countTo($("#big"), h.cur, bal, START_CASH, HOVER ? 90 : 1200);''', '''countTo($("#big"), h.cur, bal, UC(), HOVER ? 90 : 1200);''')
rep('''const val = (p, id) => { let v = p[id]; if (v == null) return null; if (BASEV[id]) v = v * START_CASH / BASEV[id]; return S.unit === "pct" ? (v / START_CASH - 1) * 100 : v; };''',
    '''const val = (p, id) => { let v = p[id]; if (v == null) return null; if (BASEV[id]) v = v * UC() / BASEV[id]; return S.unit === "pct" ? (v / UC() - 1) * 100 : v; };''')
rep('''const BASE = () => S.unit === "pct" ? 0 : START_CASH;''', '''const BASE = () => S.unit === "pct" ? 0 : UC();''')
rep('''const bl = v => S.unit === "pct" ? START_CASH * (1 + v / 100) : v, rt = v => S.unit === "pct" ? v : (v / START_CASH - 1) * 100;''',
    '''const bl = v => S.unit === "pct" ? UC() * (1 + v / 100) : v, rt = v => S.unit === "pct" ? v : (v / UC() - 1) * 100;''')
rep('''cur:b, d:b - START_CASH, dp:(b / START_CASH - 1) * 100,''', '''cur:b, d:b - UC(), dp:(b / UC() - 1) * 100,''')
rep('''eq = u.equity_now ?? START_CASH, ret = (eq / START_CASH - 1) * 100;''', '''eq = u.equity_now ?? UC(), ret = (eq / UC() - 1) * 100;''')
rep('''costs = (u.fees || 0) + (u.slippage || 0), k = kls(eq - START_CASH);''', '''costs = (u.fees || 0) + (u.slippage || 0), k = kls(eq - UC());''')
rep('''s:`${usd(eq - START_CASH)} since it started`, cls:"pv"},''', '''s:`${usd(eq - UC())} since it started${u.combined ? " · $20,000 in two accounts" : ""}`, cls:"pv"},''')
rep('''if (id === "U") { start = START_CASH; ser''', '''if (id === "U") { start = UC(); ser''')
# ---- hero: view tabs and per-view text
rep('''    <h1 class="rise" style="--i:1">Unified Model</h1>
    <p class="intro-p rise" style="--i:2">One weighted model reads every MINT forecast, trades live Bitcoin and gold with $10,000 of virtual money, and learns only from evidence.</p>''',
    '''    <h1 class="rise" style="--i:1" id="vh">Unified Model</h1>
    <p class="intro-p rise" style="--i:2" id="vintro"></p>
    <div class="seg views rise" style="--i:2" id="views" role="tablist" aria-label="Portfolio"><span class="pillbg"></span>${Object.entries(VIEWS).map(([k, v]) => `<button role="tab" data-v="${k}">${v.tab}</button>`).join("")}</div>''')
rep('''function eyebrowUpdate(){
  $("#eyebrow").textContent = RUN === "validation" ? "Paper trading · Practice run" : "Paper trading";
  const u = UJ || {}, m = u.model || {}, op = (u.open_positions || []).length;
  $("#umeta").textContent = UJ ? `Started ${when(u.inception)} · model ${m.version || "–"} · ${op} open ${op === 1 ? "trade" : "trades"} · ${u.closed_trades || 0} completed` : "Starting up: the first data arrives within five minutes.";''',
    '''function eyebrowUpdate(){
  $("#eyebrow").textContent = RUN === "validation" ? "Paper trading · Practice run" : "Paper trading";
  const u = UJ || {}, m = u.model || {}, op = (u.open_positions || []).length, V = VIEWS[S.view];
  $("#vh").textContent = V.h; $("#vintro").textContent = V.intro;
  $$("#views button").forEach(b => { b.classList.toggle("on", b.dataset.v === S.view); b.setAttribute("aria-selected", b.dataset.v === S.view); });
  const mv = S.view === "all" ? ["btc", "gold"].map(k => UV[k] && UV[k].model ? UV[k].model.version : null).filter(Boolean).join(" + ") : m.version;
  slider($("#views"));
  $("#umeta").textContent = UJ ? `${S.view === "arch" ? `Ran ${when(u.inception)} to ${when((u.archived || {}).date || u.generated)}` : `Started ${when(u.inception)}`} · model ${mv || "–"} · ${op} open ${op === 1 ? "trade" : "trades"} · ${u.closed_trades || 0} completed` : "Starting up: the first data arrives within five minutes.";''')
# ---- model section: per-asset weights; overall shows both
rep('''function modelUpdate(){
  const m = (UJ || {}).model || {}, f = m.features || [], w = m.weights || [], ci = m.ci95 || {}, to = m.trained_on || {};''',
    '''const SHARE = {own:"Learned from this asset only", shared:"Learned from both assets: same effect on each"};
function modelUpdate(){
  if (S.view === "all") {
    const one = k => UV[k] && UV[k].model ? weightsHTML(UV[k].model, `${VIEWS[k].tab} · model ${esc(UV[k].model.version || "–")}`) : `<h3>${VIEWS[k].tab}</h3><p class="l">Starts with the next scheduled run.</p>`;
    const a = one("btc"), b = one("gold");
    if (lastSig.w !== a) { lastSig.w = a; $("#weights").innerHTML = a; }
    if (lastSig.l !== b) { lastSig.l = b; $("#learn").innerHTML = b; }
    return;
  }
  modelUpdate1();
}
function weightsHTML(m, title){
  const f = m.features || [], w = m.weights || [], ci = m.ci95 || {}, to = m.trained_on || {}, sh = m.sharing || {};
  const ev = f.map((k, i) => ({k, w:w[i] || 0, ci:ci[k]})).filter(x => x.w).sort((a, b) => Math.abs(b.w) - Math.abs(a.w)), zero = f.filter((k, i) => !w[i]);
  const mx = Math.max(.02, ...ev.map(x => Math.max(Math.abs(x.w), ...(x.ci || []).map(Math.abs)))), X = v => 50 + v / mx * 50;
  const rows = ev.map(x => { const c = x.w > 0 ? "var(--up)" : "var(--down)", lo = X(Math.min(...(x.ci || [x.w, x.w]))), hi = X(Math.max(...(x.ci || [x.w, x.w])));
    return `<div class="wrow"><span class="wn">${esc(FACT[x.k] || x.k)}<small>${x.k === "short" ? (x.w > 0 ? "Favours down over up" : "Favours up over down") : x.w > 0 ? "Counts in favour of trading" : "Counts against trading"}${sh[x.k] && SHARE[sh[x.k].mode] ? ` · ${SHARE[sh[x.k].mode]}` : ""}</small></span>
      <span class="wtr" style="--c:${c}"><i class="ci" style="left:${lo}%;width:${Math.max(.8, hi - lo)}%"></i><i class="wv" style="${x.w > 0 ? `left:50%;width:${X(x.w) - 50}%` : `left:${X(x.w)}%;width:${50 - X(x.w)}%`}"></i></span><b style="color:${c}">${x.w > 0 ? "+" : "−"}${fmt(Math.abs(x.w), 3)}</b></div>`; }).join("");
  const b0 = m.intercept != null ? `<p class="l" style="margin-top:14px">Starting point for an average forecast: <b>${pct(m.intercept)}</b> after costs${/^no stable/.test(m.intercept_rule || "") ? ": no lasting edge has been shown yet, so it assumes a forecast only loses the trading costs" : m.intercept_rule ? ` (${esc(m.intercept_rule)})` : ""}. It trades only when the facts lift the total above zero.</p>` : "";
  return `<h3>${title}</h3>${b0}<div class="wrows">${rows || `<p class="l">No fact has proven weight yet.</p>`}</div>
    ${zero.length ? `<h3 style="margin-top:22px">No lasting evidence yet · weight 0</h3><div class="zchips">${zero.map(k => `<span class="zchip">${esc(FACT[k] || k)}</span>`).join("")}</div>` : ""}
    <p class="l" style="margin-top:18px;font-size:13px">Fitted on ${to.forecasts || "–"} past ${m.asset ? esc(m.asset) + " " : ""}forecasts (${to.episodes || "–"} separate news stories), ${when(to.from)} to ${when(to.to)}.</p>`;
}
function modelUpdate1(){
  const m = (UJ || {}).model || {}, f = m.features || [], w = m.weights || [], ci = m.ci95 || {}, to = m.trained_on || {};''')
rep('''  const wh = `<h3>Weights in use · model ${esc(m.version || "–")}</h3><p class="l">Each fresh forecast gets an expected profit after costs: a weighted sum of the facts below. It trades only above zero. A fact gets weight only when the evidence for it holds up; the rest stay at zero.</p>
    <div class="wrows">''', '''  const wh = m.asset ? weightsHTML(m, `Weights in use · model ${esc(m.version || "–")}`) : `<h3>Weights in use · model ${esc(m.version || "–")}</h3><p class="l">Each fresh forecast gets an expected profit after costs: a weighted sum of the facts below. It trades only above zero. A fact gets weight only when the evidence for it holds up; the rest stay at zero.</p>
    <div class="wrows">''')
rep('''inc = UJ ? new Date(UJ.inception).getTime() : Date.now(), due = inc + 28 * 864e5''', '''inc = UJ ? new Date(UJ.inception).getTime() : Date.now(), due = inc + (m.asset ? 14 : 28) * 864e5''')
rep('''"None yet. The first comes four weeks after the start."''', '''`None yet. The first comes ${m.asset ? "two" : "four"} weeks after the start.`''')
rep('''TB(["Idea", "Taken", "Status"], Object.entries(ch).filter(([k]) => !k.startsWith("v1")).map(([k, v]) => ({c:[`<b>${esc(k)}</b><br><small style="color:var(--muted);white-space:normal">${esc(v.what || "")}</small>`, `${v.traded} of ${v.forecasts}`,''',
    '''TB(["Idea", "Taken", "Per forecast", "Status"], Object.entries(ch).filter(([k]) => !k.startsWith("v1") && k !== "live model").map(([k, v]) => ({c:[`<b>${esc(k)}</b><br><small style="color:var(--muted);white-space:normal">${esc(v.what || "")}</small>`, `${v.traded} of ${v.forecasts}`, v.forecasts ? pct(v.value_per_forecast_pct) : NA,''')
# ---- 'is it working' in the overall view: one row per asset
rep('''function workUpdate(){
  const rv = RV;
  if (!rv) {''', '''function workAllHTML(){
  const row = k => { const u = UV[k], r = RVV[k] || {}, uf = r.unseen_forecasts || {}, us = (r.expected_vs_actual || {}).unseen_forecasts || {}, rt = (r.expected_vs_actual || {}).real_trades || {};
    if (!u) return {c:[VIEWS[k].tab, NA, NA, NA, NA, NA]};
    return {c:[`<b>${VIEWS[k].tab}</b>`, pct(u.return_pct), u.closed_trades ? `${u.wins} of ${u.closed_trades}` : NA, `${uf.n || 0} of ${(r.thresholds || {}).min_outcomes || 60}`, us.traded ? `${us.traded} · ${pct(us.mean_actual_traded_pct)}` : NA, rt.n ? `${pct(rt.mean_expected_pct)} → ${pct(rt.mean_actual_pct)}` : NA]}; };
  return `<p class="l">Each portfolio is judged on its own forecasts, made after it started and never used to train it. Open the Bitcoin or Gold tab for the full review.</p><div class="fit">` +
    TB(["Portfolio", "Return", "Winning trades", "Finished forecasts", "Would take · result", "Expected → actual"], ["btc", "gold"].map(row)) + `</div>`;
}
function workUpdate(){
  const rv = RV;
  if (S.view === "all") { const h = workAllHTML(); if (lastSig.wk !== h) { lastSig.wk = h; $("#work").innerHTML = h; } return; }
  if (!rv) {''')
# ---- benchmark copy refers to the viewed portfolio
rep('''`Since the Unified Model started: Unified ${pct(u.ret)} · best benchmark''', '''`Since ${BNAME.U} started: ${pct(u.ret)} · best benchmark''')
# ---- refresh: keep all views, apply the chosen one
rep('''    const changed = initial || r.data.generated !== (D && D.generated) || (r.eq && EQ && r.eq.points.length !== EQ.points.length) || ((r.u && r.u.generated) !== (UJ && UJ.generated)) || ((r.rv && r.rv.generated) !== (RV && RV.generated));
    D = r.data; EQ = r.eq; RUN = r.run; UJ = r.u; RV = r.rv;''', '''    const sig = o => Object.values(o).map(x => x && x.generated).join("|");
    const changed = initial || r.data.generated !== (D && D.generated) || (r.eq && EQ && r.eq.points.length !== EQ.points.length) || sig(r.uv) !== sig(UV) || sig(r.rvv) !== sig(RVV);
    D = r.data; EQ = r.eq; RUN = r.run; UV = r.uv; RVV = r.rvv; setView();''')
# ---- switching views
rep('''  $("#ranges").addEventListener("click", e => {''', '''  $("#views").addEventListener("click", e => { const b = e.target.closest("[data-v]"); if (!b || b.dataset.v === S.view) return; S.view = b.dataset.v;
    history.replaceState(null, "", S.view === "all" ? location.pathname + location.search : "#" + ({btc:"bitcoin", gold:"gold", arch:"archived"})[S.view]);
    setView(); HOVER = null; S.utab = "open"; S.ushowAll = false; lastSig = {}; PTS = buildPoints(); computeBase(); CH = null; $("#chart").innerHTML = ""; update(); slider($("#views")); });
  $("#ranges").addEventListener("click", e => {''')
# ---- styles for the view switch
rep('''</style>''', '''.views{margin-top:22px}
.views button{min-width:78px}
@media (max-width:560px){.views{display:flex;width:100%}.views button{flex:1;min-width:0;padding-left:6px;padding-right:6px}}
</style>''')
open(P, "w", encoding="utf-8").write(s)
print("patched", len(s))
