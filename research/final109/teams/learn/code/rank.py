"""Test C: four clues used to rank shares of the same group in the same week, traded cheaply. Settings picked on the used sets, then frozen and opened on the new ones."""
from base import *
from sklearn.linear_model import Ridge
M = pd.read_pickle(f"{W_}/models.pkl"); W = M["W"]; t05 = T0(CUT); O = {}; wk = np.arange(len(WED))
P0 = pd.read_parquet(f"{RAW}/income/pool.parquet"); P0 = P0[P0.kind == "other"]; PR = "vol vol_ratio r7 r30 r90 r200 above200 from_high bench90 group".split(); print("old trades from", P0.t0.min(), len(P0))
def rev(nm, p):
    """REV1-SIZE's score for every share in a 30-day uptrend. Clues that are equal for all shares of a week cancel in a ranking and are left out of the sum. 2005 on: weights from trades closed before each January; old years: weights of 2005 to 2025."""
    c = daily(nm)["P"][list(p["m"])].astype(float); c = c.reindex(pd.date_range(c.index[0], c.index[-1])).ffill(limit=10); l = np.log(c); r = l.diff(); s = r.rolling(30, min_periods=25).std().clip(lower=1e-4); a = lambda x: x.reindex(WED, method="ffill", tolerance=5 * D).values.astype("float32"); X = [a(np.log(s)), a(np.log(s / r.rolling(365, min_periods=150).std().clip(lower=1e-4)))] + [a((l - l.shift(n)) / (s * n ** .5)) for n in (7, 30, 90, 200)] + [a((l - np.log(c.rolling(200, min_periods=150).mean())) / (s * 14)), a((l - np.log(c.rolling(365, min_periods=150).max())) / (s * 14))]; X = np.stack(X, 2); on = a((l > l.shift(30)).astype(float)) > 0; F = np.full(on.shape, np.nan)
    for yr in range(1994, 2026):
        tr = P0[P0.t1 < pd.Timestamp(f"{yr}-01-01")] if yr >= 2005 else P0[P0.t0 >= "2005"]; q = tr[PR].astype(float); mu, sd = q.mean().fillna(0), q.std().fillna(1) + 1e-9; co = Ridge(300.).fit(((q - mu) / sd).clip(-3, 3).fillna(0).values, np.clip(tr.y, -4, 4)).coef_[:8]; k = WED.year == yr; F[k] = np.nan_to_num(((X[k] - mu.values[:8]) / sd.values[:8]).clip(-3, 3)) @ co
    return np.where(p["live"] & on & np.isfinite(X[..., 5]), F, np.nan)
def turnover(nm, p): V = daily(nm)["V"][list(p["m"])]; V = V.where(V > 0) * daily(nm)["P"][list(p["m"])]; return np.where(p["live"], np.log(V.rolling(5, min_periods=3).mean() / V.rolling(126, min_periods=80).mean()).reindex(WED, method="ffill", tolerance=5 * D).values, np.nan)
CL_ = {"U-MIND": lambda nm, p: apply(p, W["monthly"]), "S2-CLUES": lambda nm, p: np.where(p["live"], -p["X"][..., CL.index("w1")], np.nan), "DIR-H2": turnover, "REV1-SIZE": rev}
def score(p, F):
    H = np.full(F.shape, np.nan); X = pd.DataFrame(F).replace([np.inf, -np.inf], np.nan)
    for u in np.unique(p["g"]): j = p["g"] == u; a = X.loc[:, j]; H[:, j] = a.sub(a.mean(axis=1), axis=0).div(a.std(axis=1), axis=0).where(a.notna().sum(axis=1) >= 8).clip(-2.5, 2.5).values
    return H
def trade(p, H, s, band, i, cm=1., lend=.01, extra=None, dead=None):
    """Weekly net of a long and short book. The holding (in units of risk) moves to its target only when it is more than `band` away. Returns net, turnover."""
    Z = pd.DataFrame(H).rolling(s, min_periods=1).mean().values if s > 1 else H; ok = p["live"] & np.isfinite(H); k = .10 / 252 ** .5 / np.maximum(np.nan_to_num(p["v"], nan=.02), .004); h = np.zeros(H.shape[1]); wold = np.zeros(H.shape[1]); x = np.full(len(H), np.nan); tn = gr = 0.; R = np.nan_to_num(p["ret"])
    for t in range(i.start, i.stop):
        z = np.where(ok[t], Z[t], 0.); h = np.where(~ok[t], 0., np.where(np.abs(z - h) > band, z, h)); w = np.where(h == 0, 0., np.where(wold == 0, h * k[t], wold)); w = np.where((h * k[t] - w) != 0, np.where(np.abs(h * k[t] / np.where(w == 0, 1, w) - 1) > .25, h * k[t], w), w); w = np.clip(w, -1.5, 1.5); n = ok[t].sum(); dw = np.abs(w - wold)
        if n >= 8: x[t] = ((w * R[t]).sum() - (dw * p["cost"]).sum() * cm - lend / 52 * np.maximum(-w, 0).sum() + (0. if dead is None else (w * dead[t]).sum())) / n; tn += dw.sum() / n; gr += np.abs(w).sum() / n
        wold = w * (1 + R[t]) if False else w
    return x, 52 * tn / max(gr, 1e-9)
def join(L): L = [x / np.nanstd(x) for x in L if np.isfinite(x).sum() > 100]; return np.nanmean(np.stack(L, 1), 1)
HH = {}
for c, f in CL_.items():
    for nm in SETS: p = pan(nm); HH[c, nm] = score(p, f(nm, p))
i1, i0 = span("new years"), span("old years"); tag = lambda q: f"{q['sr']:+.2f} ({q['se']:.2f}) p {q['p']:.3f}"
for c in CL_:
    G = {(s, bd): SR(join([trade(pan(n), HH[c, n], s, bd, i1)[0] for n in ("new", "new4")])) for s in (1, 4, 13) for bd in (0., .5, 1., 1.5)}; s, bd = max(G, key=G.get); r = O[c] = dict(picked=[s, bd], used_sets_net=G[s, bd], grid={f"{a}|{z}": v for (a, z), v in G.items()}); bk = lambda sets, i, **k: join([trade(pan(n), HH[c, n], s, bd, i, **k)[0] for n in sets]); N = ("us", "land")
    r["PRIMARY"] = alone(bk(N, i1)); r["gross"] = alone(bk(N, i1, cm=0., lend=0.)); r["doubled"] = alone(bk(N, i1, cm=2., lend=.02)); r["halves"] = [alone(bk(N, i1)[a:z]) for a, z in ((t05, T0("2015-01-07")), (T0("2015-01-07"), None))]; r["old years, all sets"] = alone(bk(SETS, i0)); r["old years doubled"] = alone(bk(SETS, i0, cm=2., lend=.02)); r["old years, new sets only"] = alone(bk(N, i0)); r["all sets 2005 on"] = alone(bk(SETS, i1)); r["each"] = {n: alone(bk((n,), i1)) for n in SETS}; r["turnover_a_year"] = {n: trade(pan(n), HH[c, n], s, bd, i1)[1] for n in SETS}
    DD = {}
    for n in SETS: p = pan(n); L = np.log(daily(n)["P"][list(p["m"])]).ffill(limit=5); dn = ((L - L.shift(252)) < np.log(.7)).astype(float).reindex(WED, method="ffill", tolerance=5 * D).values > 0; dn &= p["live"]; DD[n] = np.where(dn, (.01 / 52 * p["live"].sum(1) / np.maximum(dn.sum(1), 1))[:, None] * -.70, 0.)
    r["failures charged"] = alone(join([trade(pan(n), HH[c, n], s, bd, i1, dead=DD[n])[0] for n in N])); y = {n: (lambda p: p["y"] - pd.DataFrame(p["y"]).T.groupby(p["g"]).transform("mean").T.values)(pan(n)) for n in SETS}; r["links"] = {f"{n} {k}": link(np.where((wk >= a)[:, None] & (wk < z)[:, None], HH[c, n], np.nan), y[n]) for n in SETS for k, a, z in (("2005 on", t05, 9999), ("old years", i0.start, t05))}
    print(f"\n{c}: picked average of {s} weeks, band {bd}; used sets {G[s, bd]:+.2f}; PRIMARY {tag(r['PRIMARY'])} | gross {r['gross']['sr']:+.2f} x2 {r['doubled']['sr']:+.2f} failures {r['failures charged']['sr']:+.2f} | halves", [tag(q) for q in r["halves"]], "| old years", tag(r["old years, all sets"]), "x2 %+.2f" % r["old years doubled"]["sr"], "| each", {n: tag(q) for n, q in r["each"].items()}, "turnover", {n: round(v, 1) for n, v in r["turnover_a_year"].items()}, "links", {k: sl(q) for k, q in r["links"].items() if k.split()[0] in ("us", "land")}, flush=True)
    pd.to_pickle({"net": bk(N, i1), "x2": bk(N, i1, cm=2., lend=.02), "gross": bk(N, i1, cm=0., lend=0.), "all": bk(SETS, i1)}, f"{W_}/rank_{c}.pkl")
save("rank", O)
