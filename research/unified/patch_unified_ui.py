import sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
# --- palette and state
rep('''const STRATS = [
  {id:"A",''', '''const STRATS = [
  {id:"U", hex:"#22252A", name:"Unified Model",         short:"Unified",  tag:"One weighted model over every signal. Learns only from evidence.", primary:true},
  {id:"A",''')
rep('''const ALLS = STRATS.concat(BENCH),''', '''const BSTRATS = STRATS.filter(s => !s.primary);
const ALLS = STRATS.concat(BENCH),''')
rep('''vis:new Set(["A","B","C","D"])''', '''vis:new Set(["U","A","B","C","D"])''')
rep('''let D = null, EQ = null, RUN = "official", PTS = [], first = true;''', '''let D = null, EQ = null, UJ = null, RUN = "official", PTS = [], first = true;''')
# --- data
rep('''  try { eq = await getJSON(run === "validation" ? "validation/equity.json" : "equity.json"); } catch(e) { eq = null; }
  return {data, eq, run};''', '''  try { eq = await getJSON(run === "validation" ? "validation/equity.json" : "equity.json"); } catch(e) { eq = null; }
  let u = null; try { u = await getJSON(run === "validation" ? "validation/unified.json" : "unified.json"); } catch(e) { u = null; }
  return {data, eq, run, u};''')
rep('''const metric = id => ((D.evaluation || {}).metrics || {})[id] || {};''', '''const uMetric = () => { const u = UJ || {}; return {equity: u.equity_now ?? START_CASH, closed_trades: u.closed_trades || 0, open_positions: (u.open_positions || []).length,
  return_pct: u.return_pct ?? 0, win_rate: u.closed_trades ? u.wins / u.closed_trades : null, max_drawdown_pct: u.max_drawdown_pct, fees: u.fees || 0, funding: u.funding || 0,
  slippage_cost: u.slippage || 0, net_pnl_closed: u.realized || 0, profit_factor: null}; };
const metric = id => id === "U" ? uMetric() : ((D.evaluation || {}).metrics || {})[id] || {};''')
rep('''function buildPoints(){''', '''function buildPoints(){
  const pts = buildPoints0(), ue = (UJ && UJ.equity) || [], t0 = UJ ? new Date(UJ.inception).getTime() : Infinity; let j = -1;
  pts.forEach(p => { while (j + 1 < ue.length && new Date(ue[j+1][0]).getTime() <= p.t) j++; p.U = j >= 0 ? ue[j][1] : p.t >= t0 ? START_CASH : null; });
  if (UJ && pts.length) pts[pts.length-1].U = UJ.equity_now;
  return pts;
}
function buildPoints0(){''')
rep('''const leader = () => { const e = STRATS.map(''', '''const leader = () => { const e = STRATS.map(''')
rep('''const rankOrder = () => STRATS.map(s => s.id)''', '''const rankOrder = () => BSTRATS.map(s => s.id)''')
rep('''const openPnl = id => equity(id) - START_CASH - (metric(id).net_pnl_closed || 0);''', '''const openPnl = id => id === "U" ? ((UJ && UJ.open_positions) || []).reduce((a, p) => a + (p.unrealized || 0), 0) : equity(id) - START_CASH - (metric(id).net_pnl_closed || 0);''')
rep('''  (D.trades || []).forEach(t => { if (STRATS.some(s => s.id === t.portfolio)) out.push({...t, status:"closed", pid:t.portfolio}); });''', '''  (D.trades || []).forEach(t => { if (STRATS.some(s => s.id === t.portfolio)) out.push({...t, status:"closed", pid:t.portfolio}); });
  if (UJ) { (UJ.open_positions || []).forEach(p => out.push({...p, portfolio:"U", status:"open", pid:"U"})); (UJ.trades || []).forEach(t => out.push({...t, status:"closed", pid:"U"})); }''')
rep('''one = (D.open_positions || []).filter(p => p.portfolio === t.pid).length === 1;''', '''one = t.pid === "U" ? ((UJ && UJ.open_positions) || []).length === 1 : (D.open_positions || []).filter(p => p.portfolio === t.pid).length === 1;''')
rep('''    const changed = initial || r.data.generated !== (D && D.generated) || (r.eq && EQ && r.eq.points.length !== EQ.points.length);
    D = r.data; EQ = r.eq; RUN = r.run;''', '''    const changed = initial || r.data.generated !== (D && D.generated) || (r.eq && EQ && r.eq.points.length !== EQ.points.length) || ((r.u && r.u.generated) !== (UJ && UJ.generated));
    D = r.data; EQ = r.eq; RUN = r.run; UJ = r.u;''')
# --- cards: Unified first and full width, then the four benchmarks
rep('''    <h1 class="rise" style="--i:1">Four strategies.<br>One market.</h1>
    <p class="intro-p rise" style="--i:2">Each strategy trades the same live Bitcoin and gold prices with the same $10,000 of virtual money. Only the decisions differ.</p>''',
'''    <h1 class="rise" style="--i:1">One unified model.<br>Four benchmarks.</h1>
    <p class="intro-p rise" style="--i:2">A single weighted model trades live Bitcoin and gold with $10,000 of virtual money, next to the four original strategies. Same prices, same costs. Only the decisions differ.</p>''')
rep('''    <button class="card rise" style="--c:${s.hex};--i:${i+4}" data-id="${s.id}" aria-pressed="false">''', '''    ${i === 1 ? `<div class="clabel rise" style="--i:5">Benchmarks · the original four strategies</div>` : ""}<button class="card rise ${s.primary ? "primary" : ""}" style="--c:${s.hex};--i:${i+4}" data-id="${s.id}" aria-pressed="false">''')
rep('''    c.style.order = order.indexOf(s.id); $(".rank", c).textContent = String(order.indexOf(s.id) + 1).padStart(2, "0");''',
'''    c.style.order = s.primary ? -2 : order.indexOf(s.id); $(".rank", c).textContent = s.primary ? "PRIMARY · IN DEVELOPMENT" : String(order.indexOf(s.id) + 1).padStart(2, "0");''')
rep('''.card:hover{transform:translateY(-3px);box-shadow:var(--shh)}''', '''.card:hover{transform:translateY(-3px);box-shadow:var(--shh)}
.card.primary{grid-column:1/-1;order:-2;background:linear-gradient(180deg,#FBFAF6 0,#fff 60%)}
.card.primary .rank{color:var(--ink);letter-spacing:.12em}
.clabel{grid-column:1/-1;order:-1;margin:14px 2px -4px;font-size:12px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--faint)}
.cbars{display:grid;gap:7px;margin-top:12px}.cbar{display:grid;grid-template-columns:minmax(120px,1fr) 1.2fr 64px;gap:10px;align-items:center;font-size:13.5px;color:var(--soft)}
.cbar .tr{position:relative;height:8px;border-radius:99px;background:var(--track)}.cbar .tr::after{content:"";position:absolute;left:50%;top:-3px;bottom:-3px;width:1px;background:#CFCABD}
.cbar .tr i{position:absolute;top:0;bottom:0;border-radius:99px}.cbar b{text-align:right;font-weight:600;color:var(--ink)}
.ubadge{display:inline-block;font-size:11.5px;font-weight:600;padding:1px 8px;border-radius:99px;background:var(--track);color:var(--soft)}.ubadge.go{background:var(--upbg);color:var(--up)}.ubadge.no{background:var(--downbg);color:var(--down)}''')
rep('''$$("#chips button")''', '''$$("#chips button")''', s.count('$$("#chips button")')) if '$$("#chips button")' in s else None
# thicker primary line
rep('''stroke-width="${isBench(s.id) ? 1.4 : 1.9}"''', '''stroke-width="${isBench(s.id) ? 1.4 : s.primary ? 2.4 : 1.9}"''')
# --- the Unified trade story
rep('''function storyHTML(t, s){''', '''const FACT = {log_news_age:"News age", done_fraction:"Move already done", forecast_vs_noise:"Forecast vs normal swing", probability:"MINT confidence",
  sources:"Number of sources", trend_with_side:"Trend in the trade's favour", alerted:"Alert, not background", relevant:"Relevant news", gold:"Asset is gold", short:"Direction is down"};
const UACT = {buy:"Bought", short:"Sold short", wait:"Waited", avoid:"Avoided", skip:"Skipped", hold:"Held", rejected:"Rejected"};
function contribHTML(c){
  const e = Object.entries(c || {}).sort((a,b) => Math.abs(b[1]) - Math.abs(a[1])), mx = Math.max(.05, ...e.map(x => Math.abs(x[1])));
  if (!e.length) return `<p style="color:var(--muted);font-size:13.5px">No fact has proven weight yet, so nothing pushed this decision either way.</p>`;
  return `<div class="cbars">${e.map(([k, v]) => { const w = Math.abs(v) / mx * 50; return `<div class="cbar"><span>${esc(FACT[k] || k)}</span><span class="tr"><i style="${v >= 0 ? `left:50%;width:${w}%;background:var(--up)` : `right:50%;width:${w}%;background:var(--down)`}"></i></span><b>${pct(v)}</b></div>`; }).join("")}</div>`;
}
function uStoryHTML(t, s){
  const decs = ((UJ && UJ.decisions) || []).filter(d => d.event_id === t.event_id).sort((a,b) => new Date(a.time) - new Date(b.time));
  const d = decs.find(x => x.action === "buy" || x.action === "short") || decs[decs.length - 1] || {}, f = d.facts || {}, open = t.status === "open", steps = [];
  const notional = t.notional ?? (t.qty && t.entry_price ? t.qty * t.entry_price : null), age = f.news_age_min;
  steps.push(["The news", `<p>${esc(d.title || t.event_id)}</p><p style="margin-top:6px;color:var(--muted);font-size:13.5px">${esc(t.asset)} forecast: ${esc(d.direction || "")} ${fmt(Math.abs(d.forecast_pct || 0), 2)}% within ${fmt(d.window_hours || 0, 0)} h · ${f.sources || 1} source${f.sources === 1 ? "" : "s"} · ${d.state === "alerted" ? "MINT alert" : "background item"}${age != null ? ` · news ${age >= 120 ? fmt(age/60, 1) + " h" : fmt(age, 0) + " min"} old` : ""}</p>`]);
  steps.push(["The decision", `<p>The model expected <b>${pct(d.expected_net_pct)}</b> after costs, above its ${pct(d.margin_pct || 0)} bar, so it ${t.side > 0 ? "bought" : "sold short"}. What moved the estimate:</p>${contribHTML(d.contributions)}
    <div class="kv" style="margin-top:14px"><div>Model<b>${esc(d.model || t.model || "–")}</b></div><div>Size<b>${notional ? px(notional) : "–"}</b></div><div>Entry<b>${px(t.entry_price)}</b></div>
      ${open ? `<div>Stop<b>${px(t.stop)}</b></div><div>Target<b>${px(t.target)}</b></div><div>Time exit<b>${when(t.expiry)}</b></div>` : `<div>Exits<b style="font-size:13.5px">stop, target or window end</b></div>`}</div>
    ${decs.length > 1 ? `<p style="margin-top:12px;color:var(--muted);font-size:13px">${decs.map(x => `${esc(UACT[x.action] || x.action)} · expected ${pct(x.expected_net_pct)} · ${when(x.time)}`).join("<br>")}</p>` : ""}`]);
  steps.push([open ? "Where it stands" : "The outcome", open ? `<p>Still open. It closes at its stop, its target, when the forecast window ends, or if a stronger opposite forecast arrives.</p><div class="kv"><div>Entry fee<b>${usd(-(t.entry_fee || 0))}</b></div><div>Open result<b>${usd(t.unrealized)}</b></div></div>` :
    `<p>${esc(EXITS[XR(t)] || cap(t.exit_reason || "Closed") + ".")} <span style="color:var(--muted)">${when(t.exit_time)}</span></p><div class="kv"><div>Exit<b>${px(t.exit_price)}</b></div><div>Gross<b>${usd(t.gross_pnl)}</b></div><div>Fees<b>${usd(-(t.fees || 0))}</b></div><div>Funding<b>${usd(t.funding || 0)}</b></div><div>Slippage<b>${usd(-((t.entry_slip_cost || 0) + (t.exit_slip_cost || 0)))}</b></div><div>Net result<b style="color:var(--${t.net_pnl >= 0 ? "up" : "down"})">${usd(t.net_pnl)}</b></div></div>
    <p style="margin-top:10px;color:var(--muted);font-size:13px">One result does not make a decision good or bad. The model is judged only on many decisions together.</p>`]);
  return `<div class="story"><div class="steps" style="--c:${s.hex}">${steps.map((p,i) => `<div class="step"><span class="n">${i+1}</span><h4>${p[0]}</h4>${p[1]}</div>`).join("")}</div></div>`;
}
function storyHTML(t, s){
  if (t.pid === "U") return uStoryHTML(t, s);''')
# --- analytics: Unified model and learning first; benchmark-only tables keep the four originals
rep('''  const dot = (c, n) => `<i class="d" style="--c:${c}"></i>${n}`;''', '''  const dot = (c, n) => `<i class="d" style="--c:${c}"></i>${n}`;
  if (UJ) { const m = UJ.model || {}, ci = m.ci95 || {}, L = UJ.learning || [], dd = (UJ.decisions || []).slice(-12).reverse(), cnt = {};
    (UJ.decisions || []).forEach(x => cnt[x.action] = (cnt[x.action] || 0) + 1);
    const due = new Date(new Date(UJ.inception).getTime() + 28 * 864e5);
    G.push(["unified", "How the Unified Model decides and learns", `model ${m.version || "–"} · ${Object.entries(cnt).map(([k,v]) => `${v} ${(UACT[k] || k).toLowerCase()}`).join(", ") || "no decisions yet"}`,
      `<p class="l">Every fresh MINT forecast, alert or background item, gets an expected profit after costs: a starting value plus a weighted sum of the facts below. It trades when that is above zero, waits while the forecast is fresh, and otherwise avoids it. A fact gets weight only if the evidence for it holds up across many past forecasts; all the others stay at zero.</p>` +
      TB(["Fact","Weight","95% range","Status"], (m.features || []).map((f, i) => ({c:[esc(FACT[f] || f), m.weights[i] ? fmt(m.weights[i], 3) : "0", ci[f] ? `${fmt(ci[f][0], 3)} to ${fmt(ci[f][1], 3)}` : "–", m.weights[i] ? `<span class="ubadge go">evidence</span>` : `<span class="ubadge">no evidence yet</span>`]})).concat([{c:["Starting value", fmt(m.intercept || 0, 3), m.intercept_ci95 ? `${fmt(m.intercept_ci95[0], 3)} to ${fmt(m.intercept_ci95[1], 3)}` : "–", m.intercept ? `<span class="ubadge go">evidence</span>` : `<span class="ubadge">no evidence yet</span>`]}])) +
      `<p class="l" style="margin-top:10px">Trained on ${(m.trained_on || {}).forecasts || "–"} forecasts (${(m.trained_on || {}).episodes || "–"} independent episodes), ${when((m.trained_on || {}).from)} to ${when((m.trained_on || {}).to)}. Weights are per standard deviation of each fact, in % of position.</p>` +
      `<div class="sub2">Learning: proposed weight changes</div><p class="l">Every 4 weeks the model refits on all forecasts so far. A proposal must beat the model in use on forecasts made after it (data it has never seen) before it can be used, and it is only switched on after your approval.</p>` +
      (L.length ? TB(["Proposal","Checkpoint","Status","On unseen data"], L.map(c => ({c:[esc(c.id), when(c.checkpoint), `<span class="ubadge ${c.status === "validated" ? "go" : c.status === "rejected" ? "no" : ""}">${esc(c.status)}</span>`, c.validation && c.validation.diff_ci95 ? `proposal ${pct(c.validation.candidate_value_pct, 3)} vs current ${pct(c.validation.active_value_pct, 3)} per forecast` : esc((c.validation || {}).status || "–")]}))) : `<p class="l">First proposal due ${when(due.toISOString())}.</p>`) +
      `<div class="sub2">Latest decisions</div>` + (dd.length ? dd.map(x => `<div class="li"><b>${esc(UACT[x.action] || x.action)}</b> · ${esc(x.asset)} · expected ${pct(x.expected_net_pct)}<br>${esc(x.title || "")}<small>${when(x.time)} · ${esc(x.reason || "")}</small></div>`).join("") : `<p class="l">Nothing yet. It decides as soon as MINT makes a fresh forecast.</p>`)]); }''')
rep('''const row = s => { const m = mt[s.id] || {};''', '''const row = s => { const m = s.id === "U" ? metric("U") : mt[s.id] || {};''')
rep('''TB(["Strategy","Trades","Rank vs random","Difference","95% range"], STRATS.map(''', '''TB(["Strategy","Trades","Rank vs random","Difference","95% range"], BSTRATS.map(''')
rep('''TB(["Scenario"].concat(STRATS.map(s => s.short)), scn.map((n,i) => ({c:[cap(n)].concat(STRATS.map(''', '''TB(["Scenario"].concat(BSTRATS.map(s => s.short)), scn.map((n,i) => ({c:[cap(n)].concat(BSTRATS.map(''')
open(p, "w", encoding="utf-8").write(s); print("ok", len(s))
