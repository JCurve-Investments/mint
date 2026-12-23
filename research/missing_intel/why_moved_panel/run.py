#!/usr/bin/env python3
"""MI-1 Track C2 outcomes. Run only after PREREG.md is pushed. `run.py fake` replaces every post-move return by noise with weekly and daily common shocks."""
import sys, os, json, warnings
import numpy as np, pandas as pd
import panel as P, stats as S
warnings.filterwarnings("ignore"); FAKE = len(sys.argv) > 1 and sys.argv[1] == "fake"; T = pd.Timedelta; CUT = P.CUT
F = {"P1": ["FORCED", "INFO", "THIN"], "P2": ["THIN", "INFO", "FORCED"]}
FEE = 0.0005; SLIP = {1: 0.0003, 2: 0.0005, 3: 0.0008}; VSLIP = 0.02; BTC_SLIP = 0.0003
def fwd(e, delay=5, hold=24, px="o"):
    if not FAKE: return S.fwd(e, delay, hold, 0, px)
    r = np.random.default_rng(7 + delay + hold); d = S.codes(e.day); n = len(e); return e.sig.values * hold ** .5 * (.8 * r.standard_t(5, n) + .5 * r.standard_normal(d.max() + 1)[d]), .02 * r.standard_normal(d.max() + 1)[d]
def funding(e, delay=5, hold=24):
    """sum of funding rates settled inside the holding window: coin, BTC"""
    a = (e.t + T("1h") + T(minutes=delay)); b = a + T(hours=hold); out = np.zeros(len(e)); pos = pd.Series(np.arange(len(e)), e.index)
    def s(sym, A, B): f = pd.read_parquet(f"{P.WP}/f_{sym}.parquet"); t = pd.DatetimeIndex(pd.to_datetime(f.t, utc=True)).as_unit("ns"); c = np.r_[0, np.cumsum(f.f.values)]; return c[t.searchsorted(B, "right")] - c[t.searchsorted(A, "right")]
    for k, q in e.groupby("coin"): i = pos[q.index].values; out[i] = s(k, pd.DatetimeIndex(a[q.index]), pd.DatetimeIndex(b[q.index]))
    return out, s("BTCUSDT", pd.DatetimeIndex(a), pd.DatetimeIndex(b))
def btcsig(e): return e.t.map(P.rms(P.common()[0].r)).fillna(.006).values
def fade(e, rc, rb, fc, fb, mult=1.0, hedge=True, parts=False):
    """net return of fading the move: -s x coin, hedged with s x beta x BTC; costs both legs, both sides, plus actual funding"""
    s, be = e.s.values, (e.beta.values if hedge else 0 * e.beta.values); g = -s * (np.exp(rc) - 1) + s * be * (np.exp(rb) - 1)
    c = 2 * (FEE + e.tier.map(SLIP).values + VSLIP * e.sigraw.values * 24 ** .5) + 2 * be * (FEE + BTC_SLIP + VSLIP * btcsig(e) * 24 ** .5); fu = -s * fc + s * be * fb
    n = g - mult * c - fu; return (n, g, c, fu) if parts else n
def cmean(x, week, nb=5000):
    x = np.asarray(x, float); ok = np.isfinite(x); x, g = x[ok], S.codes(np.asarray(week)[ok]); G = g.max() + 1 if len(x) else 0
    if G < 5: return dict(n=int(len(x)), mean=float(x.mean()) if len(x) else None)
    a, b = np.bincount(g, x, G), np.bincount(g, None, G).astype(float); W = np.random.default_rng(S.SEED).multinomial(G, np.ones(G) / G, nb); m = (W @ a) / (W @ b); return dict(n=int(len(x)), weeks=int(G), mean=float(x.mean()), ci90=[float(q) for q in np.quantile(m, [.05, .95])])
def prep(mode, z=3.0, delay=5, hold=24, px="o", **k):
    e = P.label(P.events(mode, z), **k); e = e[e.t + T(hours=hold + 2) < CUT].reset_index(drop=True); rc, rb = fwd(e, delay, hold, px); e["rc"], e["rb"] = rc, rb; e["y"] = S.outcome(e, rc, rb, hold); return e
def pick(e, t): return e[e.hasoi] if t == "P1" else e
def q(e, t, y=None, **k): e = pick(e, t); r = S.test(e, F[t], e.y if y is None else y[e.index], nb=2000, full=False, **k); return {a: r[a] for a in ("n", "n_class", "coef", "ci90", "p", "eff_weeks") if a in r}
def rules(e):
    fc, fb = funding(e); n, g, c, fu = fade(e, e.rc.values, e.rb.values, fc, fb, parts=True); n2 = fade(e, e.rc.values, e.rb.values, fc, fb, 2); un = fade(e, e.rc.values, e.rb.values, fc, fb, hedge=False); o = {}
    for t, f in (("P1", "FORCED"), ("P2", "THIN")):
        m = e[f].values; w = e.week.values; o[t] = dict(net_x1=cmean(n[m], w[m]), net_x2=cmean(n2[m], w[m]), gross=cmean(g[m], w[m]), cost=float(np.nanmean(c[m])), funding=float(np.nanmean(fu[m])), unhedged_net_x1=cmean(un[m], w[m]), hit=float(np.nanmean(n[m & np.isfinite(n)] > 0)),
            fade_all_other_moves=cmean(n[~m], w[~m]), fade_up_moves=cmean(n[m & (e.s.values > 0)], w[m & (e.s.values > 0)]), fade_down_moves=cmean(n[m & (e.s.values < 0)], w[m & (e.s.values < 0)]),
            by_year={int(y): cmean(n[m & (e.t.dt.year == y).values], w[m & (e.t.dt.year == y).values]) for y in sorted(e.t.dt.year.unique())}, by_tier={k: cmean(n[m & (e.tier == k).values], w[m & (e.tier == k).values]) for k in (1, 2, 3)},
            half1=float(np.nanmean(n[m & (e.half == 1).values])), half2=float(np.nanmean(n[m & (e.half == 2).values])))
    return o
def study(e, mode, nb):
    o = {"tests": {t: S.test(pick(e, t), F[t], pick(e, t).y, nb=nb) for t in F}, "rules": rules(e)}
    o["class_means"] = {f: {**cmean(x.y, x.week), "share_of_move": float(np.nansum(x.s * (x.rc - x.beta * x.rb)) / (x.z.abs() * x.sig).sum())} for f, x in [(f, e[e[f]]) for f in ("INFO", "FORCED", "THIN", "NOID")] + [("ALL", e)]}
    o["by_year"] = {int(y): {t: q(e[e.t.dt.year == y], t) for t in F} for y in sorted(e.t.dt.year.unique())}; o["by_tier"] = {k: {t: q(e[e.tier == k], t) for t in F} for k in (1, 2, 3)}
    o["up_down"] = {n: {t: q(e[e.s == s], t) for t in F} for n, s in (("up", 1), ("down", -1))}; o["weighting"] = {h: {t: q(e, t, how=h) for t in F} for h in ("sqrt", "day")}; o["y_sd"] = float(e.y.std()); o["outcome_missing"] = int(e.y.isna().sum())
    o["delay"] = {}; o["horizon"] = {}
    for d in (0, 5, 15, 60): x = prep(mode, delay=d); o["delay"][d] = {t: q(x, t) for t in F} | ({"rule_" + t: v["net_x1"] for t, v in rules(x).items()} if d in (5,) else {})
    for h in (1, 4, 24, 72): x = prep(mode, hold=h); o["horizon"][h] = {t: q(x, t) for t in F}
    return o
def main():
    R = {"fake": FAKE}; e = prep("net"); R["net_primary"] = study(e[e.coin != "BTCUSDT"].reset_index(drop=True), "net", S.NB)
    r = prep("raw"); alt = r[r.coin != "BTCUSDT"].reset_index(drop=True); R["raw_secondary"] = study_no_btc(alt)
    b = r[r.coin == "BTCUSDT"].reset_index(drop=True); drop = ("C_rank", "C_btc", "C_nooi"); ct = [c for c in S.CTRL(b) if c not in drop]; R["btc_alone"] = {t: S.test(pick(b, t), F[t], pick(b, t).y, nb=5000, ctrl=ct) for t in F}
    f = os.path.join(P.WP, "fake.json") if FAKE else os.path.join(P.OUT, "main.json"); json.dump(R, open(f, "w"), indent=1, default=float); show(R)
def study_no_btc(e): return {"tests": {t: S.test(pick(e, t), F[t], pick(e, t).y, nb=5000) for t in F}, "rules": rules(e), "by_year": {int(y): {t: q(e[e.t.dt.year == y], t) for t in F} for y in sorted(e.t.dt.year.unique())}, "up_down": {n: {t: q(e[e.s == s], t) for t in F} for n, s in (("up", 1), ("down", -1))}, "y_sd": float(e.y.std())}
def show(R, ind=0):
    for k, v in R.items():
        if isinstance(v, dict) and any(isinstance(x, dict) for x in v.values()): print(" " * ind + str(k)); show(v, ind + 2)
        elif isinstance(v, dict): print(" " * ind + str(k), {a: (round(b, 5) if isinstance(b, float) else [round(x, 5) if isinstance(x, float) else x for x in b] if isinstance(b, list) else b) for a, b in v.items()})
        else: print(" " * ind + str(k), v)
if __name__ == "__main__": main()
