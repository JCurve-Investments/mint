"""Dashboard v4: the Unified Model is the product; the four original strategies move into a collapsible Benchmarks section.
Display only: reads the same files, changes no trading logic. Usage: python3 patch_u_first.py docs/paper/index.html"""
import sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:120]); s = s.replace(a, b)

# ---------------------------------------------------------------- CSS
rep('.fit table{min-width:0}', '''.umeta{margin:16px 0 0;color:var(--faint);font-size:13.5px}
.kpis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:14px}
.kpi{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:16px 18px 15px;box-shadow:var(--sh);min-width:0}
.kpi .k{font-size:11.5px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--faint)}
.kpi .v{font-family:Newsreader,Georgia,serif;font-size:29px;font-weight:500;letter-spacing:-.02em;line-height:1.15;margin-top:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kpi .v.up{color:var(--up)}.kpi .v.down{color:var(--down)}.kpi .v small{font-family:Inter,sans-serif;font-size:13px;color:var(--faint);letter-spacing:0;margin:0 4px}
.kpi .s{font-size:12.5px;color:var(--muted);margin-top:3px}
.kpi.isna .v{color:#C3BDB0}.kpi.isna .s{font-style:italic;color:var(--faint)}
.klegend{font-size:12px;color:var(--faint);margin:10px 2px 0}
.box{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);box-shadow:var(--sh);padding:24px 26px;min-width:0}
.box h3,.bbody h3{font-size:12px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--faint);margin:0 0 12px}
.box .l,.bbody .l{color:var(--muted);font-size:14px;margin:0 0 10px}
.two2{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:16px}
.wrows{display:grid;gap:14px;margin-top:4px}
.wrow{display:grid;grid-template-columns:minmax(150px,1fr) minmax(0,1.5fr) 62px;gap:14px;align-items:center}
.wn{font-size:14px;color:var(--ink);line-height:1.3}.wn small{display:block;font-size:12px;color:var(--faint);margin-top:2px}
.wtr{position:relative;height:10px;border-radius:99px;background:var(--track)}.wtr::after{content:"";position:absolute;left:50%;top:-4px;bottom:-4px;width:1px;background:#CFCABD}
.wtr .ci{position:absolute;top:3px;bottom:3px;border-radius:99px;background:var(--c);opacity:.22}
.wtr .wv{position:absolute;top:0;bottom:0;border-radius:99px;background:var(--c);transform-origin:var(--o) 50%;animation:grow 1.1s var(--ease) both}
@keyframes grow{from{transform:scaleX(0)}}
.wrow b{text-align:right;font-weight:600;font-size:14px}
.zchips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}.zchip{font-size:12.5px;padding:3px 10px;border-radius:99px;background:var(--track);color:var(--muted)}
.prow{margin:0 0 16px}.prow .pt{display:flex;justify-content:space-between;gap:10px;font-size:13.5px;color:var(--soft)}.prow .pt b{color:var(--ink);font-weight:600}
.pbar{height:8px;border-radius:99px;background:var(--track);margin-top:7px;overflow:hidden}.pbar i{display:block;height:100%;width:0;border-radius:99px;background:var(--ink);transition:width 1.4s var(--ease)}
.dec{display:grid;grid-template-columns:96px minmax(0,1fr) auto;gap:16px;align-items:start;padding:15px 20px;border-top:1px solid var(--line2)}.dec:first-child{border-top:0}
.dact{justify-self:start;font-size:11.5px;font-weight:600;padding:3px 10px;border-radius:99px;background:var(--track);color:var(--soft);white-space:nowrap;margin-top:1px}.dact.go{background:var(--upbg);color:var(--up)}
.dt b{font-size:14px;font-weight:600;display:block}.dt span{display:block;font-size:13.5px;color:var(--soft);overflow-wrap:anywhere}.dt small{display:block;color:var(--faint);font-size:12px;margin-top:3px}
.dx{text-align:right;font-size:12px;color:var(--faint);white-space:nowrap}.dx b{display:block;font-size:14px;color:var(--ink);font-weight:600}
.clab{align-self:center;font-size:12px;color:var(--faint);margin:0 2px 0 8px}
details.bench{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);box-shadow:var(--sh)}
details.bench>summary{list-style:none;cursor:pointer;padding:24px 26px;display:flex;justify-content:space-between;align-items:center;gap:16px}
details.bench>summary::-webkit-details-marker{display:none}
details.bench>summary .bt{font-family:Newsreader,Georgia,serif;font-size:28px;font-weight:500;letter-spacing:-.015em;line-height:1.15}
details.bench>summary small{display:block;color:var(--muted);font-size:14px;margin-top:6px;font-family:Inter,sans-serif}
details.bench .cv{flex:none;width:34px;height:34px;border-radius:50%;border:1px solid var(--line);display:grid;place-items:center;transition:transform .4s var(--ease),background .3s}
details.bench .cv::before{content:"";width:8px;height:8px;border-right:1.6px solid var(--soft);border-bottom:1.6px solid var(--soft);transform:translateY(-2px) rotate(45deg)}
details.bench[open]>summary .cv{transform:rotate(180deg)}details.bench>summary:hover .cv{background:var(--track)}
.bbody{padding:0 26px 28px;animation:fadein .5s var(--ease)}@keyframes fadein{from{opacity:0;transform:translateY(-4px)}}
.bbody h3{margin-top:30px}.bbody .cards{margin-top:4px}.bbody .sh{margin:30px 0 12px}
tr.me td{color:var(--ink);font-weight:600}
@media (max-width:760px){.kpis{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.kpi.pv{display:none}.kpi{padding:14px 14px 13px;border-radius:16px}.kpi .v{font-size:23px}
 .two2{grid-template-columns:1fr}.box{padding:20px 18px}.wrow{grid-template-columns:minmax(0,1fr) 58px;gap:6px 12px}.wrow .wtr{grid-column:1/-1;grid-row:2}
 .dec{grid-template-columns:minmax(0,1fr) auto;padding:14px 16px;gap:6px 12px}.dec .dact{grid-column:1/-1}
 details.bench>summary{padding:20px 18px}details.bench>summary .bt{font-size:24px}.bbody{padding:0 16px 22px}}
.fit table{min-width:0}''')

# ---------------------------------------------------------------- state, ranges, rebasing to the Unified Model's start
rep('const RANGES = {"1D":864e5, "1W":6048e5, "ALL":Infinity};', 'const RANGES = {"1D":864e5, "1W":6048e5, "ALL":Infinity}, RL = {"1D":"24 h", "1W":"7 days", "ALL":"Since start"};')
rep('vis:new Set(["U","A","B","C","D"]), bench:new Set(), filter:"all",', 'vis:new Set(["U"]), bench:new Set(), filter:"all", utab:"open", ushowAll:false,')
rep('function buildPoints0(){', '''let BASEV = {};
const U0 = () => UJ && UJ.inception ? new Date(UJ.inception).getTime() : null;
const atRaw = (id, t) => { let j = 0; while (j < PTS.length - 2 && PTS[j+1].t < t) j++; const a = PTS[j], b = PTS[Math.min(j+1, PTS.length-1)];
  if (!a || a[id] == null) return b ? b[id] ?? null : null; if (b[id] == null || b.t <= a.t) return a[id]; const k = Math.min(1, Math.max(0, (t - a.t) / (b.t - a.t))); return a[id] + (b[id] - a[id]) * k; };
function computeBase(){ BASEV = {}; const t = U0(); if (t == null || !PTS.length) return; ALLS.map(s => s.id).concat(["E_median"]).forEach(id => { if (id !== "U") { const v = atRaw(id, t); if (v) BASEV[id] = v; } }); }
function buildPoints0(){''')
rep('const val = (p, id) => { const v = p[id]; return v == null ? null : S.unit === "pct" ? (v / START_CASH - 1) * 100 : v; };',
    'const val = (p, id) => { let v = p[id]; if (v == null) return null; if (BASEV[id]) v = v * START_CASH / BASEV[id]; return S.unit === "pct" ? (v / START_CASH - 1) * 100 : v; };   // benchmarks rebased to $10,000 at the Unified Model\'s start')
rep('const last = PTS[PTS.length-1].t, t0 = Math.max(PTS[0].t, last - RANGES[S.range]), t1 = last, y = {};',
    'const last = PTS[PTS.length-1].t, t0 = Math.max(PTS[0].t, U0() ?? -Infinity, last - RANGES[S.range]), t1 = last, y = {};')
rep('arr.push(va == null ? null : vb == null ? va : va + (vb - va) * k); }', 'arr.push(va == null ? (vb ?? null) : vb == null ? va : va + (vb - va) * k); }')
rep('fl.setAttribute("d", d + `L${X(N-1)} ${m.t + ih}L${X(0)} ${m.t + ih}Z`);', 'const i0 = Math.max(0, arr.findIndex(v => v != null)); fl.setAttribute("d", d ? d + `L${X(N-1)} ${m.t + ih}L${X(i0)} ${m.t + ih}Z` : "");')
rep('fl.style.opacity = on && S.sel === id ? 1 : 0;', 'fl.style.opacity = on && (S.sel === id || (id === "U" && T.vis.length === 1)) ? 1 : 0;')

# ---------------------------------------------------------------- headline: always the Unified Model
s_head_start = s.index('function headline(){'); s_head_end = s.index('function headlineUpdate(){')
s = s[:s_head_start] + '''function headline(){
  const t1 = PTS[PTS.length-1].t, t0 = Math.max(PTS[0].t, U0() ?? -Infinity, t1 - RANGES[S.range]), cur = equity("U"), from = S.range === "ALL" ? START_CASH : (atRaw("U", t0) ?? START_CASH), d = cur - from, dp = from ? d / from * 100 : 0;
  return {st:by("U"), label:"Unified Model · portfolio value", cur, d, dp, when:S.range === "ALL" ? "since it started" : S.range === "1D" ? "past 24 hours" : "past 7 days"};
}
''' + s[s_head_end:]
rep('const h = HOVER && S.sel ? HOVER : headline(), pl = $("#pl");', 'const h = HOVER || headline(), pl = $("#pl");')
rep('if (S.sel) { const v = T.y[S.sel][idx]; if (v != null) { const b = bl(v); HOVER = {st:by(S.sel), label:by(S.sel).name,',
    'const hid = S.sel || "U"; if (T.vis.includes(hid)) { const v = T.y[hid][idx]; if (v != null) { const b = bl(v); HOVER = {st:by(hid), label:by(hid).name + " · portfolio value",')

# ---------------------------------------------------------------- controls: Unified first, benchmarks as "compare with"
rep('''  $$("#modes button").forEach(b => b.classList.toggle("on", (b.dataset.m === "single") === single));\n''', '')
rep('''const chips = (single ? [] : STRATS).map(s => `<button class="chip''', '''const chips = (single ? [] : STRATS).map(s => `${s.id === "A" ? `<span class="clab">Compare with</span>` : ""}<button class="chip''')
rep('["#modes","#ranges","#units","#tabs"].forEach(s => slider($(s)));', '["#ranges","#units","#tabs","#btabs"].forEach(s => $(s) && slider($(s)));')
rep('''$$(".card").forEach(c => c.classList.toggle("sel", S.sel === c.dataset.id));''', '''$$(".card").forEach(c => c.classList.toggle("sel", S.vis.has(c.dataset.id)));''')
a = s.index('  $("#cnote").textContent = STRATS.some('); b = s.index('\n', a)
s = s[:a] + '''  const others = [...S.vis].some(id => id !== "U") || S.bench.size, un = UJ ? (UJ.open_positions || []).length + (UJ.closed_trades || 0) : 0;
  $("#cnote").textContent = others ? "Benchmarks are shown as if each had $10,000 when the Unified Model started, so every line covers the same period." : un ? "" : "The line starts moving once the Unified Model holds a position.";''' + s[b:]

# ---------------------------------------------------------------- shell
a = s.index('function shell(){'); b = s.index('// ---------------------------------------------------------------- updates')
s = s[:a] + r'''function shell(){
  $("#app").innerHTML = `
  <div class="hero">
    <div class="eyebrow rise" style="--i:0"><i></i><span id="eyebrow">Paper trading</span></div>
    <h1 class="rise" style="--i:1">Unified Model</h1>
    <p class="intro-p rise" style="--i:2">One weighted model reads every MINT forecast, trades live Bitcoin and gold with $10,000 of virtual money, and learns only from evidence.</p>
    <p class="umeta rise" style="--i:3" id="umeta"></p>
  </div>

  <div class="panel rise" style="--i:4" id="panel">
    <div class="phead">
      <div><div class="pl" id="pl"><i></i><span></span></div><div class="big" id="big">$10,000.00</div>
        <div class="dl"><span id="dl1"></span><span class="when" id="dl2"></span></div></div>
      <div class="ctrls"><div class="seg" id="ranges"><span class="pillbg"></span>${Object.keys(RANGES).map(r => `<button data-r="${r}">${RL[r]}</button>`).join("")}</div></div>
    </div>
    <div class="toolbar"><div class="chips" id="chips"></div>
      <div style="display:flex;gap:14px;align-items:center;flex-wrap:wrap"><div class="seg" id="units"><span class="pillbg"></span><button data-u="pct">%</button><button data-u="usd">$</button></div>
      <button class="sw" id="mk" aria-pressed="false"><b></b>Trade markers</button></div></div>
    <div id="chart"></div><p class="cnote" id="cnote"></p>
  </div>
  <div class="kpis rise" style="--i:5" id="kpis"></div>
  <p class="klegend rise" style="--i:6">A dash (–) means not available yet. A zero is a real zero.</p>

  <section id="trades"><div class="sh"><div><h2>Trades</h2><p class="sub">Every position, and every decision on a fresh forecast, with the reasoning recorded at the time.</p></div>
    <div class="tabs" id="tabs"><span class="pillbg"></span><button data-f="open" class="on">Open</button><button data-f="closed">Completed</button><button data-f="dec">Decisions</button></div></div>
    <div id="tlist"></div></section>

  <section id="model"><div class="sh"><div><h2>How it decides</h2><p class="sub">Each fact's weight in the expected profit, and how far the learning has come.</p></div></div>
    <div class="two2"><div class="box" id="weights"></div><div class="box" id="learn"></div></div></section>

  <section id="working"><div class="sh"><div><h2>Is it working?</h2><p class="sub">Expected against actual results, how sure each trade was, and what trading costs.</p></div></div>
    <div class="box" id="work"></div></section>

  <section id="benchsec"><details class="bench" id="bench"><summary><span><span class="bt">Benchmarks</span><small id="bsum">The four original strategies keep running for research.</small></span><i class="cv" aria-hidden="true"></i></summary>
    <div class="bbody">
      <h3>Same period as the Unified Model</h3><div id="bsame"></div>
      <h3>Their full history</h3><div id="bfull"></div>
      <div class="cards" id="cards">${BSTRATS.map((s,i) => `<button class="card" style="--c:${s.hex}" data-id="${s.id}" aria-pressed="false" title="Show or hide on the graph above">
        <span class="row1"><span class="rank"></span><span class="leadtag"><svg viewBox="0 0 12 12" fill="currentColor"><path d="M6 .8l1.5 3.3 3.6.4-2.7 2.4.8 3.5L6 8.5 2.8 10.4l.8-3.5L.9 4.5l3.6-.4z"/></svg><span>Leading</span></span></span>
        <span class="name"><i></i>${s.name}</span><span class="tag" style="display:block">${s.tag}</span>
        <span class="bal" style="display:block"></span><span class="delta flat"><span class="dp"></span><s></s><span class="du"></span></span>
        <svg class="spark" viewBox="0 0 300 58" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="sg${s.id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${s.hex}" stop-opacity=".16"/><stop offset="1" stop-color="${s.hex}" stop-opacity="0"/></linearGradient></defs><path class="fl" fill="url(#sg${s.id})"/><path class="ln"/></svg>
      </button>`).join("")}</div>
      <div class="sh"><div><h3 style="margin:0">Their trades</h3></div><div class="tabs" id="btabs"><span class="pillbg"></span><button data-f="all" class="on">All</button>${BSTRATS.map(s => `<button data-f="${s.id}">${s.short}</button>`).join("")}</div></div>
      <div id="btlist"></div>
      <h3>Experiment details</h3><div class="acc" id="acc"></div>
    </div></details></section>
  <p class="foot" id="foot"></p>`;
  bindShell();
}

''' + s[b:]

rep('function update(){ statusUpdate(); eyebrowUpdate(); cardsUpdate(); headlineUpdate(); controlsUpdate(); chartUpdate(!first); tradesUpdate(); analyticsUpdate(); footUpdate(); }',
    'function update(){ statusUpdate(); eyebrowUpdate(); kpiUpdate(); headlineUpdate(); controlsUpdate(); chartUpdate(!first); tradesUpdate(); modelUpdate(); workUpdate(); benchUpdate(); cardsUpdate(); btradesUpdate(); analyticsUpdate(); footUpdate(); }')
a = s.index('function eyebrowUpdate(){'); b = s.index('function cardsUpdate(){')
s = s[:a] + '''function eyebrowUpdate(){
  $("#eyebrow").textContent = RUN === "validation" ? "Paper trading · Practice run" : "Paper trading";
  const u = UJ || {}, m = u.model || {}, op = (u.open_positions || []).length;
  $("#umeta").textContent = UJ ? `Started ${when(u.inception)} · model ${m.version || "–"} · ${op} open ${op === 1 ? "trade" : "trades"} · ${u.closed_trades || 0} completed` : "Starting up: the first data arrives within five minutes.";
}
''' + s[b:]
rep('''  const order = rankOrder(), lead = leader(), host = $("#cards");''', '''  const order = rankOrder(), lead = leader(), host = $("#cards"); if (!host) return;''')
rep('''  STRATS.forEach(s => {
    const c = $(`.card[data-id="${s.id}"]`), eq = equity(s.id)''', '''  BSTRATS.forEach(s => {
    const c = $(`.card[data-id="${s.id}"]`), eq = equity(s.id)''')
rep('''c.style.order = s.primary ? -2 : order.indexOf(s.id); $(".rank", c).textContent = s.primary ? "PRIMARY · IN DEVELOPMENT" : String(order.indexOf(s.id) + 1).padStart(2, "0");
    c.classList.toggle("isl", lead === s.id); c.classList.toggle("sel", S.sel === s.id); c.setAttribute("aria-pressed", S.sel === s.id);''',
'''c.style.order = order.indexOf(s.id); $(".rank", c).textContent = String(order.indexOf(s.id) + 1).padStart(2, "0");
    c.classList.toggle("isl", lead === s.id); c.classList.toggle("sel", S.vis.has(s.id)); c.setAttribute("aria-pressed", S.vis.has(s.id));''')

# ---------------------------------------------------------------- KPIs, Unified trades and decisions, model, working, benchmarks
a = s.index('// ---------------------------------------------------------------- trades\nfunction tradesUpdate(){'); b = s.index('function tradeHTML(t){')
s = s[:a] + r'''// ---------------------------------------------------------------- Unified Model: key numbers ("–" = not available yet, never shown as 0)
const NA = "–";
function kpiUpdate(){
  const u = UJ || {}, cl = u.closed_trades || 0, op = (u.open_positions || []), un = op.reduce((a, p) => a + (p.unrealized || 0), 0), eq = u.equity_now ?? START_CASH, ret = (eq / START_CASH - 1) * 100;
  const ea = ((RV || {}).expected_vs_actual || {}).real_trades || {}, costs = (u.fees || 0) + (u.slippage || 0), k = kls(eq - START_CASH);
  const T = [
    {k:"Portfolio value", v:bal(eq), c:k, s:`${usd(eq - START_CASH)} since it started`, cls:"pv"},
    {k:"Return", v:pct(ret), c:k, s:`since ${when(u.inception)}`},
    {k:"Win rate", v:cl ? fmt(u.wins / cl * 100, 0) + "%" : NA, s:cl ? `${u.wins} of ${cl} completed trades made money` : "After the first completed trade"},
    {k:"Largest drop", v:u.max_drawdown_pct != null ? pct(-u.max_drawdown_pct) : NA, c:u.max_drawdown_pct > 0 ? "down" : "", s:"From its highest value so far"},
    {k:"Trades", v:`${op.length}<small>open</small>${cl}<small>done</small>`, s:"Positions held now, and completed"},
    {k:"Realised profit", v:cl ? usd(u.realized) : NA, c:cl ? kls(u.realized) : "", s:cl ? "Completed trades, after all costs" : "Nothing completed yet"},
    {k:"Open profit", v:op.length ? usd(un) : NA, c:op.length ? kls(un) : "", s:op.length ? "Not locked in; before exit fees" : "No open position"},
    {k:"Costs paid", v:usd(-costs), s:`Fees ${usd(-(u.fees || 0))} · slippage ${usd(-(u.slippage || 0))} · funding ${usd(u.funding || 0)}`},
    {k:"Expected vs actual", v:ea.n ? `${pct(ea.mean_expected_pct)}<small>→</small>${pct(ea.mean_actual_pct)}` : NA, s:ea.n ? `Average per completed trade (${ea.n})` : "After the first completed trade"}];
  const html = T.map(t => `<div class="kpi ${t.v === NA ? "isna" : ""} ${t.cls || ""}"><div class="k">${t.k}</div><div class="v ${t.c || ""}" title="${t.v === NA ? "Not available yet" : ""}">${t.v}</div><div class="s">${esc(t.s)}</div></div>`).join("");
  if (lastSig.kpi !== html) { lastSig.kpi = html; $("#kpis").innerHTML = html; }
}

const DACT = {buy:["Bought", "go"], short:["Sold short", "go"], wait:["Waiting", ""], avoid:["Passed", ""], skip:["Skipped", ""], hold:["Already held", ""]};
const confOf = d => { const c = (((RV || {}).uncertainty || {}).live_decisions || []).find(x => x.time === d.time && x.asset === d.asset); return c ? c.confidence : null; };
function decHTML(d){
  const a = DACT[d.action] || [cap(d.action), ""], c = confOf(d);
  return `<div class="dec"><span class="dact ${a[1]}">${a[0]}</span><span class="dt"><b>${esc(d.asset)} · ${esc(d.direction || "")} ${fmt(Math.abs(d.forecast_pct || 0), 2)}% within ${fmt(d.window_hours || 0, 0)} h</b><span>${esc(d.title || "")}</span><small>${when(d.time)} · ${esc(d.reason || "")}</small></span>
    <span class="dx">expected<b>${pct(d.expected_net_pct)}</b>${c != null ? `${Math.round(c * 100)}% sure` : ""}</span></div>`;
}
function tradesUpdate(){
  const u = UJ || {}, op = (u.open_positions || []).map(p => ({...p, portfolio:"U", status:"open", pid:"U"})),
    cl = (u.trades || []).map(t => ({...t, status:"closed", pid:"U"})).sort((a,b) => new Date(b.exit_time) - new Date(a.exit_time)), dc = (u.decisions || []).slice().reverse();
  const n = {open:op.length, closed:cl.length, dec:dc.length};
  $$("#tabs button").forEach(b => { b.textContent = {open:"Open", closed:"Completed", dec:"Decisions"}[b.dataset.f] + ` · ${n[b.dataset.f]}`; b.classList.toggle("on", b.dataset.f === S.utab); });
  const list = S.utab === "open" ? op : S.utab === "closed" ? cl : dc, lim = 8, rows = S.ushowAll ? list : list.slice(0, lim);
  const empty = {open:["No open position", "It enters only when a fresh MINT forecast scores above zero after costs. Most of the time it waits."],
    closed:["No completed trades yet", "Win rate, realised profit and expected-vs-actual appear after the first trade closes."], dec:["No decisions yet", "It decides as soon as MINT makes a fresh forecast."]}[S.utab];
  const html = `<div class="tlist">${list.length ? rows.map(S.utab === "dec" ? decHTML : tradeHTML).join("") + (list.length > lim ? `<button class="more" data-more="u">${S.ushowAll ? "Show fewer" : `Show all ${list.length}`}</button>` : "") : `<div class="empty"><b>${empty[0]}</b>${empty[1]}</div>`}</div>`;
  if (lastSig.trades === html) return; lastSig.trades = html;
  const y = window.scrollY; $("#tlist").innerHTML = html; window.scrollTo(0, y); slider($("#tabs"));
}
function btradesUpdate(){
  const list = allTrades().filter(t => t.pid !== "U" && (S.filter === "all" || t.pid === S.filter)), lim = 8, rows = S.showAll ? list : list.slice(0, lim);
  const html = list.length ? `<div class="tlist">${rows.map(tradeHTML).join("")}${list.length > lim ? `<button class="more" data-more="b">${S.showAll ? "Show fewer" : `Show all ${list.length} trades`}</button>` : ""}</div>` :
    `<div class="tlist"><div class="empty"><b>No trades yet for this strategy</b>The original strategies trade only on strong, fresh MINT alerts.</div></div>`;
  if (lastSig.btrades === html) return; lastSig.btrades = html; $("#btlist").innerHTML = html;
}

function modelUpdate(){
  const m = (UJ || {}).model || {}, f = m.features || [], w = m.weights || [], ci = m.ci95 || {}, to = m.trained_on || {};
  const ev = f.map((k, i) => ({k, w:w[i] || 0, ci:ci[k]})).filter(x => x.w).sort((a, b) => Math.abs(b.w) - Math.abs(a.w)), zero = f.filter((k, i) => !w[i]);
  const mx = Math.max(.02, ...ev.map(x => Math.max(Math.abs(x.w), ...(x.ci || []).map(Math.abs)))), X = v => 50 + v / mx * 50;
  const rows = ev.map(x => { const c = x.w > 0 ? "var(--up)" : "var(--down)", lo = X(Math.min(...(x.ci || [x.w, x.w]))), hi = X(Math.max(...(x.ci || [x.w, x.w])));
    return `<div class="wrow"><span class="wn">${esc(FACT[x.k] || x.k)}<small>${x.k === "gold" ? (x.w > 0 ? "Favours gold over Bitcoin" : "Favours Bitcoin over gold") : x.k === "short" ? (x.w > 0 ? "Favours down over up" : "Favours up over down") : x.w > 0 ? "Counts in favour of trading" : "Counts against trading"}${x.ci ? ` · likely ${fmt(x.ci[0], 3)} to ${fmt(x.ci[1], 3)}` : ""}</small></span>
      <span class="wtr" style="--c:${c}"><i class="ci" style="left:${lo}%;width:${Math.max(.8, hi - lo)}%"></i><i class="wv" style="--o:${x.w > 0 ? "0%" : "100%"};${x.w > 0 ? `left:50%;width:${X(x.w) - 50}%` : `left:${X(x.w)}%;width:${50 - X(x.w)}%`}"></i></span><b style="color:${c}">${x.w > 0 ? "+" : "−"}${fmt(Math.abs(x.w), 3)}</b></div>`; }).join("");
  const wh = `<h3>Weights in use · model ${esc(m.version || "–")}</h3><p class="l">Each fresh forecast gets an expected profit after costs: a weighted sum of the facts below. It trades only above zero. A fact gets weight only when the evidence for it holds up; the rest stay at zero.</p>
    <div class="wrows">${rows || `<p class="l">No fact has proven weight yet.</p>`}</div>
    ${zero.length ? `<h3 style="margin-top:22px">No evidence yet · weight 0</h3><div class="zchips">${zero.map(k => `<span class="zchip">${esc(FACT[k] || k)}</span>`).join("")}</div>` : ""}
    <p class="l" style="margin-top:18px;font-size:13px">Fitted on ${to.forecasts || "–"} past forecasts (${to.episodes || "–"} separate news stories), ${when(to.from)} to ${when(to.to)}. These starting weights were checked on the same data they came from, so they are a starting point, not proof. Weight units: % of position per typical change in the fact.</p>`;
  const rv = RV || {}, uf = rv.unseen_forecasts || {n:0, episodes:0}, th = rv.thresholds || {min_outcomes:60, min_episodes:30}, inc = UJ ? new Date(UJ.inception).getTime() : Date.now(), due = inc + 28 * 864e5, L = (UJ || {}).learning || [];
  const bar = (label, a, b, txt) => `<div class="prow"><div class="pt"><span>${label}</span><b>${txt || `${a} of ${b}`}</b></div><div class="pbar"><i data-w="${Math.min(100, Math.max(a ? 2 : 0, a / b * 100))}"></i></div></div>`;
  const ch = ((rv.challengers || {}).policies) || {};
  const lh = `<h3>Learning progress</h3><p class="l">It learns from every decision, including the forecasts it passed on. Changes are only proposed with enough new evidence, tested on forecasts the model has never seen, and switched on only with your approval.</p>
    ${bar("Finished forecasts since it started", uf.n || 0, th.min_outcomes)}${bar("Separate news stories", uf.episodes || 0, th.min_episodes)}
    ${bar("Next weight proposal", Math.max(0, Date.now() - inc), due - inc, new Date(due).toLocaleDateString(undefined, {month:"short", day:"numeric"}))}
    <h3 style="margin-top:22px">Proposals</h3><p class="l">${L.length ? L.map(c => `${esc(c.id)}: ${esc(c.status)}`).join(" · ") : "None yet. The first comes four weeks after the start."}</p>
    <h3 style="margin-top:18px">Ideas being tested</h3>${Object.keys(ch).length ? `<div class="fit">` + TB(["Idea", "Taken", "Status"], Object.entries(ch).filter(([k]) => !k.startsWith("v1")).map(([k, v]) => ({c:[`<b>${esc(k)}</b><br><small style="color:var(--muted);white-space:normal">${esc(v.what || "")}</small>`, `${v.traded} of ${v.forecasts}`, `<span class="ubadge ${/advantage/.test(v.status || "") ? "go" : ""}">${esc(v.status || "collecting")}</span>`]}))) + `</div>` : `<p class="l">Starts with the first hourly review.</p>`}`;
  if (lastSig.w !== wh) { lastSig.w = wh; $("#weights").innerHTML = wh; }
  if (lastSig.l !== lh) { lastSig.l = lh; $("#learn").innerHTML = lh; }
  requestAnimationFrame(() => $$("#learn .pbar i").forEach(i => i.style.width = i.dataset.w + "%"));
}

function workUpdate(){
  const rv = RV;
  if (!rv) { const h = `<p class="l">The first hourly review has not run yet.</p>`; if (lastSig.wk !== h) { lastSig.wk = h; $("#work").innerHTML = h; } return; }
  const uf = rv.unseen_forecasts || {}, ea = rv.expected_vs_actual || {}, rt = ea.real_trades || {}, us = ea.unseen_forecasts || {}, un = rv.uncertainty || {}, rc = rv.reversals_costs || {}, ms = rv.missed || {}, cg = (rv.conditions || {}).groups || {};
  const h = `<p class="l">${uf.status === "collecting" ? `Early days: ${uf.n || 0} of ${rv.thresholds.min_outcomes} finished forecasts so far. Treat every number below as early until then.` : "Enough new forecasts have finished to judge the model."} Unseen forecasts are those made after the model started; it was never trained on them.</p>
    <h3 style="margin-top:20px">Expected vs actual profit</h3><div class="fit">${TB(["", "Count", "Expected", "Actual"], [
      {c:["Its completed trades", rt.n || 0, rt.n ? pct(rt.mean_expected_pct) : NA, rt.n ? pct(rt.mean_actual_pct) : NA]},
      {c:["Unseen forecasts it would take", us.traded || 0, us.traded ? pct(us.mean_expected_traded_pct) : NA, us.traded ? pct(us.mean_actual_traded_pct) : NA]},
      {c:["Unseen forecasts it would skip", (us.n || 0) - (us.traded || 0), (us.n || 0) > (us.traded || 0) ? "below 0" : NA, (us.n || 0) > (us.traded || 0) ? pct(us.mean_actual_skipped_pct) : NA]}])}</div>
    <p class="l" style="font-size:13px">Per trade, as % of position, after costs.${us.corr_expected_actual != null ? ` Link between expected and actual: ${fmt(us.corr_expected_actual, 2)} (0 means none, 1 means perfect).` : ""}</p>
    <h3 style="margin-top:20px">How sure was each trade?</h3><p class="l">The share of 200 refits of the model, each on a reshuffled history, that also expected a profit. Below 80% means the expected profit could easily be zero or negative.</p>
    ${(un.live_decisions || []).length ? `<div class="fit">` + TB(["Trade", "Expected", "Confidence"], un.live_decisions.slice(-8).reverse().map(d => ({c:[`${esc(d.asset)} · ${when(d.time)}`, pct(d.expected_pct), `${Math.round(d.confidence * 100)}%`]}))) + `</div>` : `<p class="l">No trades yet.</p>`}
    <h3 style="margin-top:20px">Costs and reversals</h3><p class="l">${rc.closed_trades ? `${rc.closed_trades} completed · ${rc.reversals} reversals (${usd(rc.reversal_net_pnl)}, of which ${usd(-rc.reversal_costs)} costs) · fees and slippage ${usd(-rc.fees_slippage_total)} · funding ${usd(rc.funding_total)}${rc.costs_vs_gross_moves != null ? ` · costs were ${Math.round(rc.costs_vs_gross_moves * 100)}% of the price moves it traded` : ""}${rc.mean_hold_hours != null ? ` · average hold ${fmt(rc.mean_hold_hours, 1)} h` : ""}.` : "Available after the first completed trade."}</p>
    <h3 style="margin-top:20px">Missed opportunities</h3><p class="l">${ms.considered ? `Of ${ms.considered} finished forecasts it looked at, it took ${ms.taken_n} (average ${pct(ms.taken_mean_pct)}) and passed on ${ms.passed_n} (average ${pct(ms.passed_mean_pct)}; ${ms.passed_would_have_won} would have made money).` : "Available once forecasts it looked at have finished."}</p>
    ${Object.values(cg).some(v => v.n) ? `<h3 style="margin-top:20px">Across market conditions</h3><div class="fit">` + TB(["Condition", "Forecasts", "Taken", "Skipped"], Object.entries(cg).map(([k, v]) => ({c:[esc(cap(k)), v.n, v.traded ? pct(v.traded_mean_pct) : NA, v.n > v.traded ? pct(v.skipped_mean_pct) : NA]}))) + `<p class="l" style="font-size:13px">Average result per forecast taken or skipped.</p></div>` : ""}`;
  if (lastSig.wk !== h) { lastSig.wk = h; $("#work").innerHTML = h; }
}

const BNAME = {U:"Unified Model", A:"Ride the News", B:"Wait for Confirmation", C:"Fade the Overreaction", D:"Adaptive Selector", G:"Buy and hold", F_median:"Random entry (median of 25)", E_median:"Random selector (median of 25)"};
function samePeriod(){
  const t0 = U0(); if (t0 == null) return [];
  return ["U", "A", "B", "C", "D", "G", "F_median", "E_median"].map(id => {
    let start, ser;
    if (id === "U") { start = START_CASH; ser = ((UJ.equity || []).map(p => p[1])).concat([UJ.equity_now]); }
    else { start = BASEV[id]; ser = PTS.filter(p => p.t >= t0 && p[id] != null).map(p => p[id]); }
    if (!start || !ser.length) return null;
    let peak = start, dd = 0; ser.forEach(v => { peak = Math.max(peak, v); dd = Math.max(dd, 1 - v / peak); });
    const tr = id === "U" ? (UJ.closed_trades || 0) + (UJ.open_positions || []).length : /^[ABCD]$/.test(id) ? (D.trades || []).concat(D.open_positions || []).filter(t => t.portfolio === id && new Date(t.entry_time).getTime() >= t0).length : null;
    return {id, ret:(ser[ser.length - 1] / start - 1) * 100, dd:dd * 100, tr};
  }).filter(Boolean);
}
function benchUpdate(){
  const sp = samePeriod(), u = sp.find(x => x.id === "U"), best = sp.filter(x => x.id !== "U").sort((a, b) => b.ret - a.ret)[0];
  $("#bsum").textContent = u && best ? `Since the Unified Model started: Unified ${pct(u.ret)} · best benchmark ${BNAME[best.id]} ${pct(best.ret)}` : "The four original strategies keep running for research.";
  const t1 = `<p class="l">Change since ${UJ ? when(UJ.inception) : "the start"}. Each benchmark is measured from its value at that moment, so every row covers exactly the same time.</p><div class="fit">` +
    TB(["Strategy", "Change", "Largest drop", "Trades"], sp.slice().sort((a, b) => b.ret - a.ret).map(x => ({cls:x.id === "U" ? "me" : "", c:[esc(BNAME[x.id]), pct(x.ret), pct(-x.dd), x.tr == null ? NA : x.tr]}))) + `</div>`;
  const mt = (D.evaluation || {}).metrics || {}, ctl = (D.evaluation || {}).controls || {};
  const t2 = `<p class="l">Since ${when(D.start)}, when the original experiment began.</p><div class="fit">` + TB(["Strategy", "Value", "Return", "Completed", "Win rate"], BSTRATS.map(s => { const m = mt[s.id] || {};
      return {c:[esc(s.name), m.equity != null ? bal(m.equity) : NA, pct(m.return_pct), m.closed_trades ?? NA, m.closed_trades ? fmt(m.win_rate * 100, 0) + "%" : NA]}; })
    .concat([{c:["Buy and hold", mt.G && mt.G.equity != null ? bal(mt.G.equity) : equity("G") ? bal(equity("G")) : NA, pct(mt.G ? mt.G.return_pct : (equity("G") / START_CASH - 1) * 100), NA, NA]}])) + `</div>`;
  if (lastSig.b1 !== t1) { lastSig.b1 = t1; $("#bsame").innerHTML = t1; }
  if (lastSig.b2 !== t2) { lastSig.b2 = t2; $("#bfull").innerHTML = t2; }
}

''' + s[b:]

# Unified open trades: show the position's own open result
rep('''  if (open) right = one ? `<span style="color:var(--${openPnl(t.pid) >= 0 ? "up" : "down"})">${usd(openPnl(t.pid))}</span><small>open · after fees so far</small>` : `<span class="chipr live">Open</span>`;''',
    '''  if (open && t.pid === "U") right = t.unrealized != null ? `<span style="color:var(--${t.unrealized >= 0 ? "up" : "down"})">${usd(t.unrealized)}</span><small>open · before exit fees</small>` : `<span class="chipr live">Open</span>`;
  else if (open) right = one ? `<span style="color:var(--${openPnl(t.pid) >= 0 ? "up" : "down"})">${usd(openPnl(t.pid))}</span><small>open · after fees so far</small>` : `<span class="chipr live">Open</span>`;''')

# Analytics groups: the Unified ones now have their own sections
rep('const host = $("#acc"), G = groups();', 'const host = $("#acc"), G = groups().filter(g => g[0] !== "unified" && g[0] !== "uwork");')

# ---------------------------------------------------------------- events
rep('''  $("#cards").addEventListener("click", e => { const c = e.target.closest(".card"); if (!c) return; select(c.dataset.id); if (matchMedia("(max-width:760px)").matches) $("#panel").scrollIntoView({behavior:"smooth", block:"start"}); });
  $("#modes").addEventListener("click", e => { const b = e.target.closest("[data-m]"); if (!b) return; S.sel = b.dataset.m === "single" ? (S.sel || (UJ ? "U" : leader()) || "A") : null; HOVER = null; cardsUpdate(); headlineUpdate(); controlsUpdate(); chartUpdate(true); });''',
'''  $("#cards").addEventListener("click", e => { const c = e.target.closest(".card"); if (!c) return; const id = c.dataset.id; S.vis.has(id) ? S.vis.delete(id) : S.vis.add(id); S.vis.add("U"); HOVER = null; cardsUpdate(); controlsUpdate(); chartUpdate(true); $("#panel").scrollIntoView({behavior:"smooth", block:"start"}); });''')
rep('''  $("#tabs").addEventListener("click", e => { const b = e.target.closest("[data-f]"); if (!b) return; S.filter = b.dataset.f; S.showAll = false; $$("#tabs button").forEach(x => x.classList.toggle("on", x === b)); slider($("#tabs")); tradesUpdate(); });
  $("#trades").addEventListener("click", e => { if (e.target.closest("[data-more]")) { S.showAll = !S.showAll; tradesUpdate(); return; }
    const b = e.target.closest("[data-ex]"); if (!b) return; const t = b.closest(".trade"), k = t.dataset.k, o = t.classList.toggle("open"); o ? S.open.add(k) : S.open.delete(k); b.setAttribute("aria-expanded", o); lastSig.trades = null; });''',
'''  $("#tabs").addEventListener("click", e => { const b = e.target.closest("[data-f]"); if (!b) return; S.utab = b.dataset.f; S.ushowAll = false; lastSig.trades = null; tradesUpdate(); });
  $("#btabs").addEventListener("click", e => { const b = e.target.closest("[data-f]"); if (!b) return; S.filter = b.dataset.f; S.showAll = false; $$("#btabs button").forEach(x => x.classList.toggle("on", x === b)); slider($("#btabs")); btradesUpdate(); });
  $("#bench").addEventListener("toggle", () => { if ($("#bench").open) { ["#btabs"].forEach(s => slider($(s))); $$("#cards .card").forEach(c => { const s = by(c.dataset.id); const ln = $("path.ln", c); if (ln) ln._drawn = false; sparkUpdate(c, s); }); } });
  $("#app").addEventListener("click", e => { const mo = e.target.closest("[data-more]"); if (mo) { if (mo.dataset.more === "u") { S.ushowAll = !S.ushowAll; tradesUpdate(); } else { S.showAll = !S.showAll; btradesUpdate(); } return; }
    const b = e.target.closest("[data-ex]"); if (!b) return; const t = b.closest(".trade"), k = t.dataset.k, o = t.classList.toggle("open"); o ? S.open.add(k) : S.open.delete(k); b.setAttribute("aria-expanded", o); lastSig.trades = null; lastSig.btrades = null; });''')
rep('PTS = buildPoints();', 'PTS = buildPoints(); computeBase();')
rep("// MINT paper trading dashboard. Read-only: it only reads data.json and equity.json, which the paper engine writes.",
    "// MINT paper trading dashboard, built around the Unified Model. Read-only: it reads data.json, equity.json, unified.json and unified_review.json, which the paper engine writes.")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s))
