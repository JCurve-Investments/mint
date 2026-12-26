"""Past days only (January 2020 to June 2025, not used by the paper tests): the Bitcoin-only and gold-only accounts of early.py on Round IV's world.
Needs /tmp/past (research/round4/final with its data). usage: replay_views.py [write]   write: saves past.json"""
import datetime as dt, json, os, sys
sys.path[:0] = ['/tmp/past/research/round4/final/code', os.path.dirname(os.path.abspath(__file__))]
import numpy as np, pandas as pd  # noqa: E402
import eng as G  # noqa: E402
import early as E  # noqa: E402
C, F, X = E.C, E.F, E.X
S = '2019-12-01'
per = E.Period('official')
d0 = G.DAYS.get_loc(pd.Timestamp(S))


def score(rows, start=S):
    x = pd.Series([float(r["return"]) for r in rows], pd.date_range(start, periods=len(rows)))[G.A:G.Z]
    e = np.cumprod(1 + x.values)
    return dict(ret=G.cagr(x), fall=G.fall(x), end=10000 * e[-1], x=x)


def days(M, I):
    D = []
    for d in range(d0, G.ND):
        s = 24 * d
        f = lambda v: [float(z) for z in v]  # noqa: E731
        day = str(C.START + dt.timedelta(d - d0))
        D.append(dict(day=day, price=f(M.p[s:s + 25]), contract=f(M.p[s:s + 25]), high=f(M.H[s:s + 24]), low=f(M.L[s:s + 24]), funding=float(M.fund[d]), bill=float(M.ir[d]), size=f(I.wb[4 * d:4 * d + 4]), vol=f(I.vb[4 * d:4 * d + 4]), gap=[None] * 4,
                      gold=[[day, float(I.pg[d]), float(I.wg[d])]] if I.ses[d] else [], crash=float(M.kd[d]) * .10, notes=[], best_mint=0.))
    D[0]["gold_before"] = ["", float(I.pg[d0 - 1]), float(I.wg[d0 - 1])]
    return D


def best(M, I):
    """FWD-V1's own arithmetic, vectorised: Bitcoin half and gold half, each on its own dollar."""
    p = M.p[::6]
    f = np.repeat(M.fund, 4) / 1460
    six = I.wb * (p[1:] / p[:-1] - 1) - (I.wb - .75) * f - .01 / 1460 - np.abs(np.diff(I.wb, prepend=0)) * (.0008 + .02 * I.vb)
    b = six.reshape(-1, 4).sum(1)
    rg, g0 = np.r_[0, I.pg[1:] / I.pg[:-1] - 1], np.r_[0, I.wg[:-1]]
    g = g0 * rg - np.abs(I.wg - g0) * (.0032 + .02 * I.vg) + (1 - g0) * M.ir
    return {k: pd.Series(v, G.DAYS)[G.A:G.Z] for k, v in dict(bitcoin=b, gold=g, combined=.5 * b + .5 * g).items()}


def core(M, I):
    dv, f16, _ = G.ny(M)
    real = [x.date() for x in G.DAYS]
    a = 331
    keep = C.START, X.START, X.half
    C.START = X.START = real[a]
    X.half = lambda d: False
    ib, gl = f16 / 1000 * np.exp(-.0025 / 365 * np.arange(G.ND)), I.pg / 10 * np.exp(-.001 / 365 * np.arange(G.ND))
    w = pd.Series(np.where(I.ses, I.wg, np.nan)).ffill().fillna(0).values
    D = [dict(day=str(real[d]), ny15=float(dv[d]), ny16=float(f16[d]), px=dict(IBIT=[float(ib[d]), 0., 1.], GLDM=[float(gl[d]), 0., 1.]) if X.nyse(real[d]) and I.ses[d] else {}, future=None, bill=float(M.ir[d] * 365 + .0025), gold=[float(w[d]), .01], crash=0., notes=[], best_mint=0.) for d in range(a, G.ND)]
    D[0]["warm"] = dict(ny=[(str(real[d]), float(dv[d]), float(f16[d])) for d in range(a - 330, a)], premium=[])
    o = {v: score([r for r, _ in E.core_rows(per, D, v)], G.DAYS[a]) for v in ("bitcoin", "gold")}
    C.START, X.START, X.half = keep
    return o


out = {}
for fu in (.03, "real"):
    M = G.world(fu)
    old, new, ev = G.inputs(M), G.inputs(M, True), G.inputs(M, True, True)
    R = {E.BEST: {k: dict(ret=G.cagr(x), fall=G.fall(x), end=10000 * np.prod(1 + x.values), x=x) for k, x in best(M, old).items()}}
    for name, I in ((E.MINT, old), (C.GROWTH, new), (C.FULL, ev)):
        D, R[name] = days(M, I), {}
        for view in E.VIEWS:
            rows = [r for r, _ in E.trend_rows(per, name, view, D)]
            z = R[name][view] = score(rows)
            z["least_cash"], z["closed"] = min(float(r["free_cash"]) for r in rows), sum(int(r["closed_by_exchange"]) for r in rows)
    R[C.CORE] = core(M, new)
    x = pd.Series(M.p[24::24] / M.p[:-24:24] - 1, G.DAYS)[G.A:G.Z]
    g = pd.Series(np.r_[0, old.pg[1:] / old.pg[:-1] - 1], G.DAYS)[G.A:G.Z]
    R["hold"] = {k: dict(ret=G.cagr(v), fall=G.fall(v), end=10000 * np.prod(1 + v.values), x=v) for k, v in dict(bitcoin=x, gold=g).items()}
    out[fu] = R
    print("\nfunding", fu)
    for n, V in R.items():
        print(f"{n:45s}" + "  ".join(f"{k}: {z['ret']:6.2f} / {z['fall']:5.2f} ${z['end']:.0f}" + (f" cash {z['least_cash']:.3f} closed {z['closed']}" if "closed" in z else "") for k, z in V.items()))
if sys.argv[1:] == ["write"]:
    past = {v: {E.IDS[n]: dict(return_pct=round(z[v]["ret"], 1), fall_pct=round(z[v]["fall"], 1), period="January 2020 to June 2025", note="Simulated on past prices with 3% yearly funding, for this market alone. The rules were designed on much of the same history, so expect less from new days.")
                for n, z in out[.03].items() if n in E.IDS} for v in ("bitcoin", "gold")}
    json.dump(past, open(f"{E.HERE}/past.json", "w"), indent=1)
