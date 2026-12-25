"""Facts of MINT's rule on real markets against the fitted worlds; and the fit for Bitcoin and gold alone (description)."""
from model import *
import fit
P = fit.old(); O = {}
def tse(D):
    """error of the market-average Sharpe, whole quarters redrawn over all markets together (made-up worlds: over markets, they are independent)"""
    if not isinstance(D[0].index, pd.DatetimeIndex): m = np.array([x.mean() for x in D]); return float(m.std() / len(m) ** .5)
    n = np.array([len(x) for x in D]); X = pd.concat([x.groupby(x.index.to_period("Q")).sum() / len(x) for x in D], axis=1).fillna(0).mean(axis=1).values; j = np.random.default_rng(3).integers(0, len(X), (2000, len(X))); return float(X[j].sum(1).std())
def real_facts(L, K, vol):
    """L list of price series. One table: facts of the rule, trend minus hold Sharpe, by blocks of markets for an error."""
    o, h = [], []; F = []; K = dict(K, vol=vol); lv = []; rv = []; keep = []; dif = []; trs = []
    for s, _, _ in L:
        p = s.values.astype(float); r = np.r_[0., p[1:] / p[:-1] - 1][:, None]; r = np.where(np.isfinite(r), r, 0.)
        if len(r) < 700: continue
        v = vols(r); a, W = mintrule(r, v, K); b, _ = mintrule(r, v, K, sig=np.ones_like(r), brake=(9., 1.)); rv.append(r.std()); keep.append(table(r, W, a, K['ppy'])); dif.append(pd.Series(a[250:, 0] / max(a[250:].std(), 1e-9) - b[250:, 0] / max(b[250:].std(), 1e-9), s.index[250:])); trs.append(pd.Series(a[250:, 0] / max(a[250:].std(), 1e-9), s.index[250:])); sa, sb = sharpe(a, K["ppy"]) if a[250:].std() > 0 else 0., sharpe(b, K["ppy"]) if b[250:].std() > 0 else 0.; o.append(sa); h.append(sb); lv.append(np.log(np.maximum(v[100:], 1e-6)).std())
    f = lambda ix: facts_list([keep[i] for i in ix]); base = f(range(len(keep))); rng = np.random.default_rng(1); bs = [f(rng.integers(0, len(keep), len(keep))) for _ in range(30 if len(keep) > 3 else 1)]
    r = {k: [base[k], float(np.std([b[k] for b in bs]))] for k in base}; d = np.array(o) - np.array(h); A_ = K["ppy"] ** .5; r["hold_sharpe"] = [float(np.mean(h)), 0.]; r["trend_sharpe"] = [float(np.mean(o)), tse(trs) * A_]; r["trend_minus_hold"] = [float(d.mean()), tse(dif) * A_]; r["spread_log_vol"] = [float(np.mean(lv)), 0.]; r["yearly_vol"] = [float(np.median(rv) * K["ppy"] ** .5), 0.]; return r
def table(r, W, o, ppy):
    w = W[:, 0]; g = w * r[:, 0]; A = [(b - a, o[a:b + 1, 0].sum(), max(np.cumsum(g[a:b]).max(), 0), max(np.cumsum(g[a:b]).max(), 0) - g[a:b].sum()) for a, b in spells(w > 0)]; z = o[250:, 0]; z = (z - z.mean()) / max(z.std(), 1e-9); c = np.r_[0, np.cumsum(z)]; t = np.arange(61, len(z)); return np.array(A).reshape(-1, 4), (len(r) - 200) / ppy, float((z[t] * (c[t] - c[t - 60])).sum()), len(t)
def facts_list(Q):
    A = np.concatenate([q[0] for q in Q if len(q[0])]); w = A[:, 1] > 0; return dict(win_rate=float(w.mean()), days=float(A[:, 0].mean()), trades_a_year=float(len(A) / sum(q[1] for q in Q)), giveback_share=float(A[w, 3].sum() / A[w, 2].sum()), win_over_loss=float(A[w, 1].mean() / -A[~w, 1].mean()), memory_1_60=sum(q[2] for q in Q) / sum(q[3] for q in Q))
def world_facts(K, vol, st, m, yrs, n=80):
    K = dict(K, vol=vol); r, D = world(K, *st, m, yrs=yrs, n=n, seed=5, vol=vol); return real_facts([(pd.Series(np.cumprod(1 + r[:, i])), 0, 0) for i in range(n)], K, vol)
C = [v for v in P.values() if v[2] == "coin"]; F = [v for v in P.values() if v[2] != "coin"]; b = pd.read_parquet(f"{RAW}/dd/btc6.parquet").px; b = b[(b.index.hour == 0) & (b.index < END)]; g = gold_long(); g = g.px[g.dec]
O["real coins"] = real_facts(C, COIN, 1.); O["real other"] = real_facts(F, GOLD, .2); O["real bitcoin"] = real_facts([(b, 0, 0)], COIN, .6); O["real gold"] = real_facts([(g, 0, 0)], GOLD, .15)
vc, vo = O["real coins"]["yearly_vol"][0], O["real other"]["yearly_vol"][0]
for st, m in ((("W", 20, 0.), .3), (("W", 20, 1.), .3), (("W", 20, 1.5), .3), (("W", 40, 1.5), .3), (("S", 40, 1.), .3), (("W", 20, 2.), .3), (("W", 20, 3.), .3)): O[f"coin world {st} mean {m}"] = world_facts(COIN, vc, st, m, 4)
for st, m in ((("W", 80, 0.), .27), (("W", 80, .25), .27), (("W", 80, .5), .27), (("S", 160, .25), .27), (("W", 80, 1.), .27)): O[f"other world {st} mean {m}"] = world_facts(GOLD, vo, st, m, 20)
for st, m in ((("W", 20, 0.), 1.2), (("W", 20, 1.), 1.2), (("W", 40, 2.), 1.2), (("S", 80, 2.), 1.2), (("W", 40, 3.), 1.2)): O[f"bitcoin world {st} mean {m}"] = world_facts(COIN, .6, st, m, 10)
for st, m in ((("W", 80, 0.), .7), (("W", 80, .5), .7)): O[f"gold world {st} mean {m}"] = world_facts(GOLD, .15, st, m, 20)
T = pd.DataFrame({k: {q: f"{x[0]:.2f}({x[1]:.2f})" for q, x in v.items()} for k, v in O.items()}).T; print(T.to_string())
for nm, s, ppy in (("bitcoin", b, 365), ("gold", g["1990":], 252)):
    x = fit.scaled(s.values.astype(float)); x = x / x.std(); y = s.index[100:].year.values.astype(np.int64) - 1980; o = fit.grid([(nm, x, y, ppy)], .4, .5, "W", [0.]); q = fit.best(o); O[nm + " alone W"] = q; print(nm, {k: v for k, v in q.items() if k not in ("profile", "draws")}); print(pd.DataFrame(q["profile"], fit.HL, fit.SP).round(1).to_string())
save("validity", O)
