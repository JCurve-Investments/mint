#!/usr/bin/env python3
"""Gold strategy study on a long point-in-time history (GOLD-PREREG-1, see GOLD_PREREG.md).

Sample A = 2003-07-01..2019-12-31 (new), sample B = 2020-01-01..2025-06-30 (dev, seen before).
The holdout (2025-07-01 onward) is locked: GoldLH raises for any end date on/after it, and the
`_lh` series it reads physically stop at 2025-06-30.

Method as research/timemachine/study.py: net daily returns after fees, slippage, volatility slippage
and funding; alpha = annualised OLS intercept on buy-and-hold net returns; 90% block bootstrap
(20-day blocks, 2000 reps); Holm across the 13 pre-registered tests (one-sided p).
Run: python3 research/gold/study_gold.py  -> gold_results.json + GOLD_STUDY.md
"""
import os, sys, copy, json, math, datetime as dt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
TM = os.path.join(HERE, "..", "timemachine")
sys.path.insert(0, TM)
sys.path.insert(0, os.path.join(TM, "data"))
import sim, engine, pit

SEED, REPS, BLOCK = 20261221, 2000, 20
D0 = dt.date
SAMPLES = {"A": (D0(2003, 7, 1), D0(2019, 12, 31)), "B": (D0(2020, 1, 1), D0(2025, 6, 30))}
SECONDARY = (D0(2001, 9, 1), D0(2019, 12, 31))
FULL = (D0(2003, 7, 1), D0(2025, 6, 30))
REG_NAMES = ["Bull", "Bear", "Sideways", "High-vol"]


class GoldLH(sim.Data):
    """Gold daily arrays from the long-history `_lh` series, same execution model as sim.Data('gold').
    No holdout switch exists here: any end date on/after 2025-07-01 raises."""

    def __init__(self, start="2000-01-01", end="2025-06-30", funding="flat"):
        if D0.fromisoformat(end) >= sim.HOLDOUT_START:
            raise ValueError("holdout is locked: the gold long-history study ends 2025-06-30")
        a = dict(sim.ASSETS["gold"], price="y_gold_fut_lh", funding="none (flat assumption)")
        self.asset, self.cfg = "gold", a
        names = {"y_gold_fut_lh": "close", "y_dxy_lh": "close", "y_vix_lh": "close", "y_irx_lh": "close", "f_dfii10_lh": "value"}
        days, p = pit.panel(list(names), field=names, start=start, end=end)
        arr = lambda v: np.array([np.nan if x is None else x for x in v], float)
        cot = {f: arr(pit.panel(["c_gold_cot_legacy_lh"], field={"c_gold_cot_legacy_lh": f}, start=start, end=end)[1]["c_gold_cot_legacy_lh"])
               for f in ("nc_long", "nc_short", "open_interest")}
        self.days = days
        self.px = arr(p["y_gold_fut_lh"])
        # engine-compatible names (cot_mm_net here = legacy NON-COMMERCIAL net / open interest)
        self.macro = {"y_dxy": arr(p["y_dxy_lh"]), "y_vix": arr(p["y_vix_lh"]), "y_irx": arr(p["y_irx_lh"]),
                      "f_dfii10": arr(p["f_dfii10_lh"]),
                      "cot_mm_net": np.where(cot["open_interest"] > 0, (cot["nc_long"] - cot["nc_short"]) / cot["open_interest"], np.nan)}
        _, ct = pit.panel(["y_gold_fut_lh"], field={"y_gold_fut_lh": "close"}, start=start, end=end, stamp=True)
        self.close_date = ct["y_gold_fut_lh"]
        n = len(days)
        self.decide = np.array([i > 0 and self.close_date[i] is not None and self.close_date[i] != self.close_date[i - 1] for i in range(n)])
        D_idx = np.flatnonzero(self.decide)
        self.ret_known = np.full(n, np.nan)
        self.ret_known[D_idx[1:]] = self.px[D_idx[1:]] / self.px[D_idx[:-1]] - 1
        L = a["lag"]
        self.ret_exec = np.full(n, np.nan)
        for m in range(len(D_idx) - 1 - L):
            self.ret_exec[D_idx[m]] = self.px[D_idx[m + 1 + L]] / self.px[D_idx[m + L]] - 1
        self.ret_exec[(~self.decide) & (np.arange(n) < D_idx[-1 - L])] = 0.0
        self.ret_exec[: D_idx[0]] = np.nan  # before the first gold close: no position possible
        self.exec_idx = np.full(n, -1)
        for m in range(len(D_idx) - L):
            self.exec_idx[D_idx[m]] = D_idx[m + L]
        if funding == "flat":
            self.funding_daily = np.full(n, a["funding_assumed"] / 365.0)
        else:  # 13-week bill (point-in-time) + 0.5%/yr
            irx = self.macro["y_irx"]
            self.funding_daily = np.where(np.isnan(irx), a["funding_assumed"], irx / 100 + 0.005) / 365.0


# ---------------------------------------------------------------- pre-registered signals
def lagged(x, k):
    return engine.lagged(x, k)


def sgn(x):
    return np.sign(np.nan_to_num(x))


def ten_month(D):
    """1 if the last completed month-end close > mean of the last 10 month-end closes; updated on the first decision day of a month."""
    n, me, cur, last = len(D.px), {}, 0.0, None
    out = np.zeros(n)
    for i in range(n):
        cd = D.close_date[i]
        if cd is not None and D.px[i] == D.px[i]:
            me[(int(cd[:4]), int(cd[5:7]))] = D.px[i]
        ym = (D.days[i].year, D.days[i].month)
        if D.decide[i] and ym != last:
            last = ym
            done = sorted(k for k in me if k < ym)[-10:]
            if len(done) == 10:
                cur = 1.0 if me[done[-1]] > np.mean([me[k] for k in done]) else 0.0
        out[i] = cur
    return out


def components(D):
    px, n = D.px, len(D.px)
    vol = sim.ewvol(D.ret_known, 20, D.cfg["ppy"])
    c = {}
    for k in (30, 91, 365):
        c[f"m{k}"] = sgn(sim.mom(px, k))
    s50, s200 = sim.sma(px, 50), sim.sma(px, 200)
    c["ma"] = np.where(np.isnan(s200), 0.0, np.sign(s50 - s200))
    c["tm"] = ten_month(D)
    ry, dxy = D.macro["f_dfii10"], D.macro["y_dxy"]
    c["g3"] = -sgn(ry - lagged(ry, 91))
    c["g4"] = -sgn(dxy / lagged(dxy, 91) - 1)
    cot = D.macro["cot_mm_net"]
    z = np.full(n, np.nan)
    for i in range(1095, n):
        w = cot[i - 1095:i + 1]
        w = w[~np.isnan(w)]
        if len(w) > 500 and w.std() > 0:
            z[i] = (cot[i] - w.mean()) / w.std()
    c["z"] = z
    c["g5"] = np.where(z > 1, -1.0, np.where(z < -1, 1.0, 0.0))
    med = np.full(n, np.nan)
    for i in range(365, n):
        w = vol[i - 365:i]
        w = w[~np.isnan(w)]
        if len(w) > 100:
            med[i] = np.median(w)
    c["g6"] = np.where(np.isnan(med) | np.isnan(vol), 0.0, np.where(vol < med, 1.0, -1.0))
    return c, vol


TESTS = ["G1a TSMOM 1m long-short", "G1b TSMOM 3m long-short", "G1c TSMOM 12m long-short",
         "G1d TSMOM 1m long-flat", "G1e TSMOM 3m long-flat", "G1f TSMOM 12m long-flat",
         "G2a MA 50/200 long-flat", "G2b 10-month SMA long-flat", "G3 Real yields (-)", "G4 Dollar 3m (-)",
         "G5 COT crowding (contrarian)", "G6 Calm-vol filter (+)", "G7 Equal-weight G1-G6 signs"]


def strategies(D):
    """{label: (target exposure, band)} for benchmarks and the 13 pre-registered tests."""
    c, _ = components(D)
    vs = np.nan_to_num(sim.vol_scale(D, 0.12))
    lf = lambda s: vs * (1 + s) / 2
    S = {"Buy and hold": (np.ones(len(D.px)), 0.0), "Vol-targeted hold": (vs, 0.1)}
    for lab, k in zip(("1m", "3m", "12m"), (30, 91, 365)):
        S[f"G1{'abc'[(30, 91, 365).index(k)]} TSMOM {lab} long-short"] = (c[f"m{k}"] * vs, 0.1)
    for lab, k in zip(("1m", "3m", "12m"), (30, 91, 365)):
        S[f"G1{'def'[(30, 91, 365).index(k)]} TSMOM {lab} long-flat"] = (np.maximum(c[f"m{k}"], 0) * vs, 0.1)
    S["G2a MA 50/200 long-flat"] = (np.maximum(c["ma"], 0), 0.0)
    S["G2b 10-month SMA long-flat"] = (c["tm"], 0.0)
    S["G3 Real yields (-)"] = (lf(c["g3"]), 0.1)
    S["G4 Dollar 3m (-)"] = (lf(c["g4"]), 0.1)
    S["G5 COT crowding (contrarian)"] = (lf(c["g5"]), 0.1)
    S["G6 Calm-vol filter (+)"] = (lf(c["g6"]), 0.1)
    g1 = (c["m30"] + c["m91"] + c["m365"]) / 3
    g2 = (c["ma"] + (2 * c["tm"] - 1)) / 2
    G = (g1 + g2 + c["g3"] + c["g4"] + c["g5"] + c["g6"]) / 6
    S["G7 Equal-weight G1-G6 signs"] = (lf(G), 0.1)
    return S


# ---------------------------------------------------------------- statistics
def win(D, res, period):
    i0 = next(i for i, d in enumerate(D.days) if d >= period[0])
    i1 = max(i for i, d in enumerate(D.days) if d <= period[1] and res["valid"][i])
    return i0, i1 + 1


class Boot:
    """Common block-bootstrap indices per window (same resamples for every strategy)."""

    def __init__(self, n, seed):
        rng = np.random.default_rng(seed)
        nb = n // BLOCK
        starts = rng.integers(0, n - BLOCK, size=(REPS, nb))
        self.ix = (starts[:, :, None] + np.arange(BLOCK)).reshape(REPS, -1)

    def alpha(self, y, x):
        X, Y = x[self.ix], y[self.ix]
        mx, my = X.mean(1), Y.mean(1)
        b = ((X - mx[:, None]) * (Y - my[:, None])).mean(1) / X.var(1)
        return (my - b * mx) * 365


def ols(y, x):
    b = np.cov(x, y, bias=True)[0, 1] / x.var()
    return (y.mean() - b * x.mean()) * 365, b


def stats(D, res, bh, period, boot=None):
    i0, i1 = win(D, res, period)
    net, x = res["net"][i0:i1], bh["net"][i0:i1]
    eq = np.cumprod(1 + net)
    yrs = len(net) / 365
    sd = net.std() * math.sqrt(365)
    a, b = ols(net, x)
    out = dict(start=str(D.days[i0]), end=str(D.days[i1 - 1]), total_pct=round((eq[-1] - 1) * 100, 1),
               cagr_pct=round((eq[-1] ** (1 / yrs) - 1) * 100, 2), vol_pct=round(sd * 100, 1),
               sharpe=round(net.mean() * 365 / sd, 3) if sd else 0.0,
               maxdd_pct=round(float((eq / np.maximum.accumulate(eq) - 1).min()) * 100, 1),
               exposure=round(float(np.abs(res["held"][i0:i1]).mean()), 2),
               cost_pct_yr=round(res["cost"][i0:i1].sum() / yrs * 100, 2), funding_pct_yr=round(res["fund"][i0:i1].sum() / yrs * 100, 2),
               turnover_yr=round(float(np.abs(np.diff(res["held"][i0 - 1:i1])).sum() / yrs), 1),
               alpha_pct=round(a * 100, 2), beta=round(b, 2))
    if boot is not None:
        bs = boot.alpha(net, x)
        lo, hi = np.percentile(bs, [5, 95])
        out.update(ci90=[round(lo * 100, 2), round(hi * 100, 2)], p1=float((bs <= 0).mean()),
                   p2=round(float(2 * min((bs <= 0).mean(), (bs >= 0).mean())), 4))
    return out


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, ps[i] * (len(ps) - r)))
        adj[i] = run
    return adj


def by_year(D, res, period):
    out = {}
    for y in range(period[0].year, period[1].year + 1):
        ix = [i for i, d in enumerate(D.days) if d.year == y and period[0] <= d <= period[1] and res["valid"][i]]
        if ix:
            out[y] = round(float(np.prod(1 + res["net"][ix]) - 1) * 100, 1)
    return out


def by_regime(D, res, bh, reg, period):
    i0, i1 = win(D, res, period)
    out = {}
    for k, nm in enumerate(REG_NAMES):
        ix = np.arange(i0, i1)[reg[i0:i1] == k]
        out[nm] = dict(share=round(len(ix) / (i1 - i0), 2), strat_pct_yr=round(float(res["net"][ix].mean() * 365 * 100), 1) if len(ix) else None,
                       hold_pct_yr=round(float(bh["net"][ix].mean() * 365 * 100), 1) if len(ix) else None)
    return out


def regimes(D):
    # engine.regime_codes: 0 rising (>+10% over 182d), 1 falling (<-10%), 2 sideways, 3 high-vol (> 80th pct of past 365d vol)
    vol = sim.ewvol(D.ret_known, 20, D.cfg["ppy"])
    return engine.regime_codes(D, vol)


def stressed(D, k=2.0):
    E = copy.copy(D)
    E.cfg = dict(D.cfg, fee=D.cfg["fee"] * k, slip=D.cfg["slip"] * k, vol_slip=D.cfg["vol_slip"] * k)
    return E


# ---------------------------------------------------------------- main
def main():
    D = GoldLH()
    Dirx = GoldLH(funding="irx")
    S = strategies(D)
    reg = regimes(D)
    variants = {"base": D, "cost_x2": stressed(D), "funding_irx": Dirx}
    R = {v: {lab: sim.run(DD, w, lab, band) for lab, (w, band) in S.items()} for v, DD in variants.items()}
    out = dict(prereg="GOLD-PREREG-1", samples={k: [str(a), str(b)] for k, (a, b) in SAMPLES.items()},
               cost_model={k: D.cfg[k] for k in ("fee", "slip", "vol_slip", "funding_assumed", "lag")}, results={})
    boots = {}
    for sname, per in list(SAMPLES.items()) + [("A_secondary_2001", SECONDARY), ("A+B", FULL)]:
        i0, i1 = win(D, R["base"]["Buy and hold"], per)
        boots[sname] = Boot(i1 - i0, SEED + len(boots))
    for sname, per in SAMPLES.items():
        rows = {}
        for v in variants:
            bh = R[v]["Buy and hold"]
            for lab in S:
                st = stats(variants[v], R[v][lab], bh, per, boots[sname])
                if v == "base":
                    st["by_year"] = by_year(D, R[v][lab], per)
                    st["by_regime"] = by_regime(D, R[v][lab], bh, reg, per)
                    rows[lab] = st
                else:
                    rows[lab][v] = {k: st[k] for k in ("alpha_pct", "ci90", "p1", "sharpe", "maxdd_pct", "total_pct")}
        adj = holm([rows[t]["p1"] for t in TESTS])
        for t, p in zip(TESTS, adj):
            rows[t]["p1_holm"] = round(p, 4)
        out["results"][sname] = rows
    sec = {}
    for lab in ["Buy and hold", "Vol-targeted hold"] + [t for t in TESTS if t[:2] in ("G1", "G2", "G6")]:
        sec[lab] = stats(D, R["base"][lab], R["base"]["Buy and hold"], SECONDARY, boots["A_secondary_2001"])
    out["results"]["A_secondary_2001"] = sec
    # pass rule
    verdict = {}
    A, B = out["results"]["A"], out["results"]["B"]
    for t in TESTS:
        alpha_ok = (A[t]["p1_holm"] < 0.05 and B[t]["alpha_pct"] > 0) or (B[t]["p1_holm"] < 0.05 and A[t]["alpha_pct"] > 0)
        sh_ok = A[t]["sharpe"] > A["Vol-targeted hold"]["sharpe"] and B[t]["sharpe"] > B["Vol-targeted hold"]["sharpe"]
        verdict[t] = dict(alpha_condition=bool(alpha_ok), sharpe_condition=bool(sh_ok), passed=bool(alpha_ok and sh_ok))
    out["verdict"] = verdict
    # learning engine over the long history
    out["learner"] = learner(D, boots)
    json.dump(out, open(os.path.join(HERE, "gold_results.json"), "w"), indent=1, default=str)
    return out


def learner(D, boots):
    res = {}
    bh = sim.run(D, np.ones(len(D.px)), "Buy and hold")
    for key, kw in (("long_short", {}), ("long_flat", {"allow_short": False})):
        E = engine.simulate("gold", D=D, start_date=FULL[0], **kw)
        cps = E["cps"][1:]
        r = dict(checkpoints=len(cps), adopted=sum(bool(c["adopted"]) for c in cps),
                 adopted_dates=[str(D.days[c["i"]]) for c in cps if c["adopted"]],
                 final_weights={i: round(float(w), 3) for i, w in zip(E["ids"], E["W"][-1])})
        for sname, per in (("A", SAMPLES["A"]), ("B", SAMPLES["B"]), ("A+B", FULL)):
            d = dict(E["res_l"], net=E["res_l"]["net"] - E["res_f"]["net"], held=E["res_l"]["held"] - E["res_f"]["held"],
                     cost=E["res_l"]["cost"] - E["res_f"]["cost"], fund=E["res_l"]["fund"] - E["res_f"]["fund"])
            dd = stats(D, d, bh, per, boots[sname])
            r[sname] = dict(learner=stats(D, E["res_l"], bh, per, boots[sname]), frozen=stats(D, E["res_f"], bh, per, boots[sname]),
                            learner_minus_frozen={k: dd[k] for k in ("alpha_pct", "ci90", "p1", "p2", "beta")},
                            diff_by_year=by_year(D, d, per))
        res[key] = r
    return res


# ---------------------------------------------------------------- report
def fmt_ci(r):
    return f"{r['alpha_pct']:+.1f} [{r['ci90'][0]:+.1f}, {r['ci90'][1]:+.1f}]"


def md(out):
    A, B, V = out["results"]["A"], out["results"]["B"], out["verdict"]
    passed = [t for t in TESTS if V[t]["passed"]]
    L = ["# Gold strategy study on 2003–2025 history (GOLD-PREREG-1)", "",
         "**Historical simulation, paper research only.** Sample A (Jul 2003 – Dec 2019) was never used before in MINT. Sample B (Jan 2020 – Jun 2025) is the development period, which earlier rounds already looked at, so it is not clean out-of-sample. The holdout (Jul 2025 onward) stayed locked. Rules, signs, costs and the pass rule were fixed in `GOLD_PREREG.md` (committed before any test). Nothing here is proof of future performance.", "",
         "## Plain-English summary", "", "SUMMARY_PLACEHOLDER", "",
         "## Method (short)",
         "- **Costs.** The gold cost model from `sim.py`:",
         "  - fee 0.05% + slippage 0.07% + 0.02 × daily volatility per unit traded;",
         "  - funding 5%/yr paid by longs and received by shorts;",
         "  - fills at the close after the decision.",
         "- **Alpha** = the annualised intercept of daily net returns regressed on buy-and-hold net returns: what holding gold at the same beta cannot explain.",
         "- **90% CI.** 20-day block bootstrap, 2000 reps.",
         "- **p₁** = one-sided bootstrap p for alpha > 0. Holm is applied across the 13 tests, within each sample.",
         "- **Pass rule.** Holm p₁ < 0.05 in one sample and alpha > 0 in the other, **and** Sharpe above vol-targeted hold in both samples.", ""]
    for sname, rows in (("A (2003-07 – 2019-12)", A), ("B (2020-01 – 2025-06)", B)):
        L += [f"## Sample {sname}", "", "| Strategy | Total | CAGR | Sharpe | Max DD | Expo | Beta | Alpha %/yr [90% CI] | p₁ Holm | 2× cost alpha | 2× cost Sharpe | T-bill funding alpha |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for lab, r in rows.items():
            ph = f"{r['p1_holm']:.3f}" if "p1_holm" in r else "–"
            L.append(f"| {lab} | {r['total_pct']:+.0f}% | {r['cagr_pct']:+.1f}% | {r['sharpe']:.2f} | {r['maxdd_pct']:.0f}% | {r['exposure']:.2f} | {r['beta']:.2f} | {fmt_ci(r)} | {ph} | "
                     f"{r['cost_x2']['alpha_pct']:+.1f} | {r['cost_x2']['sharpe']:.2f} | {r['funding_irx']['alpha_pct']:+.1f} |")
        L.append("")
    L += ["## Verdict per hypothesis (pre-registered pass rule)", "", "| Test | Alpha A [90% CI] | p₁ Holm A | Alpha B [90% CI] | p₁ Holm B | Sharpe A vs VT hold | Sharpe B vs VT hold | Result |", "|---|---|---|---|---|---|---|---|"]
    for t in TESTS:
        L.append(f"| {t} | {fmt_ci(A[t])} | {A[t]['p1_holm']:.3f} | {fmt_ci(B[t])} | {B[t]['p1_holm']:.3f} | {A[t]['sharpe']:.2f} vs {A['Vol-targeted hold']['sharpe']:.2f} | "
                 f"{B[t]['sharpe']:.2f} vs {B['Vol-targeted hold']['sharpe']:.2f} | {'**PASS**' if V[t]['passed'] else 'fail'} |")
    L += ["", "## By regime, sample A (annualised mean net return, strategy / buy-and-hold, %/yr)", "", "| Strategy | " + " | ".join(REG_NAMES) + " |", "|---|" + "---|" * 4]
    for lab, r in A.items():
        L.append(f"| {lab} | " + " | ".join(f"{r['by_regime'][k]['strat_pct_yr']:+.0f} / {r['by_regime'][k]['hold_pct_yr']:+.0f}" for k in REG_NAMES) + " |")
    L.append("Share of days: " + ", ".join(f"{k} {A['Buy and hold']['by_regime'][k]['share']:.0%}" for k in REG_NAMES))
    L += ["", "## By regime, sample B", "", "| Strategy | " + " | ".join(REG_NAMES) + " |", "|---|" + "---|" * 4]
    for lab, r in B.items():
        L.append(f"| {lab} | " + " | ".join((f"{r['by_regime'][k]['strat_pct_yr']:+.0f} / {r['by_regime'][k]['hold_pct_yr']:+.0f}" if r['by_regime'][k]['share'] else "–") for k in REG_NAMES) + " |")
    L.append("Share of days: " + ", ".join(f"{k} {B['Buy and hold']['by_regime'][k]['share']:.0%}" for k in REG_NAMES))
    yrs = sorted({y for r in (A, B) for y in r["Buy and hold"]["by_year"]})
    L += ["", "## By calendar year (net total %)", "", "| Strategy | " + " | ".join(str(y)[2:] for y in yrs) + " |", "|---|" + "---|" * len(yrs)]
    for lab in A:
        by = {**A[lab]["by_year"], **B[lab]["by_year"]}
        L.append(f"| {lab} | " + " | ".join(f"{by.get(y, float('nan')):+.0f}" for y in yrs) + " |")
    L += ["", "## Secondary (descriptive): price-only rules on 2001-09 – 2019-12", "", "| Strategy | Sharpe | Max DD | Alpha [90% CI] |", "|---|---|---|---|"]
    for lab, r in out["results"]["A_secondary_2001"].items():
        L.append(f"| {lab} | {r['sharpe']:.2f} | {r['maxdd_pct']:.0f}% | {fmt_ci(r)} |")
    L += ["", "## Self-learning engine on the long history", "", "The T6 engine (`engine.simulate`) ran with quarterly checkpoints from Jul 2003. It used the same factors, prior, adoption gate and costs as T6. COT uses the legacy non-commercial net position.", "",
          "| Variant | Window | Learner Sharpe | Frozen Sharpe | Learner alpha | Frozen alpha | Learner − frozen alpha %/yr [90% CI] | p₁ |", "|---|---|---|---|---|---|---|---|"]
    for key, r in out["learner"].items():
        for w in ("A", "B", "A+B"):
            x = r[w]
            L.append(f"| {key} | {w} | {x['learner']['sharpe']:.2f} | {x['frozen']['sharpe']:.2f} | {x['learner']['alpha_pct']:+.1f} | {x['frozen']['alpha_pct']:+.1f} | {fmt_ci(x['learner_minus_frozen'])} | {x['learner_minus_frozen']['p1']:.3f} |")
        L.append(f"| {key} | checkpoints | {r['adopted']} of {r['checkpoints']} adopted ({', '.join(r['adopted_dates'][:12])}{'…' if len(r['adopted_dates']) > 12 else ''}) | | | | | |")
    L += ["", "NEXT_PLACEHOLDER", "", "## Data and gaps", "",
          "- **Gold:** Yahoo GC=F, continuous front month (unadjusted), from 2000-08-29.",
          "  - The return series includes roll jumps.",
          "  - Funding is modelled as a flat 5%/yr, like the perp assumption. The T-bill sensitivity replaces it with the 13-week bill + 0.5%.",
          "- **Real yield** (FRED DFII10) from 2003-01-02. No earlier free daily series.",
          "- **COT:** CFTC legacy non-commercial positions, since disaggregated managed money only starts in 2006.",
          "  - Before 2001, availability is assumed to be 14 days after the report date (conservative).",
          "- **No free daily gold futures before 2000-08.** The FRED LBMA series was withdrawn.",
          "- **PAXG carry:** Kraken PAXG funding exists only from Dec 2025 (inside the holdout). Untestable historically; forward paper test only.",
          "- **Not modelled:** exchange or counterparty risk, and the PAXG-versus-COMEX basis.",
          "- All `_lh` series stop at 2025-06-30. Leakage tests: `python3 -m pytest research/gold research/timemachine -q`.",
          "", "Reproduce: `python3 research/gold/data_gold.py && python3 research/gold/study_gold.py`", ""]
    return "\n".join(L), passed


if __name__ == "__main__":
    out = main()
    text, passed = md(out)
    nar = open(os.path.join(HERE, "narrative.md")).read()  # hand-written reading of the results (written after the run)
    summ, nxt = nar.split("<!-- NEXT -->")
    text = text.replace("SUMMARY_PLACEHOLDER", summ.replace("<!-- SUMMARY -->", "").strip()).replace("NEXT_PLACEHOLDER", nxt.strip())
    open(os.path.join(HERE, "GOLD_STUDY.md"), "w").write(text)
    print("passed:", passed)
