#!/usr/bin/env python3
"""Export Hybrid MINT Time Machine replays (schema 2, docs/timemachine/SCHEMA.md on claude/timemachine-hybrid).

Run after hybrid.py's logic (it re-runs it): python3 research/hybrid/engine/export_replay.py [variant]
-> docs/timemachine/replay_hybrid_<asset>.json (kind "simulation"). Development period only; genuine walk-forward
results of research/hybrid/engine/hybrid.py. Prices, Original MINT and buy-and-hold come from the published
replay_<asset>.json. Every inspect field uses data known at the entry date; outcome/learned only after exit.
"""
import os, sys, json, math, hashlib, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hybrid as Hy  # noqa: E402
import u3, sim  # noqa: E402  (paths set by hybrid)

DOCS = os.path.join(Hy.ROOT, "docs", "timemachine")
GROUPS = [  # (id, name, group, plain, prefixes)
    ("trend", "Trend", "quant", "1-month momentum, distance from the 1-year high, trend rule", ("q_trend", "q_mom_z", "q_below_high")),
    ("volatility", "Volatility", "quant", "range-based vs EWMA volatility", ("q_vol_ratio",)),
    ("positioning", "Positioning", "quant", "futures funding (BTC) or COT managed-money net (gold)", ("q_funding7", "q_cot_z")),
    ("order_flow", "Order flow", "quant", "taker buy/sell imbalance (BTC)", ("q_H2_",)),
    ("old_direction", "Earlier direction models", "quant", "DIR-1 walk-forward direction models (failed their own tests)", ("q_dir1_",)),
    ("events", "Scheduled events", "economic", "release in the next 7 days, announcement premium, release-hour variance", ("e_release7", "q_H3_", "q_H4_")),
    ("shocks", "Last macro shock", "economic", "class of the latest CPI/payroll/FOMC reaction (2-year yield x S&P)", ("e_shock_",)),
    ("cross_asset", "Cross-asset", "economic", "S&P 500 (BTC), real yields and dollar (gold), VIX", ("e_spx_3m", "e_ry_3m", "e_dxy_3m", "e_vix_z")),
    ("priced_in", "Already priced in", "economic", "share of the latest event's move already done", ("e_latency_",)),
    ("anticipation", "Anticipation", "economic", "pre-release surprise forecasts vs market expectations", ("e_anticipation_",)),
    ("crash_risk", "Crash risk", "risk", "crowding-based probability of a sharp fall", ("q_H1_",)),
    ("regime", "Regime sizing", "risk", "regime-conditioned size multiplier", ("q_H6_",)),
    ("interactions", "Interactions", "quant", "event x positioning, trend x VIX, shock x momentum", ("i_",)),
]


def group_of(name):
    for gid, _, _, _, pre in GROUPS:
        if name.startswith(pre):
            return gid
    return "interactions"


def build(asset, variant):
    out = Hy.run_asset(asset)
    C = Hy.CTX[asset]
    D, S, W, res, F = C["D"], C["S"], C["W"], C["res"], C["F"]
    src = json.load(open(os.path.join(DOCS, f"replay_{asset}.json")))
    sd = src["days"]
    dates = [d[0] for d in sd]
    ix = {d.isoformat(): i for i, d in enumerate(D.days)}
    j0 = ix[dates[0]]

    def eq(key):
        net = res[key]["net"]
        e = np.cumprod(1 + net[j0:])
        e = e / e[0]
        m = {D.days[j0 + k].isoformat(): v for k, v in enumerate(e)}
        last, outv = 1.0, []
        for d in dates:
            last = m.get(d, last)
            outv.append(round(10000 * float(last), 1))
        return outv

    prim, frz = variant, "HYBF"
    Sv = S.get(prim, S["HYB"])
    names = Sv["names"]
    gidx = {g[0]: [k for k, nm in enumerate(names) if group_of(nm) == g[0]] for g in GROUPS}
    present = [g for g in GROUPS if gidx[g[0]]]
    held = res[prim]["held"]
    qheld = res["QNT"]["held"]
    c_rt = 2 * (D.cfg["fee"] + D.cfg["slip"])
    sig5 = Sv["sig"]
    mu_r = Sv["mu_z"] * sig5
    px = D.px
    ev = u3.ewma_vol(D)
    regs = src.get("regimes") or ["Rising", "Falling", "Sideways", "Very volatile"]
    reg_of = {d[0]: d[5] for d in sd}
    days = [[d[0], d[1], 0, 0, d[4], d[5], 0.0] for d in sd]
    eqs = dict(original=[d[2] for d in sd], quant=eq("QNT"), hybrid=eq(prim), hybrid_frozen=eq(frz), buyhold=[d[4] for d in sd])
    if "INT" in res:
        eqs["intelligence"] = eq("INT")
    for k, d in enumerate(days):
        d[2], d[3] = eqs["hybrid"][k], eqs["hybrid_frozen"][k]
        i = ix.get(d[0])
        d[6] = round(float(held[i]), 2) if i is not None else 0.0

    def gw(wd):
        return {g[0]: round(float(sum(abs(wd.get(names[k], 0.0)) for k in gidx[g[0]])), 4) for g in present}

    fits = Sv["fits"]
    cps, weights, prev = [], [], None
    for k, f in enumerate(fits):
        w = gw(f["w"])
        cps.append(dict(id=f"c{k}", date=f["date"], kind="start" if k == 0 else "checkpoint", before=prev, proposed=w,
                        adopted=True, evidence=dict(n=f["n"], note=f"Refit on {f['n']} rows known by {f['date']}; ridge penalty {f['lam']}."),
                        summary=("Starting rules fitted on data before 2020." if k == 0 else
                                 "Scheduled refit adopted (the learning variant always adopts; it is judged against the frozen twin).")))
        weights.append(dict(date=f["date"], w=w))
        prev = w
    if prim == "HYBF" and cps:
        cps = cps[:1]
        weights = weights[:1]
    factors = [dict(id=g[0], name=g[1], group=g[2], plain=g[3]) for g in present]
    models = [dict(id="original", name="Original MINT", role="benchmark", plain="the published Time Machine learner"),
              dict(id="quant", name="Quant-only", role="benchmark", plain="trend rule with volatility sizing, no economic intelligence"),
              dict(id="hybrid", name="Hybrid MINT", role="primary", plain=W[prim][1]),
              dict(id="hybrid_frozen", name="Hybrid frozen", role="frozen", plain="the hybrid fitted once on pre-2020 data, never refitted"),
              dict(id="buyhold", name="Buy and hold", role="benchmark", plain="bought on day one and held")]
    if "intelligence" in eqs:
        models.append(dict(id="intelligence", name="Intelligence only", role="benchmark", plain="economic features only, same rules"))

    trades, abst, closed = [], [], []
    i_dates = [ix[d] for d in dates if d in ix]
    t, tid, ab_on = 1, 0, False
    while t < len(i_dates):
        i, ip = i_dates[t], i_dates[t - 1]
        if held[i] > 0 and held[ip] == 0:
            e_k = t
            x_k = t + 1
            while x_k < len(i_dates) and held[i_dates[x_k]] > 0:
                x_k += 1
            open_ = x_k >= len(i_dates)
            x_k = min(x_k, len(i_dates) - 1)
            e, x = i_dates[e_k], i_dates[x_k]
            tid += 1
            con = Sv["contrib"][e]
            contrib = {g[0]: round(float(sum(con[k] for k in gidx[g[0]])), 3) for g in present}
            tot = sum(abs(v) for v in contrib.values()) or 1.0
            gate_open = bool(abs(held[e] - qheld[e]) > 1e-9 or (qheld[e] == 0))
            net = float(np.prod(1 + res[prim]["net"][e:x]) - 1) * 100
            gross = float(np.prod(1 + res[prim]["gross"][e:x]) - 1) * 100
            cost = float(res[prim]["cost"][e:x + 1].sum() * 100)
            ret_px = (px[x] / px[e] - 1) * 100
            s5 = sig5[e] * 100 if np.isfinite(sig5[e]) else float("nan")
            m5 = mu_r[e] * 100 if np.isfinite(mu_r[e]) else 0.0
            lo_, hi_ = round(m5 - 1.645 * s5, 2), round(m5 + 1.645 * s5, 2)
            enet = round(m5 - c_rt * 100, 2)
            reg = reg_of.get(dates[e_k], 0)
            n_before = len([c for c in closed if c["exit_date"] <= dates[e_k]])
            sound = enet > 0 and n_before >= 10
            grade = "wrong" if net < lo_ else (("sound_good" if net >= 0 else "sound_unlucky") if sound else ("weak_lucky" if net >= 0 else "weak_poor"))
            prior = [c for c in closed if c["regime"] == reg and c["exit_date"] <= dates[x_k]]
            ev_n = len(prior) + 1
            won = sum(c["net_pct"] > 0 for c in prior) + (net > 0)
            avg = (sum(c["net_pct"] for c in prior) + net) / ev_n
            nxt = next((c["id"] for c in cps if c["date"] > dates[x_k]), None)
            ver = next((c["id"] for c in reversed(cps) if c["date"] <= dates[e_k]), cps[0]["id"] if cps else "c0")
            top = sorted(contrib, key=lambda g: -abs(contrib[g]))[:2]
            gname = {g[0]: g[1] for g in present}
            why = ("Trend rule's position; intelligence override not admitted (no proven out-of-sample skill at the time)."
                   if not gate_open or qheld[e] > 0 else
                   f"Intelligence entry: expected 5-day return {m5:+.2f}% cleared the {c_rt*100:.2f}% cost; largest inputs {gname[top[0]]} and {gname[top[1]]}.")
            avail = [["price " + asset, dates[e_k]], ["EWMA volatility", dates[e_k]], ["release calendar", dates[e_k]]] + \
                    [[nm, dates[e_k]] for nm in names[:0]]
            tr = dict(id=f"H{tid:03d}", side="long", entry_date=dates[e_k], entry_price=round(float(px[e]), 2),
                      size=round(float(held[e]), 2), score=round(float(2 * Sv["p_up"][e] - 1), 3) if np.isfinite(Sv["p_up"][e]) else 0.0,
                      regime=reg, contributions=contrib, expected_net_pct=enet, expected_range=[lo_, hi_],
                      evidence_n=n_before, cost_pct=round(cost, 3), vol_pct=round(float(ev[e] * 100), 1),
                      exit_date=dates[x_k], exit_price=round(float(px[x]), 2), net_pct=round(net, 2), gross_pct=round(gross, 2),
                      days_held=x_k - e_k, grade=grade,
                      evidence=dict(label=f"Hybrid longs in '{regs[reg]}' markets", n=ev_n, won=int(won), avg_net_pct=round(avg, 2)),
                      next_checkpoint=nxt,
                      inspect=dict(
                          situation=dict(headline=f"{regs[reg]} market, volatility {ev[e]*100:.0f}% a year.",
                                         items=[["Market type", regs[reg]], ["20-day EWMA volatility", f"{ev[e]*100:.0f}%/yr"],
                                                ["1-month trend", f"{(px[e]/px[max(0,e-30)]-1)*100:+.1f}%"],
                                                ["Scheduled release within 7 days", "yes" if F["e_release7"][1][e] > 0 else "no"],
                                                ["VIX vs its 1-year range (z)", f"{F['e_vix_z'][1][e]:+.2f}" if np.isfinite(F['e_vix_z'][1][e]) else "n/a"]]),
                          expectations=dict(p_up=round(float(Sv["p_up"][e]), 3) if np.isfinite(Sv["p_up"][e]) else 0.5,
                                            e_net_pct=enet, range=[lo_, hi_], horizon_days=Hy.H, scenarios=[],
                                            note="Historical replay: no scenario map (pre-release scenarios come from the anticipation engine, forward)."),
                          signals=[dict(name="Trend rule", value="long" if qheld[e] > 0 else "flat", reading="in" if qheld[e] > 0 else "out"),
                                   dict(name="Momentum z", value=f"{F['q_mom_z'][1][e]:+.2f}", reading="up" if F['q_mom_z'][1][e] > 0 else "down"),
                                   dict(name="Quant base position", value=f"{qheld[e]*100:.0f}%", reading="in" if qheld[e] > 0 else "out"),
                                   dict(name="Stack expected 5-day return", value=f"{m5:+.2f}%", reading="above cost" if m5 > c_rt * 100 else "below cost")],
                          components={g: dict(logit=contrib[g], size=0.0) for g in contrib},
                          decision=dict(action="enter long", reason=why, size=round(float(held[e]), 2),
                                        cost_expected_pct=round(c_rt * 100, 2), evidence_ok=bool(enet > 0), model_version=ver,
                                        inputs_hash=hashlib.sha1(json.dumps([dates[e_k], contrib]).encode()).hexdigest()[:12],
                                        available_inputs=avail),
                          outcome=dict(ret_pct=round(float(ret_px), 2), cost_actual_pct=round(cost, 3),
                                       counterfactual_best="long" if ret_px > c_rt * 100 else "stay out",
                                       note="Price %s %.1f%% while the trade was open." % ("rose" if ret_px >= 0 else "fell", abs(ret_px))),
                          learned=("The outcome agreed with the decision. One trade does not change the rules; the next scheduled refit uses all known outcomes."
                                   if ret_px > 0 else
                                   "The outcome favoured staying out. The decision is judged on what was known at entry; one trade does not change the rules.")))
            if open_:
                tr["open"] = True
                for k2 in ("exit_date", "exit_price", "net_pct", "gross_pct", "grade", "evidence", "next_checkpoint"):
                    tr.pop(k2, None)
                tr["inspect"].pop("outcome")
                tr["inspect"].pop("learned")
            else:
                closed.append(tr)
            trades.append(tr)
            ab_on = False
            t = x_k + 1
            continue
        if held[i] == 0 and qheld[i] > 0 and not ab_on:
            m5 = mu_r[i] * 100 if np.isfinite(mu_r[i]) else 0.0
            abst.append(dict(date=dates[t], reason="Trend said buy, but the admitted intelligence override expected a loss after costs.",
                             p_up=round(float(Sv["p_up"][i]), 3) if np.isfinite(Sv["p_up"][i]) else 0.5,
                             e_net_pct=round(m5 - c_rt * 100, 2), cost_pct=round(c_rt * 100, 2)))
            ab_on = True
        if qheld[i] == 0:
            ab_on = False
        t += 1

    met = out["metrics"]
    meta = dict(kind="simulation", schema=2, view="hybrid", asset=src["meta"]["asset"], instrument=src["meta"]["instrument"],
                generated=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), start=dates[0], end=dates[-1], capital=10000,
                notice="Genuine walk-forward simulation of Hybrid MINT (research/hybrid/engine, HYB-1), Jan 2020 - Jun 2025: "
                       "development data already studied by the project, so these are historical results, not proof. "
                       "Each decision uses only data known before it; costs and funding included. Holdout (Jul 2025 on) locked.",
                horizon_days=Hy.H, learning=W[prim][1] + "; compared with the frozen twin under gate G2.",
                primary="hybrid", summary={k: met[k] for k in (prim, frz, "QNT", "ORIG", "BH") if k in met})
    return dict(meta=meta, factors=factors, regimes=regs, days=days, models=models, equity=eqs, weights=weights,
                checkpoints=cps, trades=trades, abstentions=abst, missed=[])


def main():
    # learning variant shown as "Hybrid MINT": the G2-nominated one, or quarterly HYB when the frozen twin was nominated
    nom = json.load(open(os.path.join(Hy.OUT, "nomination.json"))) if os.path.exists(os.path.join(Hy.OUT, "nomination.json")) else {}
    for a in ("btc", "gold"):
        variant = sys.argv[1] if len(sys.argv) > 1 else (nom.get(a) if nom.get(a) not in (None, "HYBF", "CC") else "HYB")
        r = build(a, variant)
        r["meta"]["nominated"] = nom.get(a)
        p = os.path.join(DOCS, f"replay_hybrid_{a}.json")
        json.dump(r, open(p, "w"), separators=(",", ":"))
        print(a, p, len(r["trades"]), "trades", len(r["abstentions"]), "abstentions")


if __name__ == "__main__":
    main()
