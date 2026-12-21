#!/usr/bin/env python3
"""Build MOCK hybrid replay files for the Time Machine viewer (docs/timemachine/sample_hybrid_*.json, schema 2).

MOCK ONLY. Purpose: let the five-model comparison and the hybrid trade inspector be designed and tested before the
real Hybrid MINT replays (research/hybrid, PLAN_3DAY day 3) exist. Nothing here is a MINT result.

What is genuine and what is invented:
  * Prices, the "Original MINT" line (published Time Machine learner) and buy-and-hold are copied from the genuine
    replays docs/timemachine/replay_<asset>.json (development period only, Jan 2020 – Jun 2025; holdout untouched).
  * "Quant-only", "Hybrid" and "Hybrid frozen" come from deliberately simple placeholder rules. The "economic"
    components are seeded random series with no information in them, so any edge they appear to show is luck.
  * Every value at date t uses only data up to t (no look-ahead), so the viewer's no-future rules are exercised
    honestly. Learning checkpoints compare proposals on the previous 6 months only.
Usage: python3 research/timemachine/make_hybrid_mock.py   (then check_replay.py on the outputs)
"""
import json, math, hashlib, datetime as dt
from pathlib import Path
import numpy as np

DOCS = Path(__file__).resolve().parents[2] / "docs" / "timemachine"
H = 10  # holding horizon (sessions) for expected-move maths
CFG = {
    "btc": dict(ann=365, m1=30, ma=(None, None), tv=0.40, cost=0.10, seed=11, step=91),
    "gold": dict(ann=252, m1=21, ma=(50, 200), tv=0.12, cost=0.05, seed=12, step=63),
}
COMPONENTS = [
    dict(id="anticipation", name="Anticipation", group="economic", plain="expected surprise in upcoming releases (MOCK: random)"),
    dict(id="surprise", name="Release surprise", group="economic", plain="latest release vs expectations (MOCK: random)"),
    dict(id="priced_in", name="Already priced in", group="economic", plain="how much of the news the price already shows (MOCK: random)"),
    dict(id="trend", name="Trend", group="quant", plain="1-month price trend (placeholder rule on real prices)"),
    dict(id="calm", name="Calm market", group="quant", plain="volatility below its 1-year average (real prices)"),
    dict(id="positioning", name="Positioning", group="quant", plain="crowding in futures (MOCK: random)"),
    dict(id="crash_risk", name="Crash risk", group="risk", plain="chance of a sharp fall (MOCK: random)"),
]
CIDS = [c["id"] for c in COMPONENTS]
W0 = dict(anticipation=0.15, surprise=0.10, priced_in=-0.05, trend=0.9, calm=0.25, positioning=-0.1, crash_risk=-0.2)
MODELS = [
    dict(id="original", name="Original MINT", role="benchmark", plain="the published Time Machine learner (genuine replay)"),
    dict(id="quant", name="Quant-only", role="benchmark", plain="trend rule with volatility sizing, no economic intelligence (MOCK placeholder)"),
    dict(id="hybrid", name="Hybrid MINT", role="primary", plain="economic + quantitative + risk components, learning at checkpoints (MOCK)"),
    dict(id="hybrid_frozen", name="Hybrid frozen", role="frozen", plain="the same hybrid with its starting rules, never learns (MOCK)"),
    dict(id="buyhold", name="Buy and hold", role="benchmark", plain="bought on day one and held (genuine replay)"),
]


def ar1(rng, n, phi=0.97):
    x = np.zeros(n); e = rng.normal(0, math.sqrt(1 - phi * phi), n)
    for i in range(1, n): x[i] = phi * x[i - 1] + e[i]
    return np.clip(x, -2.5, 2.5) / 2.5


def sig(z): return 1 / (1 + math.exp(-z))


def run(w_path, X, vol, regime_ok, cost, tv, lo=0, hi=None):
    """Positions decided at close t (data <= t) earn the return of t+1. w_path[t] = weights in use at t."""
    n = len(vol); hi = n if hi is None else hi
    pos = np.zeros(n); p = np.full(n, .5); en = np.zeros(n); er = np.zeros(n)
    for t in range(lo, hi):
        if not regime_ok[t]: continue
        w = w_path[t]; z = sum(w[k] * X[k][t] for k in CIDS)
        p[t] = sig(1.6 * z)
        er[t] = vol[t] * math.sqrt(H / 252) * 100 * 0.8
        en[t] = (2 * p[t] - 1) * er[t] - 2 * cost
        if p[t] > 0.5 and en[t] > 0:
            pos[t] = min(1.0, tv / max(vol[t], 1e-6)) * min(1.0, (p[t] - 0.5) * 5)
        elif t > lo and pos[t - 1] > 0 and p[t] > 0.5 and en[t - 1] > 0:
            pos[t] = pos[t - 1]  # exit only after 2 days of non-positive expected edge or a direction flip
    return pos, p, en, er


def equity(pos, r, cost, lo=0, hi=None):
    n = len(r); hi = n if hi is None else hi
    eq = np.ones(n); gross = np.ones(n); c = np.zeros(n)
    for t in range(max(lo, 1), hi):
        c[t] = abs(pos[t - 1] - (pos[t - 2] if t >= 2 else 0)) * cost / 100
        g = 1 + pos[t - 1] * r[t]
        gross[t] = gross[t - 1] * g; eq[t] = eq[t - 1] * g * (1 - c[t])
    if lo > 0: eq[:lo] = 1; gross[:lo] = 1
    return eq, gross, c


def build(a, cf):
    src = json.load(open(DOCS / f"replay_{a}.json"))
    days = src["days"]; n = len(days)
    dates = [d[0] for d in days]; px = np.array([d[1] for d in days]); reg = [d[5] for d in days]
    r = np.zeros(n); r[1:] = px[1:] / px[:-1] - 1
    lr = np.zeros(n); lr[1:] = np.log(px[1:] / px[:-1])
    vol = np.array([np.std(lr[max(1, t - 29):t + 1]) * math.sqrt(cf["ann"]) if t >= 5 else .5 for t in range(n)])
    vol = np.maximum(vol, 0.03)
    m1 = cf["m1"]
    trend = np.array([np.tanh((px[t] / px[t - m1] - 1) / (vol[t] * math.sqrt(m1 / cf["ann"]))) if t >= m1 else 0 for t in range(n)])
    vy = np.array([np.mean(vol[max(0, t - 251):t + 1]) for t in range(n)])
    calm = np.where(vol < vy, 1.0, -1.0)
    rng = np.random.default_rng(cf["seed"])
    X = dict(anticipation=ar1(rng, n), surprise=ar1(rng, n, .8), priced_in=ar1(rng, n), trend=trend, calm=calm,
             positioning=ar1(rng, n), crash_risk=np.abs(ar1(rng, n)))
    ok = np.array([t >= m1 for t in range(n)])
    cost = cf["cost"]

    # quant-only placeholder: long-flat trend rule with volatility sizing
    if cf["ma"][0]:
        f, s = cf["ma"]
        qbase = np.array([1.0 if t >= s and px[t - f + 1:t + 1].mean() > px[t - s + 1:t + 1].mean() else 0 for t in range(n)])
    else:
        qbase = np.array([1.0 if t >= m1 and px[t] > px[t - m1] else 0 for t in range(n)])
    qpos = qbase * np.minimum(1.0, cf["tv"] / vol)
    qeq, _, _ = equity(qpos, r, cost)

    # learning: quarterly checkpoints, proposal judged on the previous 6 months only (data already known)
    cps = [dict(id="c0", date=dates[m1], kind="start", before=None, proposed=dict(W0), adopted=True,
                evidence=dict(n=0, note="Starting rules (mock). The frozen twin keeps these forever."),
                summary="Starting rules: trend and calm market carry most weight; economic components small.")]
    w_cur = dict(W0); w_path = [dict(W0)] * n; weights = [dict(date=dates[0], w=dict(W0))]
    t = m1 + cf["step"]; k = 1; rng2 = np.random.default_rng(cf["seed"] + 100)
    while t < n:
        lo = max(m1, t - 126)
        prop = {c: round(w_cur[c] + float(rng2.normal(0, .12)), 3) for c in CIDS}
        def score(w):
            wp = [w] * n
            pos, *_ = run(wp, X, vol, ok, cost, cf["tv"], lo, t)
            eq, _, _ = equity(pos, r, cost, lo, t)
            return (eq[t - 1] / eq[lo] - 1) * 100
        gc, gp = score(w_cur), score(prop)
        gain = round(float(gp - gc), 2); adopt = bool(gain >= 1.0)
        cps.append(dict(id=f"c{k}", date=dates[t], kind="checkpoint", before=dict(w_cur), proposed=prop, adopted=adopt,
                        evidence=dict(n=t - lo, test_gain_pct=gain, threshold_pct=1.0,
                                      note="Mock: proposal vs current rules on the previous 6 months, costs included."),
                        summary=("Adopted: the proposal beat the current rules by %.2f%% on the last 6 months." % gain) if adopt
                        else ("Kept: the proposal did not clear the 1%% bar (%+.2f%%)." % gain)))
        if adopt:
            w_cur = dict(prop); weights.append(dict(date=dates[t], w=dict(prop)))
        for j in range(t, n): w_path[j] = w_cur
        t += cf["step"]; k += 1

    hpos, hp, hen, her = run(w_path, X, vol, ok, cost, cf["tv"])
    heq, hgross, hcost = equity(hpos, r, cost)
    fpos, *_ = run([W0] * n, X, vol, ok, cost, cf["tv"])
    feq, _, _ = equity(fpos, r, cost)

    cap = 10000.0
    out_days = []
    for t in range(n):
        out_days.append([dates[t], round(float(px[t]), 2), round(cap * heq[t], 1), round(cap * feq[t], 1),
                         days[t][4], reg[t], round(float(hpos[t]), 2)])
    eqs = dict(original=[d[2] for d in days], quant=[round(cap * v, 1) for v in qeq],
               hybrid=[d[2] for d in out_days], hybrid_frozen=[d[3] for d in out_days], buyhold=[d[4] for d in days])

    # trades and abstentions from the hybrid's position path
    REG = src.get("regimes") or ["Rising", "Falling", "Sideways", "Very volatile"]
    trades, abst, closed = [], [], []
    t = 1; tid = 0; ab_on = False
    while t < n:
        if hpos[t] > 0 and hpos[t - 1] == 0:
            e = t; x = e + 1
            while x < n and hpos[x] > 0: x += 1
            open_ = x >= n; x = min(x, n - 1)
            tid += 1; w = w_path[e]
            contrib = {c: round(w[c] * float(X[c][e]), 3) for c in CIDS}
            size_m = {c: round(0.5 * contrib[c] / max(1e-6, sum(abs(v) for v in contrib.values())), 3) for c in CIDS}
            lo_, hi_ = round(-1.3 * her[e], 2), round(1.3 * her[e], 2)
            net = (heq[x] / heq[e] - 1) * 100; gross = (hgross[x] / hgross[e] - 1) * 100
            prior = [c for c in closed if c["regime"] == reg[e] and c["exit_date"] <= dates[x]]
            sound = hen[e] > 0 and len([c for c in closed if c["exit_date"] <= dates[e]]) >= 10 and abs(hp[e] - .5) * 2 >= 0.2
            grade = "wrong" if net < lo_ else ("sound_good" if net >= 0 else "sound_unlucky") if sound else ("weak_lucky" if net >= 0 else "weak_poor")
            nxt = next((c["id"] for c in cps if c["date"] > dates[x]), None)
            ev_n = len(prior) + 1; won = sum(c["net_pct"] > 0 for c in prior) + (net > 0)
            avg = (sum(c["net_pct"] for c in prior) + net) / ev_n
            top = (sorted([c for c in CIDS if contrib[c] > 0], key=lambda c: -contrib[c]) + CIDS)[:2]
            cp_next = next((c for c in cps if c["id"] == nxt), None)
            ret_px = (px[x] / px[e] - 1) * 100
            inputs = [["prices " + a, dates[e]], ["volatility 30d", dates[e]], ["release calendar (mock)", dates[e]], ["positioning (mock)", dates[max(0, e - 1)]]]
            tr = dict(id=f"H{tid:03d}", side="long", entry_date=dates[e], entry_price=round(float(px[e]), 2),
                      size=round(float(hpos[e]), 2), score=round(float(2 * hp[e] - 1), 3), regime=reg[e],
                      contributions=contrib, expected_net_pct=round(float(hen[e]), 2), expected_range=[lo_, hi_],
                      evidence_n=len([c for c in closed if c["exit_date"] <= dates[e]]), cost_pct=round(float(hcost[e:x + 1].sum() * 100), 3),
                      vol_pct=round(float(vol[e] * 100), 1),
                      exit_date=dates[x], exit_price=round(float(px[x]), 2), net_pct=round(net, 2), gross_pct=round(gross, 2),
                      days_held=x - e, grade=grade,
                      evidence=dict(label=f"Hybrid longs in '{REG[reg[e]]}' markets", n=ev_n, won=int(won), avg_net_pct=round(avg, 2)),
                      next_checkpoint=nxt,
                      inspect=dict(
                          situation=dict(headline=f"{REG[reg[e]]} market, volatility {vol[e]*100:.0f}% a year (mock economic context).",
                                         items=[["Market type", REG[reg[e]]], ["30-day volatility", f"{vol[e]*100:.0f}%/yr"],
                                                ["1-month trend", f"{(px[e]/px[e-m1]-1)*100:+.1f}%"],
                                                ["Next big release", "mock: CPI in %d days" % (3 + e % 9)],
                                                ["Market expects", "mock: consensus +0.3% m/m"]]),
                          expectations=dict(p_up=round(float(hp[e]), 3), e_net_pct=round(float(hen[e]), 2), range=[lo_, hi_],
                                            horizon_days=H,
                                            scenarios=[dict(name="Release hotter than expected", prob=0.3, move_pct=round(-0.6 * her[e], 2)),
                                                       dict(name="In line", prob=0.5, move_pct=round(0.2 * her[e], 2)),
                                                       dict(name="Cooler than expected", prob=0.2, move_pct=round(0.7 * her[e], 2))],
                                            note="Mock scenario map: shows the layout only."),
                          signals=[dict(name="1-month trend", value=f"{trend[e]:+.2f}", reading="up" if trend[e] > 0 else "down"),
                                   dict(name="Volatility vs 1-year average", value=f"{vol[e]/vy[e]:.2f}x", reading="calm" if calm[e] > 0 else "stormy"),
                                   dict(name="Quant base position", value=f"{qpos[e]*100:.0f}%", reading="in" if qpos[e] > 0 else "out"),
                                   dict(name="Positioning (mock)", value=f"{X['positioning'][e]:+.2f}", reading="crowded long" if X['positioning'][e] > .3 else "neutral")],
                          components={c: dict(logit=contrib[c], size=size_m[c]) for c in CIDS},
                          decision=dict(action="enter long", reason=f"Mainly {COMPONENTS[CIDS.index(top[0])]['name'].lower()} and {COMPONENTS[CIDS.index(top[1])]['name'].lower()}; expected profit after costs was positive.",
                                        size=round(float(hpos[e]), 2), cost_expected_pct=round(2 * cost, 2), evidence_ok=bool(hen[e] > 0),
                                        model_version=next(c["id"] for c in reversed(cps) if c["date"] <= dates[e] and (c["adopted"])),
                                        inputs_hash=hashlib.sha1(json.dumps([dates[e], contrib]).encode()).hexdigest()[:12],
                                        available_inputs=inputs),
                          outcome=dict(ret_pct=round(float(ret_px), 2), cost_actual_pct=round(float(hcost[e:x + 1].sum() * 100), 3),
                                       counterfactual_best="long" if ret_px > 2 * cost else "stay out",
                                       note="Price %s %.1f%% while the trade was open." % ("rose" if ret_px >= 0 else "fell", abs(ret_px))),
                          learned=("Mock lesson: the call agreed with what the outcome favoured. One trade does not change the rules."
                                   if (ret_px > 0) else
                                   "Mock lesson: the outcome favoured staying out. The decision is still judged on what was known at entry; one trade does not change the rules."),
                      ))
            if open_:
                tr["open"] = True
                for k2 in ("exit_date", "exit_price", "net_pct", "gross_pct", "grade", "evidence", "next_checkpoint"): tr.pop(k2, None)
                tr["inspect"].pop("outcome"); tr["inspect"].pop("learned")
            else:
                closed.append(tr)
            trades.append(tr); ab_on = False; t = x + 1; continue
        if ok[t] and hpos[t] == 0 and qpos[t] > 0 and not ab_on:
            abst.append(dict(date=dates[t], reason="Trend said buy, but expected profit after costs was too small." if hp[t] > 0.5
                             else "Trend said buy, but the combined evidence leaned the other way.",
                             p_up=round(float(hp[t]), 3), e_net_pct=round(float(hen[t]), 2), cost_pct=round(2 * cost, 2)))
            ab_on = True
        if qpos[t] == 0: ab_on = False
        t += 1

    meta = dict(kind="sample", schema=2, view="hybrid", asset=src["meta"]["asset"], instrument=src["meta"]["instrument"],
                generated=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), start=dates[0], end=dates[-1], capital=10000,
                notice="Mock data for designing the Hybrid comparison. Prices, Original MINT and buy-and-hold are genuine; "
                       "Quant-only and both Hybrid lines come from placeholder rules with random 'economic' inputs. "
                       "Not a MINT result. The real Hybrid replays replace this when ready.",
                horizon_days=H, learning="Mock: quarterly checkpoints; adopted only if better by >= 1% on the previous 6 months.",
                primary="hybrid")
    return dict(meta=meta, factors=COMPONENTS, regimes=REG, days=out_days, models=MODELS, equity=eqs,
                weights=weights, checkpoints=cps, trades=trades, abstentions=abst, missed=[])


if __name__ == "__main__":
    for a, cf in CFG.items():
        d = build(a, cf)
        p = DOCS / f"sample_hybrid_{a}.json"
        p.write_text(json.dumps(d, separators=(",", ":")))
        print(p.name, len(d["days"]), "days", len(d["trades"]), "trades", len(d["abstentions"]), "abstentions",
              sum(c["adopted"] for c in d["checkpoints"][1:]), "/", len(d["checkpoints"]) - 1, "adopted",
              {k: round(v[-1]) for k, v in d["equity"].items()})
