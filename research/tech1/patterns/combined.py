"""TECH-1 amendment 3: the picture reader on Bitcoin and gold, and combined MINT. usage: combined.py fit | money"""
import sys
from picture import *
if sys.argv[1] == "fit":
    P, G = data(); Z = {k: v for k, v in raw().items()}; k = split(P, "practice").values; ok = (P.i.values >= 260) & P.liquid.values & np.isfinite(P.ya.values); a = np.flatnonzero(k & ok); day = P.date.values.astype("datetime64[D]").astype(int); a = a[(day[a] + pd.factorize(P.m.values[a])[0]) % 5 == 0]; y = P.ya.values.clip(-3, 3); t = np.flatnonzero(split(P, "target").values & (P.i.values >= 60)); s = a[::10]; W = [train(Z, a, y[a], seed=q, ep=3) for q in range(2)]; f = lambda e: np.mean([score(Z, e, w) for w in W], 0)
    np.savez(f"{R}/picture_weights.npz", **{f"{q}_{n}": np.asarray(v) for q, w in enumerate(W) for n, v in w.items()}); ref = np.sort(f(s)); sc = f(t); P.iloc[t][["m", "kind", "date", "c", "vol", "y10"]].assign(score=sc, rank=2 * np.searchsorted(ref, sc) / len(ref) - 1).to_parquet(f"{R}/picture_target.parquet"); print(len(a), len(t))
else:
    sys.argv = ["money.py"]; exec(open("money.py").read().split("def add(")[0]); from study import boot, holm; T = pd.read_parquet(f"{Rr}/picture_target.parquet"); O = json.load(open("out/money.json"))
    exec("def rec" + open("money.py").read().split("def rec")[1].split("\nO = ")[0]); L = {}
    from context import link
    for g, q in T.groupby("kind"): q = q[q.date >= "2015-01-01"]; L[g] = dict(link=link(q.score.values, q.y10.values, q.date.dt.strftime("%Y%m").values, 4000), average_rank=float(q["rank"].mean()))
    O["picture reader on every day"] = L
    def pos(kind, H): q = T[T.kind == kind].set_index("date").sort_index(); tv, ppy, c = (.4, 365, .001) if kind == "btc" else (.12, 252, .0005); w = .25 * q["rank"].rolling(H).mean().fillna(0) * np.minimum(tv / (q.vol * ppy ** .5), 1.); lag = 1 if kind == "btc" else 2; r = np.expm1(q.c.diff()).fillna(0); return (w.shift(lag).fillna(0) * r - c * w.shift(lag - 1).diff().abs().fillna(0)).reindex(X.index).fillna(0)
    for H in (10, 5, 20): u, v = pos("btc", H), pos("gold", H); y = X.best + .5 * u + .5 * v; O[f"combined (picture reader), {H} days"] = dict(**rec(y), test=eqgain(X.best, y), since_2023=eqgain(X.best["2023":], y["2023":]), bitcoin_only=eqgain(X.best, X.best + .5 * u)["gain"], gold_only=eqgain(X.best, X.best + .5 * v)["gain"], own_sharpe=[float(z.mean() / z.std() * 365 ** .5) for z in (u, v)])
    h = holm({k: O[k]["test"]["p"] for k in O if isinstance(O[k], dict) and "test" in O[k] and " 5 " not in k and " 20 " not in k}); [O[k].__setitem__("holm", v) for k, v in h.items()]; S.save("money", O); print(json.dumps({k: v for k, v in O.items() if "picture" in k}, indent=0, default=lambda q: round(float(q), 4))); print(h)
