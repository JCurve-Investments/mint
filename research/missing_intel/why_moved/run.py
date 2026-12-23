#!/usr/bin/env python3
"""MI-1 Track C outcomes. Run only after PREREG.md is pushed. `run.py fake` replaces forward returns by noise (code check)."""
import sys, os, json, math, warnings
import numpy as np, pandas as pd
import design as D, events as E
sys.path.insert(0, os.path.join(E.HERE, "..", "..", "timemachine")); import sim  # noqa: E402
warnings.filterwarnings("ignore"); FAKE = len(sys.argv) > 1 and sys.argv[1] == "fake"
NB, NP, SEED = 5000, 5000, 20261223; T = pd.Timedelta; rng = np.random.default_rng(SEED)

def blocks(n, b, nb, r):
    k = -(-n // b); st = r.integers(0, max(n - b, 0) + 1, (nb, k)); return (st[:, :, None] + np.arange(b)).reshape(nb, -1)[:, :n]
def ols1(X, y): return np.linalg.lstsq(X, y, rcond=None)[0][0]
def coef_test(e, F, sg, y, b=5):
    """Coefficient of F[0]; one-sided bootstrap p in theory direction; placebo p from labels shuffled within half x vol tercile."""
    ok = np.isfinite(y).values; e, y = e[ok], y[ok].values; X = D.mat(e, F); n = len(y); r = np.random.default_rng(SEED)
    if e[F[0]].sum() < 5: return dict(status="too few", n=n, n_class=int(e[F[0]].sum()))
    c = ols1(X, y); bs = np.array([ols1(X[i], y[i]) for i in blocks(n, b, NB, r)])
    ter = pd.qcut(e.sig, 3, labels=False).values * 2 + (e.half.values == 2); G = [np.flatnonzero(ter == k) for k in np.unique(ter)]
    pl = np.empty(NP); L = X[:, :len(F)].copy()
    for j in range(NP):
        P = np.arange(n)
        for g in G: P[g] = r.permutation(g)
        Z = X.copy(); Z[:, :len(F)] = L[P]; pl[j] = ols1(Z, y)
    hs = {f"half{h}": float(ols1(D.mat(e[e.half == h], F), y[e.half.values == h])) for h in (1, 2) if e[F[0]][e.half == h].sum() >= 5}
    # matched: 3 nearest non-class moves of the same sign on (log |z|, log vol), standardised
    M = e[["C_absz", "C_vol"]]; M = ((M - M.mean()) / M.std()).values; tr = e[F[0]].values; d = []
    for i in np.flatnonzero(tr):
        q = np.flatnonzero(~tr & (e.s.values == e.s.values[i])); w = q[np.argsort(((M[q] - M[i]) ** 2).sum(1))[:3]]; d.append(y[i] - y[w].mean())
    return dict(status="run", n=n, n_class=int(tr.sum()), coef=float(c), ci90=[float(x) for x in np.quantile(bs, [.05, .95])], p=float((1 + np.sum(sg * bs <= 0)) / (NB + 1)),
                placebo_p=float((1 + np.sum(sg * pl >= sg * c)) / (NP + 1)), placebo_ci90=[float(x) for x in np.quantile(pl, [.05, .95])], matched_diff=float(np.mean(d)), matched_se=float(np.std(d, ddof=1) / len(d) ** .5), **hs)
def mean_ci(x, b=5):
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x)
    if n < 5: return dict(n=n, mean=float(x.mean()) if n else None)
    m = x[blocks(n, min(b, n), NB, np.random.default_rng(SEED))].mean(1); return dict(n=n, mean=float(x.mean()), ci90=[float(q) for q in np.quantile(m, [.05, .95])], p_pos=float((1 + (m <= 0).sum()) / (NB + 1)))
def by_class(e, col, raw):
    o = {}
    for f in [c for c in ("INFO", "SCHED", "FRESH", "MACRO", "REPEAT", "REGUL", "FORCED", "THIN", "FLOW", "NOID") if c in e] + ["ALL"]:
        q = e if f == "ALL" else e[e[f]]; o[f] = mean_ci(q[col]); o[f]["bp"] = float(1e4 * (q.s * q[raw]).mean()); o[f]["share_of_move"] = float((q.s * q[raw]).sum() / (q.z.abs() * q.sig).sum())
    return o

def btc_fwd(e, p, delay=5, hold=24):
    """log return from the open of minute (window end + delay) to the open 24 h later (hold hours)."""
    t0 = e.index + T("1h") + T(minutes=delay); t1 = t0 + T(hours=hold); a = p.o.reindex(t0).values; b = p.o.reindex(t1).values
    r = np.log(b / a); return pd.Series(rng.standard_t(4, len(e)) * e.sig * hold ** .5 / 2 ** .5 if FAKE else r, e.index)
def gold_fwd(e, g, hold=5, entry=1):
    i = e.i.values; o = np.log(g.open.values if entry == 1 else g.close.values); c = np.log(g.close.values); j = i + 1; k = i + hold
    r = np.where(k < len(c), c[np.minimum(k, len(c) - 1)] - o[j], np.nan); return pd.Series(rng.standard_t(4, len(e)) * e.sig * hold ** .5 / 2 ** .5 if FAKE else r, e.index)

def btc_rule(e, fund, r, mult=1.0, delay=5):
    side = np.where(e.INFO, e.s, np.where(e.FORCED | e.THIN, -e.s, 0)).astype(float); c = sim.ASSETS["btc"]
    cost = 2 * (c["fee"] + c["slip"] + c["vol_slip"] * e.sig * 24 ** .5) * mult; t0 = e.index + T("1h") + T(minutes=delay)
    f = np.array([fund[(fund.index > a) & (fund.index <= a + T("24h"))].sum() for a in t0]); net = side * (np.exp(r) - 1) - cost - side * f * (mult if mult > 1 else 1)
    return pd.Series(np.where(side != 0, net, np.nan), e.index), side
def gold_rule(e, r, mult=1.0):
    side = np.where(e.INFO, e.s, np.where(e.FLOW, -e.s, 0)).astype(float); c = sim.ASSETS["gold"]
    cost = 2 * (c["fee"] + c["slip"] + c["vol_slip"] * e.sig) * mult + 0 ; f = c["funding_assumed"] / 365 * 7
    return pd.Series(np.where(side != 0, side * (np.exp(r) - 1) - cost - side * f, np.nan), e.index), side

def overlay(asset, net, exit_day):
    """Rule P&L (full notional per trade, booked on the exit day) added at half size to the plain base rule, 2020-01..2025-06."""
    S = sim.Data(asset); px = S.px
    base = (np.nan_to_num(sim.mom(px, 30)) > 0).astype(float) if asset == "btc" else (np.nan_to_num(sim.sma(px, 50)) > np.nan_to_num(sim.sma(px, 200))).astype(float)
    vol = sim.ewvol(S.ret_known, 20, S.cfg["ppy"]); tgt = {"btc": .40, "gold": .10}[asset]; tgt = TARGET.get(asset, tgt)
    w = base * np.nan_to_num(np.clip(tgt / np.where(vol > 0, vol, np.nan), 0, 1)); R = sim.run(S, w)
    dd = pd.DatetimeIndex(pd.to_datetime([str(x) for x in S.days])); m = np.asarray(dd >= "2020-01-01"); b = pd.Series(R["net"], dd)[m]
    x = pd.Series(net.values, exit_day).dropna(); x = x.groupby(level=0).sum().reindex(b.index).fillna(0) * .5
    sh = lambda v: float(v.mean() / v.std() * 365 ** .5); X = np.c_[np.ones(len(b)), b.values]
    al = np.linalg.lstsq(X, x.values, rcond=None)[0]; bi = blocks(len(b), 20, 2000, np.random.default_rng(SEED))
    ab = np.array([np.linalg.lstsq(X[i], x.values[i], rcond=None)[0][0] for i in bi]) * 365
    ew = (1 + b).cumprod(); hold = pd.Series(np.nan_to_num(S.ret_exec) - S.funding_daily, dd)[m]; ex = float(np.mean(w[m]))
    return dict(base_sharpe=sh(b), combined_sharpe=sh(b + x), rule_sharpe=sh(x) if x.std() > 0 else None, corr=float(np.corrcoef(b, x)[0, 1]), alpha_per_year=float(al[0] * 365), alpha_ci90=[float(q) for q in np.quantile(ab, [.05, .95])],
                base_ann=float(b.mean() * 365), combined_ann=float((b + x).mean() * 365), buyhold_sharpe=sh(hold), buyhold_ann=float(hold.mean() * 365), exposure_matched_hold_ann=float(ex * hold.mean() * 365), avg_exposure=ex)
import importlib.util, re  # noqa: E402
_src = open(os.path.join(E.HERE, "..", "..", "v3", "unified", "u3.py")).read(); TARGET = eval(re.search(r"^TARGET\s*=\s*(\{.*?\}|dict\(.*?\))", _src, re.M | re.S).group(1))

def main():
    b, _, p = D.btc(); g, gd = D.gold(); R = {"fake": FAKE, "tests": {}, "classes": {}, "secondary": {}}
    f = pd.DataFrame(E.pit.series("b_btc_funding_8h_v")); fc = [c for c in f.columns if c not in ("t", "available_at")][0]; fund = pd.Series(f[fc].astype(float).values, pd.to_datetime(f.t, utc=True)).sort_index()
    b["fr"] = btc_fwd(b, p); b["y"] = b.s * b.fr / (b.sig * 24 ** .5); g["fr"] = gold_fwd(g, gd); g["y"] = g.s * g.fr / (g.sig * 5 ** .5)
    for k, (a, F0, sg, F, sel) in D.SPEC.items():
        e = b if a == "btc" else g; e = e[sel(e)]; R["tests"][k] = coef_test(e, F, sg, e.y)
    R["classes"] = {"btc": by_class(b, "y", "fr"), "gold": by_class(g, "y", "fr")}
    net, side = btc_rule(b, fund, b.fr); m = b.half.values; q = mean_ci(net)
    R["tests"]["B4"] = dict(status="run", **q, p=q.get("p_pos"), hit=float((net.dropna() > 0).mean()), half1=float(net[m == 1].mean()), half2=float(net[m == 2].mean()), cost_x2=float(btc_rule(b, fund, b.fr, 2)[0].mean()),
        follow=mean_ci(net[b.INFO]), fade=mean_ci(net[~b.INFO]), gross=float((side * (np.exp(b.fr) - 1))[side != 0].mean()))
    ng, sg_ = gold_rule(g, g.fr); q = mean_ci(ng); m = g.half.values
    R["tests"]["G3"] = dict(status="run", **q, p=q.get("p_pos"), hit=float((ng.dropna() > 0).mean()), half1=float(ng[m == 1].mean()), half2=float(ng[m == 2].mean()), cost_x2=float(gold_rule(g, g.fr, 2)[0].mean()),
        follow=mean_ci(ng[g.INFO]), fade=mean_ci(ng[~g.INFO]), gross=float((sg_ * (np.exp(g.fr) - 1))[sg_ != 0].mean()))
    # placebo for the rules: labels shuffled within half x vol tercile
    for k, e, lab, rule in (("B4", b, ["INFO", "FORCED", "THIN"], None), ("G3", g, ["INFO", "FLOW"], lambda x: gold_rule(x, x.fr)[0])):
        if k == "B4":
            t0 = b.index + T("1h") + T(minutes=5); ff = np.array([fund[(fund.index > a) & (fund.index <= a + T("24h"))].sum() for a in t0]); c = sim.ASSETS["btc"]; co = 2 * (c["fee"] + c["slip"] + c["vol_slip"] * b.sig.values * 24 ** .5)
            def rule(x):
                sd = np.where(x.INFO, x.s, np.where(x.FORCED | x.THIN, -x.s, 0)).astype(float); v = sd * (np.exp(x.fr.values) - 1) - co - sd * ff; return pd.Series(v[sd != 0])
        r = np.random.default_rng(SEED); ter = pd.qcut(e.sig, 3, labels=False).values * 2 + (e.half.values == 2); pl = []; x = e.copy(); V = e[lab].values
        for _ in range(2000):
            P = np.arange(len(e))
            for u in np.unique(ter): w = np.flatnonzero(ter == u); P[w] = r.permutation(w)
            x[lab] = V[P]; pl.append(np.nanmean(rule(x)))
        R["tests"][k]["placebo_p"] = float((1 + np.sum(np.array(pl) >= R["tests"][k]["mean"])) / 2001); R["tests"][k]["placebo_mean"] = float(np.mean(pl))
    day = lambda i: i.tz_localize(None).normalize()
    R["overlay"] = {"btc": overlay("btc", net, day(b.index + T("25h") + T("5min"))), "gold": overlay("gold", ng, pd.DatetimeIndex([gd.index[min(i + 5, len(gd) - 1)] for i in g.i]))}
    # secondary: delay, horizon, year, regime
    S = R["secondary"]; S["delay"] = {}; S["horizon"] = {}
    for dl in (1, 5, 15, 60):
        fr = btc_fwd(b, p, dl); y = b.s * fr / (b.sig * 24 ** .5); S["delay"][dl] = {k: {c: v for c, v in quick(b[D.SPEC[k][4](b)], D.SPEC[k][3], y).items()} for k in ("B1", "B2", "B3")}
        n2 = btc_rule(b, fund, fr, 1, dl)[0]; S["delay"][dl]["B4"] = mean_ci(n2)
    for hh in (1, 4, 24, 72):
        fr = btc_fwd(b, p, 5, hh); ok = b.index + T(hours=hh + 2) < E.CUT; y = (b.s * fr / (b.sig * hh ** .5)).where(ok); S["horizon"][f"btc_{hh}h"] = {k: quick(b[D.SPEC[k][4](b)], D.SPEC[k][3], y) for k in ("B1", "B2", "B3")}
    for hh in (1, 3, 5, 10):
        fr = gold_fwd(g, gd, hh); y = g.s * fr / (g.sig * hh ** .5); S["horizon"][f"gold_{hh}s"] = {k: quick(g, D.SPEC[k][3], y) for k in ("G1", "G2")}
    fr = gold_fwd(g, gd, 6, 0); y = g.s * fr / (g.sig * 5 ** .5); S["gold_enter_next_close"] = {k: quick(g, D.SPEC[k][3], y) for k in ("G1", "G2")}; S["gold_enter_next_close"]["G3"] = mean_ci(gold_rule(g, fr)[0])
    S["year"] = {"btc": {int(yy): {f_: [int(q[f_].sum()), float(q.y[q[f_]].mean())] for f_ in ("INFO", "FORCED", "THIN", "NOID")} | {"rule_net": float(net[q.index].mean())} for yy, q in b.groupby(b.index.year)},
                 "gold": {int(yy): {f_: [int(q[f_].sum()), float(q.y[q[f_]].mean())] for f_ in ("INFO", "FLOW", "NOID")} | {"rule_net": float(ng[q.index].mean())} for yy, q in g.groupby(g.index.year)}}
    S["regime"] = {}
    for a, e, F in (("btc", b, ("INFO", "FORCED", "THIN", "NOID")), ("gold", g, ("INFO", "FLOW", "NOID"))):
        vb = pd.qcut(e.sig, 3, labels=["lowvol", "midvol", "highvol"]); S["regime"][a] = {}
        for nm, mk in [(v, vb == v) for v in ("lowvol", "midvol", "highvol")] + [("with_trend", e.C_trend > 0), ("against_trend", e.C_trend < 0), ("up", e.s > 0), ("down", e.s < 0)]:
            S["regime"][a][nm] = {f_: [int((mk & e[f_]).sum()), float(e.y[mk & e[f_]].mean())] for f_ in F}
    wz = lambda y: y.clip(*y.quantile([.05, .95])); S["winsor"] = {k: quick((b if v[0] == "btc" else g)[v[4](b if v[0] == "btc" else g)], v[3], wz((b if v[0] == "btc" else g).y)) for k, v in D.SPEC.items()}
    # INFO without news coverage gaps; events that have archive coverage only
    S["btc_covered_only"] = {k: quick(b[b.covered & D.SPEC[k][4](b)], D.SPEC[k][3], b.y) for k in ("B1", "B2", "B3")}
    S["sd_check"] = {"btc_y_sd": float(b.y.std()), "gold_y_sd": float(g.y.std())}
    out = os.path.join(E.WM, "fake.json") if FAKE else os.path.join(D.OUT, "results.json"); json.dump(R, open(out, "w"), indent=1, default=float)
    if not FAKE: b.drop(columns=["title"]).to_csv(os.path.join(D.OUT, "btc_events.csv"), float_format="%.6g"); g.to_csv(os.path.join(D.OUT, "gold_events.csv"), float_format="%.6g")
    print(json.dumps(R["tests"], indent=1, default=float)); print(json.dumps(R["overlay"], indent=1, default=float))
def quick(e, F, y):
    y = y.reindex(e.index); ok = np.isfinite(y).values; e, y = e[ok], y[ok].values
    if e[F[0]].sum() < 5 or (~e[F[0]]).sum() < 5: return dict(n=len(e), n_class=int(e[F[0]].sum()))
    X = D.mat(e, F); b = np.array([ols1(X[i], y[i]) for i in blocks(len(y), 5, 1000, np.random.default_rng(SEED))])
    return dict(n=len(e), n_class=int(e[F[0]].sum()), coef=float(ols1(X, y)), ci90=[float(q) for q in np.quantile(b, [.05, .95])])
if __name__ == "__main__": main()
