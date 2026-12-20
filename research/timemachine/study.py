#!/usr/bin/env python3
"""MINT Time Machine - development-period study (factors, learners, carry). DEV DATA ONLY (2020-01..2025-06).

Question: does self-learning add value beyond simply being exposed to rising markets?
Main metric: ALPHA = intercept of daily net strategy returns regressed on the asset's own
buy-and-hold net returns (beta-matched benchmark), annualised, with a 90% block-bootstrap CI
(20-day blocks, 2000 reps). Alpha > 0 means value beyond market exposure. Every comparison
"A vs B" is the alpha of the daily difference A - B, so drift common to both cancels.

Everything here is pre-registered in the docstrings below (signs, parameters) and was not tuned.
Run: python3 research/timemachine/study.py  -> study.json + STUDY.md
"""
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sim, engine

RNG = np.random.default_rng(11)
REPS, BLOCK = 2000, 20

# Pre-registered factor signs (economic prior, set before testing). Weight added: 0.2, core scaled to 0.8.
FACTOR_TESTS = {
    "btc": {"calm": +1, "vix_calm": +1, "equities_3m": +1},
    "gold": {"calm": +1, "vix_calm": -1, "dollar_3m": -1, "real_yield_3m": -1, "cot_crowding": -1},
}


def window(D):
    i0 = next(i for i, d in enumerate(D.days) if d >= sim.DEV[0])
    i1 = max(i for i in range(len(D.days)) if D.days[i] <= sim.DEV[1] and not np.isnan(D.ret_exec[i]))
    return i0, i1 + 1


def ols_alpha(y, x):
    X = np.column_stack([np.ones(len(x)), x])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return b[0] * 365, b[1]


def alpha_ci(y, x):
    a, b = ols_alpha(y, x)
    n, nb = len(y), len(y) // BLOCK
    starts = RNG.integers(0, n - BLOCK, size=(REPS, nb))
    out = np.empty(REPS)
    for r in range(REPS):
        ix = (starts[r][:, None] + np.arange(BLOCK)).ravel()
        out[r] = ols_alpha(y[ix], x[ix])[0]
    lo, hi = np.percentile(out, [5, 95])
    p = 2 * min((out <= 0).mean(), (out >= 0).mean())
    return dict(alpha_pct=round(a * 100, 2), ci90=[round(lo * 100, 2), round(hi * 100, 2)], beta=round(b, 2), p=round(float(p), 3))


def describe(D, res, bh, label):
    i0, i1 = window(D)
    m = sim.metrics(D, res)
    y, x = res["net"][i0:i1], bh["net"][i0:i1]
    a = alpha_ci(y, x)
    return dict(label=label, total_pct=m["total_pct"], sharpe=m["sharpe"], maxdd_pct=m["maxdd_pct"], exposure=m["exposure"],
                cost_pct_yr=m["cost_pct_yr"], funding_pct_yr=m["funding_pct_yr"], **a)


def diff(D, ra, rb, bh, label):
    i0, i1 = window(D)
    a = alpha_ci(ra["net"][i0:i1] - rb["net"][i0:i1], bh["net"][i0:i1])
    by = {}
    for y in range(2020, 2026):
        ix = [i for i in range(i0, i1) if D.days[i].year == y]
        by[y] = round(float((ra["net"][ix] - rb["net"][ix]).sum() * 100), 1)
    return dict(label=label, **a, by_year_pct=by)


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0] * len(ps), 0
    for r, i in enumerate(order):
        run = max(run, min(1, ps[i] * (len(ps) - r)))
        adj[i] = round(run, 3)
    return adj


# ---------------------------------------------------------------- learners beyond the engine
def rls_learner(asset, D, allow_short=True, lam=0.998, delta=10.0):
    """Online ridge (recursive least squares) with forgetting factor lam, started at the prior.
    Labels are added on the day they become known (no look-ahead). Weights = normalised coefficients."""
    ids, spec, Fm, vol = engine.factor_matrix(D)
    prior = np.array([s[3] for s in spec], float)
    y, _, known = engine.labels(D, vol)
    n, k = Fm.shape
    X = np.nan_to_num(Fm)
    theta, P = prior * 0.1, np.eye(k) / delta * 10
    by_known = {}
    for j in range(n):
        if known[j] < n and not np.isnan(y[j]):
            by_known.setdefault(int(known[j]), []).append(j)
    W = np.tile(prior, (n, 1))
    for d in range(n):
        for j in by_known.get(d, []):
            x = X[j]
            g = P @ x / (lam + x @ P @ x)
            theta = theta + g * (y[j] - x @ theta)
            P = (P - np.outer(g, x @ P)) / lam
        t = np.abs(theta).sum()
        if t > 0:
            W[d] = theta / t
    return sim.run(D, engine.positions(D, Fm, W, vol, allow_short)[1], "RLS online learner", band=0.1), W, ids


def sleeves(D):
    b = sim.benchmarks(D)
    ids, spec, Fm, vol = engine.factor_matrix(D)
    prior = np.array([s[3] for s in spec], float)
    fro = engine.positions(D, Fm, np.tile(prior, (len(D.px), 1)), vol)[1]
    arms = {"Trend core (frozen)": fro,
            "MA 50/200 long-flat": b["MA 50/200 long-flat"]["held"],
            "Vol-targeted hold": b["Vol-targeted buy and hold"]["held"],
            "TSMOM 12m long-flat": b["TSMOM 12m long-flat, vol-targeted"]["held"],
            "Cash": np.zeros(len(D.px))}
    return arms


def hedge_bandit(D, arms, eta=10.0, lookback=90):
    """Hedge / exponential weights over fixed sleeves. Weight of an arm ~ exp(eta * its realised net return over the
    last `lookback` days); only returns already realised at the decision are used. Pre-registered eta=10, lookback=90."""
    names = list(arms)
    nets = np.array([sim.run(D, arms[a], band=0.0)["net"] for a in names])  # per-arm daily net (standalone)
    n, L = len(D.px), D.cfg["lag"]
    expo = np.zeros(n)
    wts = np.zeros((n, len(names)))
    for d in range(n):
        hi = d - 1 - L  # last day whose return is realised before decision d
        lo = max(0, hi - lookback)
        if hi <= lo:
            w = np.ones(len(names)) / len(names)
        else:
            sc = nets[:, lo:hi].sum(axis=1)
            w = np.exp(eta * (sc - sc.max()))
            w /= w.sum()
        wts[d] = w
        expo[d] = sum(w[a] * arms[names[a]][d] for a in range(len(names)))
    return sim.run(D, expo, "Bandit over sleeves", band=0.1), wts, names


def carry_btc(D, hurdle=0.05, cap_eff=1.25, leg_cost=0.0028, basis=False):
    """Long spot / short perp. In the trade when the trailing 7-day average funding (annualised, known) > 5%;
    out when it drops below 0. Earns funding / 1.25 (spot fully paid + 25% perp margin). Each switch costs
    0.28% of notional (spot taker 0.20% + perp 0.05% + slippage 0.03%), divided by 1.25. Basis P&L ignored.
    Pre-registered; evaluated only where real funding (Binance proxy) exists: 2021-05-01 onward."""
    f = D.funding_daily
    n = len(f)
    start = next(i for i, d in enumerate(D.days) if str(d) >= "2021-05-01")
    inpos, net, held = 0, np.zeros(n), np.zeros(n)
    for d in range(start, n):
        tr = f[max(start, d - 7):d].mean() * 365 if d > start else 0.0
        new = 1 if (tr > hurdle or (inpos and tr > 0)) else 0
        cost = leg_cost / cap_eff if new != inpos else 0.0
        inpos = new
        held[d] = inpos
        net[d] = (inpos * f[d] / cap_eff) - cost
    i1 = max(i for i in range(n) if D.days[i] <= sim.DEV[1])
    if basis:
        # Basis P&L of short perp / long spot from Kraken daily closes (perp vs spot index), where both exist (2022-03+).
        # Known at d: the close stamped d-1; the position held over day d earns -(basis change) / cap_eff.
        import pit
        bp = {r["t"][:10]: r["close"] for r in pit.series("k_btc_perp_1d")}
        bi = {r["t"][:10]: r["close"] for r in pit.series("k_btc_index_1d")}
        bs = {k: bp[k] / bi[k] - 1 for k in bp if k in bi and bi[k]}
        first = None
        for d in range(start, i1 + 1):
            k0, k1 = str(D.days[d - 1]), str(D.days[d])
            if k0 in bs and k1 in bs:
                first = first or d
                net[d] -= held[d] * (bs[k1] - bs[k0]) / cap_eff
        start = first
    r = net[start:i1 + 1]
    eq = np.cumprod(1 + r)
    yrs = len(r) / 365
    sd = r.std() * math.sqrt(365)
    return dict(label="BTC carry (long spot / short perp)" + (", with basis P&L" if basis else ""), start=str(D.days[start]), end=str(D.days[i1]),
                total_pct=round((eq[-1] - 1) * 100, 1), cagr_pct=round((eq[-1] ** (1 / yrs) - 1) * 100, 1),
                sharpe=round(r.mean() * 365 / sd, 2), maxdd_pct=round(float((eq / np.maximum.accumulate(eq) - 1).min()) * 100, 2),
                time_in_trade=round(float(held[start:i1 + 1].mean()), 2), switches=int(np.abs(np.diff(held[start:i1 + 1])).sum()),
                note="Funding = Binance 8h proxy (third-party mirror). " + ("Basis P&L from Kraken perp vs index closes." if basis else "Basis not modelled.") + " Exchange/counterparty risk not modelled."), net


def main():
    out = {}
    for asset in ("btc", "gold"):
        D = sim.Data(asset)
        bh = sim.run(D, np.ones(len(D.px)), "Buy and hold")
        rows, comps = [], []
        for lab, res in sim.benchmarks(D).items():
            if lab != "Exposure-matched hold":
                rows.append(describe(D, res, bh, lab))
        V = {}
        for key, kw in {"learn": {}, "learn_nodrift": {"drop": ("long_bias",)}, "learn_lf": {"allow_short": False},
                        "learn_lf_nodrift": {"allow_short": False, "drop": ("long_bias",)}}.items():
            R = engine.simulate(asset, D=D, **kw)
            V[key] = R
        rf, rl = V["learn"]["res_f"], V["learn"]["res_l"]
        rows.append(describe(D, rf, bh, "Frozen twin (long-short)"))
        rows.append(describe(D, rl, bh, "Learning model (long-short)"))
        rows.append(describe(D, V["learn_nodrift"]["res_l"], bh, "Learning, drift factor removed"))
        rows.append(describe(D, V["learn_lf"]["res_f"], bh, "Frozen twin (long-flat)"))
        rows.append(describe(D, V["learn_lf"]["res_l"], bh, "Learning model (long-flat)"))
        rows.append(describe(D, V["learn_lf_nodrift"]["res_l"], bh, "Learning long-flat, drift removed"))
        rr, _, _ = rls_learner(asset, D)
        rows.append(describe(D, rr, bh, "RLS online learner (long-short)"))
        rrl, _, _ = rls_learner(asset, D, allow_short=False)
        rrl["label"] = "RLS online learner (long-flat)"
        rows.append(describe(D, rrl, bh, rrl["label"]))
        arms = sleeves(D)
        rbnd, wts, names = hedge_bandit(D, arms)
        rows.append(describe(D, rbnd, bh, "Bandit over sleeves"))
        ens = sim.run(D, np.mean([arms[a] for a in arms if a != "Cash"], axis=0), "Equal-weight sleeves (no learning)", band=0.1)
        rows.append(describe(D, ens, bh, ens["label"]))
        # learning vs frozen (alpha of the difference)
        comps.append(diff(D, rl, rf, bh, "Learning − frozen (long-short)"))
        comps.append(diff(D, V["learn_nodrift"]["res_l"], rf, bh, "Learning without drift − frozen"))
        comps.append(diff(D, V["learn_lf"]["res_l"], V["learn_lf"]["res_f"], bh, "Learning − frozen (long-flat)"))
        comps.append(diff(D, rr, rf, bh, "RLS − frozen (long-short)"))
        comps.append(diff(D, rbnd, ens, bh, "Bandit − equal-weight sleeves"))
        # factor admission over the frozen core
        ids, spec, Fm, vol = engine.factor_matrix(D)
        prior = np.array([s[3] for s in spec], float)
        core = sim.run(D, engine.positions(D, Fm, np.tile(prior, (len(D.px), 1)), vol)[1], band=0.1)
        fac = []
        for fid, sign in FACTOR_TESTS[asset].items():
            w = prior * 0.8
            w[ids.index(fid)] += 0.2 * sign
            rv = sim.run(D, engine.positions(D, Fm, np.tile(w, (len(D.px), 1)), vol)[1], band=0.1)
            fac.append(dict(factor=fid, sign=sign, **diff(D, rv, core, bh, f"core + {fid} ({'+' if sign > 0 else '−'}) − core")))
        for f, p in zip(fac, holm([f["p"] for f in fac])):
            f["p_holm"] = p
        out[asset] = dict(strategies=rows, comparisons=comps, factors=fac,
                          bandit_mean_weights={n: round(float(wts[window(D)[0]:, i].mean()), 2) for i, n in enumerate(names)})
        if asset == "btc":
            out[asset]["carry"] = carry_btc(D)[0]
            out[asset]["carry_basis"] = carry_btc(D, basis=True)[0]
            out[asset]["carry_basis_same_window_no_basis"] = None
    json.dump(out, open(os.path.join(HERE, "study.json"), "w"), indent=1)
    return out


def md(out):
    L = ["# Development-period study: does self-learning add value beyond rising markets?",
         "", "**Data:** development period only (Jan 2020 – Jun 2025). The holdout (Jul 2025 onward) is locked and was not used. These are **historical development results, not unseen performance**.",
         "", "**Alpha** = return per year not explained by holding the asset (regression on buy-and-hold, so a strategy that is simply long a rising market gets alpha ≈ 0). 90% CI from a 20-day block bootstrap. Comparisons are the alpha of the daily difference, so shared market drift cancels.", ""]
    for asset, o in out.items():
        L += [f"## {'Bitcoin' if asset == 'btc' else 'Gold'}", "",
              "| Strategy | Total | Sharpe | Max DD | Exposure | Beta | Alpha %/yr [90% CI] |", "|---|---|---|---|---|---|---|"]
        for r in o["strategies"]:
            L.append(f"| {r['label']} | {r['total_pct']:+.0f}% | {r['sharpe']:.2f} | {r['maxdd_pct']:.0f}% | {r['exposure']:.2f} | {r['beta']:.2f} | {r['alpha_pct']:+.1f} [{r['ci90'][0]:+.1f}, {r['ci90'][1]:+.1f}] |")
        L += ["", "**Learning vs no learning** (alpha of the difference, %/yr):", "", "| Comparison | Alpha [90% CI] | p | 2020 | 2021 | 2022 | 2023 | 2024 | 2025H1 |", "|---|---|---|---|---|---|---|---|---|"]
        for c in o["comparisons"]:
            b = c["by_year_pct"]
            L.append(f"| {c['label']} | {c['alpha_pct']:+.1f} [{c['ci90'][0]:+.1f}, {c['ci90'][1]:+.1f}] | {c['p']:.2f} | " + " | ".join(f"{b[y]:+.1f}" for y in range(2020, 2026)) + " |")
        L += ["", "**Factor admission** (pre-registered sign, +0.2 weight on the frozen trend core; Holm-adjusted p):", "", "| Factor | Sign | Alpha added [90% CI] | p | p Holm |", "|---|---|---|---|---|"]
        for f in o["factors"]:
            L.append(f"| {f['factor']} | {'+' if f['sign'] > 0 else '−'} | {f['alpha_pct']:+.1f} [{f['ci90'][0]:+.1f}, {f['ci90'][1]:+.1f}] | {f['p']:.2f} | {f['p_holm']:.2f} |")
        L += ["", f"Bandit average weights: {o['bandit_mean_weights']}", ""]
        for key in ("carry", "carry_basis"):
            if key not in o:
                continue
            c = o[key]
            L += [f"**Carry sleeve** ({c['start']} – {c['end']}): total {c['total_pct']:+.1f}%, CAGR {c['cagr_pct']:+.1f}%, Sharpe {c['sharpe']:.2f}, max DD {c['maxdd_pct']:.1f}%, in trade {c['time_in_trade']:.0%} of days, {c['switches']} switches ({c['label']}). {c['note']}", ""]
    open(os.path.join(HERE, "STUDY.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    md(main())
    print(open(os.path.join(HERE, "STUDY.md")).read())
