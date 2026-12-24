/* Turns the FWD-V1 log (decisions.csv, daily.csv and its saved prices) into a $10,000 account view. Read-only.
   It never decides, trades or changes a record. Used by index.html and by research/best_forward/check_page.py. */
(function (root) {
"use strict";
const START = 10000, NEW = "version 1", OLD = "today's rules", CARRY = .75, UPKEEP = .01, H6 = 216e5, DAY = 864e5;
const COST = {btc: .0005 + .0003, gold: .0025 + .0007};       // buy-and-hold pays the same fee and slippage once
// Costs the test's own record leaves out (research/profit_audit, 24 Dec 2026). They feed the separate estimate only and never the recorded result.
const LEFT_OUT = {goldFee: .004, hedge: .0027, slip: .02};    // gold fund fee a year; opening and closing the hedged holding, share of the Bitcoin half; extra slippage per unit of daily volatility
const iso = t => new Date(t).toISOString().replace(".000Z", "Z");

function csv(text) {
  const rows = []; let row = [], cell = "", q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { cell += c; i++; } else q = false; } else cell += c; }
    else if (c === '"') q = true;
    else if (c === ",") { row.push(cell); cell = ""; }
    else if (c === "\n") { row.push(cell.replace(/\r$/, "")); rows.push(row); row = []; cell = ""; }
    else cell += c;
  }
  if (cell || row.length) { row.push(cell.replace(/\r$/, "")); rows.push(row); }
  const head = rows.shift() || [];
  return rows.filter(r => r.length === head.length).map(r => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}

function stats(values) {              // values: end-of-day account values; the start is $10,000
  let peak = START, dd = 0, prev = START; const r = [];
  for (const v of values) { peak = Math.max(peak, v); dd = Math.max(dd, 1 - v / peak); r.push(v / prev - 1); prev = v; }
  const n = r.length, m = r.reduce((a, b) => a + b, 0) / (n || 1), s = Math.sqrt(r.reduce((a, b) => a + (b - m) ** 2, 0) / (n || 1));
  return {value: prev, profit: prev - START, pct: 100 * (prev / START - 1), dd: 100 * dd, sharpe: s > 1e-12 ? m / s * Math.sqrt(365) : null, days: n};
}

const share = book => book === "gold" ? .5 : .125;            // four Bitcoin books of one eighth each, one gold book of half
function newest(D, model, book, before) {                      // newest decision strictly before a time
  let o = null; for (const r of D) if (r.model === model && r.book === book && Date.parse(r.decision_utc) < before) o = r; return o;
}

function build(decisions, daily, config, btc, gold) {
  const first = Date.parse(config.first_slot), days = [], S = {best: START, est: START, old: START, bills: START}, missing = {fee: 0, resets: 0, hedge: 0}, series = [];
  const parts = {price: 0, costs: 0, funding: 0, upkeep: 0, interest: 0}, valueBefore = {};
  const b0 = btc[iso(first)], goldDays = Object.keys(gold).sort(), g0day = goldDays.find(d => d >= config.start);
  const N = decisions.filter(r => r.model === NEW);
  for (const d of daily) {
    const t0 = Date.parse(d.day + "T00:00:00Z"), v = S.best, cash = +d.cash; valueBefore[d.day] = v;
    // income inside the day's result, worked out the same way live.py does
    const m = /funding (-?[\d.]+) bp/.exec(d.note), fund = m ? +m[1] / 1e4 : 0; let funding = 0, upkeep = 0;
    for (const h of ["00", "06", "12", "18"]) for (let i = 0; i < 4; i++) {
      const s = t0 + i * H6; if (s < first) continue;
      const o = newest(N, NEW, "btc " + h, s + 1), w = o ? +o.held_weight : 0; funding += -(w - CARRY) * fund / 16; upkeep += UPKEEP / 365 / 16;
    }
    const g = newest(N, NEW, "gold", t0 + DAY), interest = .5 * (1 - (g ? +g.held_weight : 0)) * cash, costs = +d.cost_actual, all = +d.candidate;
    const add = {funding: .5 * funding, upkeep: -.5 * upkeep, interest, costs: -costs}; add.price = all - add.funding - add.upkeep - add.interest - add.costs;
    for (const k in add) parts[k] += v * add[k];
    // the record resets every position to its target share each day for free; here each reset pays the usual fee and slippage
    let resets = 0;
    for (const r of N) {
      const t = Date.parse(r.decision_utc); if (t < t0 || t >= t0 + DAY || r.reason === "no new session") continue;
      const o = newest(N, NEW, r.book, t); if (!o || !+o.held_weight) continue;
      const k = r.book === "gold" ? "gold" : "btc", move = +r.price / +o.price - 1;
      resets += share(r.book) * +o.held_weight * Math.abs(move - all) * (COST[k] + LEFT_OUT.slip * +r.volatility);
    }
    const lost = {fee: .5 * (g ? +g.held_weight : 0) * LEFT_OUT.goldFee / 365, resets, hedge: series.length ? 0 : .5 * LEFT_OUT.hedge};
    for (const k in lost) missing[k] -= S.est * lost[k];
    S.est *= 1 + all - lost.fee - lost.resets - lost.hedge;
    S.best *= 1 + all; S.old *= 1 + +d.champion; S.bills *= 1 + cash;
    const bEnd = btc[iso(t0 + DAY)], gd = goldDays.filter(x => x <= d.day).pop();
    const hb = b0 && bEnd ? (1 - COST.btc) * bEnd / b0 : null, hg = g0day && gd >= g0day ? (1 - COST.gold) * gold[gd] / gold[g0day] : 1;
    series.push({day: d.day, t: t0 + DAY, best: S.best, est: S.est, old: S.old, bills: S.bills, half: hb == null ? null : START * (.5 * hb + .5 * hg), btc: hb == null ? null : START * hb});
  }
  const col = k => stats(series.map(p => p[k]).filter(v => v != null));
  const last = Object.fromEntries(["btc 00", "btc 06", "btc 12", "btc 18", "gold"].map(b => [b, newest(N, NEW, b, Infinity)]));
  const w = b => last[b] ? +last[b].held_weight : 0, hold = {btc: (w("btc 00") + w("btc 06") + w("btc 12") + w("btc 18")) / 8, gold: w("gold") / 2};
  const log = N.map((r, i) => {
    let prev = null; for (let j = i - 1; j >= 0; j--) if (N[j].book === r.book) { prev = N[j]; break; }
    const before = prev ? +prev.held_weight : 0, after = +r.held_weight, day = r.decision_utc.slice(0, 10), v = valueBefore[day] ?? S.best;
    return {r, before, after, trade: r.action !== "none", dollars: Math.abs(after - before) * share(r.book) * v, cost: +r.cost_actual * share(r.book) * v, book: share(r.book) * v, why: why(r, before, after)};
  });
  const bad = decisions.filter(r => r.rules_hash !== config.rules_hash).length;
  const newestT = decisions.length ? Date.parse(decisions[decisions.length - 1].decision_utc) : null;
  return {series, parts, missing, log, hold, last, bad, newest: newestT, results: {best: col("best"), est: col("est"), old: col("old"), bills: col("bills"), half: col("half"), btc: col("btc")}};
}

function addOther(M, config, points, ids) {   // the site's other forward tests, rebased to $10,000 at this test's start
  const at = (t, k) => { let v = null; for (const p of points) { if (Date.parse(p.t) > t) break; if (p[k] != null) v = p[k]; } return v; };
  const first = Date.parse(config.first_slot), newest = points.length ? Date.parse(points[points.length - 1].t) : 0;
  for (const k of ids) {
    const base = at(first, k); if (!base) continue;
    for (const p of M.series) p[k] = p.t <= newest + 72e5 ? START * at(p.t, k) / base : null;   // null: that test's record has not reached the day
    M.results[k] = stats(M.series.map(p => p[k]).filter(v => v != null));
  }
}

function why(r, before, after) {
  const gold = r.book === "gold", on = r.signal === "1", p = x => Math.round(100 * x) + "%", vol = p(+r.volatility * Math.sqrt(gold ? 252 : 365));
  if (r.reason === "no new session") return "The gold market has not closed since the last decision, so nothing changes.";
  const trend = gold ? (on ? "Gold's 50-day average is above its 200-day average, so the trend is up." : "Gold's 50-day average is below its 200-day average, so there is no uptrend.")
                     : (on ? "Bitcoin is above its price 30 days ago, so the trend is up." : "Bitcoin is below its price 30 days ago, so there is no uptrend.");
  if (!on) return trend + (before > 0 ? " MINT sells and moves this part to cash." : " This part stays in cash.");
  const target = +r.target_weight, brake = +r.book_equity < .85 * +r.book_peak ? " The size is halved because this part is more than 15% below its peak." : "", size = ` Yearly price swings are about ${vol}, so the right size is ${p(target)} of this part.${brake}`;
  if (after === before) return trend + size + ` It already holds ${p(before)}, close enough that a trade isn't worth its cost.`;
  return trend + size + (before === 0 ? " MINT buys." : after > before ? ` It held ${p(before)}, so MINT buys more.` : ` It held ${p(before)}, so MINT sells some.`);
}

const api = {START, csv, stats, build, addOther, why};
if (typeof module !== "undefined") module.exports = api; else root.BestCalc = api;
})(this);
