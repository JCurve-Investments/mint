"""SCALE-1 (PREREG_SCALE1.md). Needs ENGINE_ROOT and TRY=3. usage: scale1.py <dir with coins.parquet and etf.json>"""
import json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ["TRY"] = "3"; sys.path.insert(0, os.path.join(HERE, "..", "v1"))
import final as Z
V, F = Z.V, Z.F; ann = 365 ** .5; RULES = ("A0", "T", "P"); base = V.signal


def signal(rule, asset, px, dec=None):
    """Version 1's signal, at half size until the rise has lasted 10 decision days (T) or risen one normal 10-day move (P)."""
    s = base("A0", asset, px)
    if rule == "A0": return s
    N, D = px.shape; dec = np.ones_like(px, bool) if dec is None else dec; out = s.copy()
    r = np.diff(np.log(px), axis=1, prepend=np.log(px[:, :1])); on = np.zeros(N, bool); age = np.zeros(N); p0 = np.ones(N); hurdle = np.zeros(N); full = np.zeros(N, bool); v = np.zeros(N); n = np.zeros(N); Q = np.zeros((N, 60)); ar = np.arange(N)
    for i in range(D):
        d = dec[:, i]; k = (n % 60).astype(int); Q[ar, k] = np.where(d, r[:, i] ** 2, Q[ar, k]); n += d; v = np.sqrt(Q.sum(1) / np.clip(n, 1, 60))
        a = s[:, i] > 0; new = a & ~on; age = np.where(new, 0, age + (d & a)); p0 = np.where(new, px[:, i], p0); hurdle = np.where(new, v * 10 ** .5, hurdle); full = np.where(new, False, full)
        full |= a & ((age >= 10) if rule == "T" else (np.log(px[:, i] / p0) >= hurdle)); out[:, i] = np.where(a & ~full, .5, s[:, i]); on = a
    return out


DEC = {}
V.signal = lambda rule, asset, px: signal(rule, asset, px, DEC.get(asset))


def leg(asset, px, dec, fund, ir, rule, cm=1.0, **k):
    DEC[asset] = dec; return V.leg(asset, px, dec, fund, ir, rule, cm, on_change=rule != "A0", **k)


def account(P, rb, rg, cm=1.0):
    k = Z.NEW; pb, pg = 100 * np.cumprod(1 + P["rb"], 1), 100 * np.cumprod(1 + P["rg"], 1); low = P["low"]
    nb = leg("btc", pb, P["db"], P["fb"] * low, P["ir"], rb, cm, **k)[1]; ng = leg("gold", pg, P["dg"], P["fg"], P["ir"], rg, cm, **k)[1]
    return .5 * F.realised("btc", nb, P["db"]) + .5 * F.realised("gold", ng, P["dg"])


sharpe = lambda x: x.mean(-1) / x.std(-1) * ann
gain = lambda a, b: 100 * (sharpe(b) - sharpe(a)) * a.std(-1) * ann
dd = lambda x: round(100 * float(F.maxdd(np.asarray(x)[None])[0]), 1)


def coins(rd):
    """Daily net P&L of the equal-part book under each rule; same universe and gap handling as COINS-1."""
    A = pd.read_parquet(f"{rd}/coins.parquet"); assert A.date.max() <= pd.Timestamp("2025-06-30"); A = A.sort_values(["s", "date"]); k = (A.groupby("s").date.diff().dt.days >= 3).groupby(A.s).cumsum(); A["s"] = A.s + k.map(lambda i: f"#{i}" if i else "")
    q = A.pivot(index="date", columns="s", values="qv"); med = q.rolling(90, min_periods=90).median(); age = q.notna().cumsum(); days = pd.date_range("2018-01-01", "2025-06-30"); W = pd.DataFrame(0.0, days, q.columns)
    for m in pd.date_range("2018-01-01", "2025-06-01", freq="MS"):
        p = m - pd.Timedelta(days=1); v = med.loc[p].where((age.loc[p] >= 200) & q.loc[p].notna()).dropna().nlargest(30); W.loc[(days >= m) & (days < m + pd.offsets.MonthBegin(1)), v.index] = 1 / max(len(v), 1)
    old = dict(F.CFG["btc"]); F.CFG["btc"].update(fee=.0005, slip=.001); N = {r: {} for r in RULES}
    for s, g in A.groupby("s"):
        ix = pd.date_range(g.date.iloc[0], g.date.iloc[-1])
        if len(ix) < 200 or W[s].sum() == 0: continue
        c = g.set_index("date").c.reindex(ix).ffill().values[None]; dec = np.ones_like(c, bool)
        for r in RULES: N[r][s] = pd.Series(F.realised("btc", leg("btc", c, dec, np.full_like(c, .03 / 365), 0 * c, r, band=.2, cap=.85)[1], dec)[0], ix)
    F.CFG["btc"].update(old); return {r: (pd.DataFrame(N[r]).reindex(days).fillna(0) * W.reindex(columns=N[r].keys())).sum(axis=1) for r in RULES}


def funds(rd):
    D = json.load(open(f"{rd}/etf.json")); N = {r: {} for r in RULES}; L = {}
    for k, v in D.items():
        c = pd.Series({pd.Timestamp(a): b for a, b in v}).sort_index(); assert c.index[-1] <= pd.Timestamp("2025-06-30"); p = c.values[None]; dec = np.ones_like(p, bool); L[k] = pd.Series(1.0, c.index[200:])
        for r in RULES:
            H, n, _, _ = leg("gold", p, dec, 0 * p, 0 * p, r, gold_spot=True, band=.2, cap=.9); n = n - H * .02 / 252; N[r][k] = pd.Series(F.realised("gold", n, dec)[0], c.index)
    L = pd.DataFrame(L).sort_index(); L = L[L.index >= "2001-01-01"].notna().astype(float); L = L.div(L.sum(axis=1), axis=0); return {r: (pd.DataFrame(N[r]).reindex(L.index).fillna(0) * L).sum(axis=1) for r in RULES}


def score(a, b, ppy):
    x, y = a.values, b.values; k = (ppy / 365) ** .5; g = lambda u, v: gain(u, v) * k * k; yr = a.index.year.values; G = g(x, y); Y = {int(t): round(float(g(x[yr == t], y[yr == t])), 2) for t in np.unique(yr)}; best = max(Y, key=Y.get); L = round(91 * ppy / 365); T = len(x)
    j = np.random.default_rng(93).integers(0, T - L, (10000, T // L + 1)); bo = np.array([g(x[i], y[i]) for i in ((s[:, None] + np.arange(L)).ravel()[:T] for s in j)]); an = lambda z: round(100 * float(np.prod(1 + z) ** (ppy / T) - 1), 2)
    return dict(gain=round(float(G), 2), se=round(float(bo.std()), 2), p=float((bo - bo.mean() >= G).mean()), smallest_reliable=round(2.5 * float(bo.std()), 2), years=Y, years_better=f"{sum(v > 0 for v in Y.values())}/{len(Y)}", without_best_year=round(float(g(x[yr != best], y[yr != best])), 2), sharpe=[round(float(sharpe(z)) * k, 2) for z in (x, y)], per_year=[an(x), an(y)], worst_fall=[dd(x), dd(y)])


COMBO = {"v1": ("A0", "A0"), "btc T": ("T", "A0"), "btc P": ("P", "A0"), "gold T": ("A0", "T"), "gold P": ("A0", "P")}


def job(a):
    src, nm = a; W = Z.WK[src]; P = V.world(W, nm, 2000, dict(recent=9301, full=9302)[src]); P["low"] = .03 / (W["fb"].mean() * 365); return src, nm, {k: V.stats(dict(acc=account(P, *c, 2. if nm == "costs x2" else 1.), cost=np.zeros((1, V.W0 + 1)), fund=np.zeros((1, V.W0 + 1)))) for k, c in COMBO.items()}


if __name__ == "__main__":
    P = {k: v.reshape(1, -1) for k, v in Z.WK["full"].items()}; P["low"] = Z.LOW; k = next(i for i, d in enumerate(Z.Db.days) if i > 5 and d.weekday() == 0); days = pd.DatetimeIndex(pd.to_datetime(Z.Db.days[k:k + P["rb"].shape[1]])); i = (days >= "2015-07-01") & (days <= "2025-06-30")
    h = {n: account(P, *c)[0] for n, c in COMBO.items()}; chk = Z.run({q: v for q, v in P.items() if q != "low"}, "v1_low", Z.LOW)["acc"][0]; assert np.allclose(h["v1"], chk); ir = P["ir"][0][i]
    home = {n: dict(gain=round(float(gain(h["v1"][i] - ir, x[i] - ir)), 2), per_year=round(100 * float(np.prod(1 + x[i]) ** (365 / i.sum()) - 1), 1), worst_fall=dd(x[i])) for n, x in h.items()}
    with Pool(4) as p: WR = p.map(job, [(s, n) for s in ("recent", "full") for n in V.ECON], chunksize=1)
    B = {"btc": (coins(sys.argv[1]), 365), "gold": (funds(sys.argv[1]), 252)}; R = {f"{a} {r}": score(x["A0"], x[r], n) for a, (x, n) in B.items() for r in ("T", "P")}; m = 0
    for j, r in enumerate(sorted(R.values(), key=lambda r: r["p"])): m = max(m, min(1, r["p"] * (4 - j))); r["holm"] = round(m, 4)
    FL = "flat mean-reverting year"
    for n, r in R.items():
        b, t = map(int, r["years_better"].split("/")); r["home"] = home[n]; r["worlds"] = dict(within20_lowest=min(w[n]["within20"] for _, _, w in WR), flat={s: [w["v1"]["median"], w[n]["median"]] for s, e, w in WR if e == FL}, history={s: [w["v1"]["median"], w[n]["median"]] for s, e, w in WR if e == "as history"}, medians_higher=f"{sum(w[n]['median'] > w['v1']['median'] for _, _, w in WR)}/{len(WR)}")
        r |= dict(M1=r["gain"] > 0 and r["holm"] < .05, M2=b >= .6 * t and r["without_best_year"] > 0, M3=home[n]["gain"] >= 0, M4=r["worlds"]["within20_lowest"] >= 95 and all(q[1] > q[0] for q in r["worlds"]["flat"].values())); r["pass"] = all(r[f"M{q}"] for q in range(1, 5))
    out = dict(home_v1=home["v1"], v1_within20_lowest=min(w["v1"]["within20"] for _, _, w in WR), tests=R); json.dump(out, open(f"{HERE}/out/scale1.json", "w"), indent=1, default=str); print(json.dumps(out, default=str, indent=0))
