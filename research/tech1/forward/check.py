"""Checks before launch, on data up to June 2025 only: (1) live code = study code, (2) the judge finds the known past result, (3) false-alarm rate. Needs the study's files in E8_RAW, jax and pandas."""
import os, sys, numpy as np, pandas as pd
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + "/../patterns"]
import reader, evaluate
R = os.environ["E8_RAW"] + "/tech1"; D = pd.read_parquet(f"{R}/yahoo.parquet"); D = D[D.date < "2025-07-01"]; G = {m: g.sort_values("date") for m, g in D.groupby("m")}; P = pd.read_parquet(f"{R}/panel.parquet", columns=["m", "date", "i", "vol", "y10"]); Z = np.load(f"{R}/bars.npz"); w = np.load(f"{reader.HERE}/weights.npz"); K = reader.markets(); g = np.random.default_rng(0)
def live(m, d):
    x = G[m]; x = x[(x.date <= d) & (x.date > d - pd.Timedelta(days=230))]; return reader.prepare(*(x[k].values.astype(float) for k in ("o", "h", "l", "c", "v", "adj")))
import jax.numpy as jnp
from picture import fwd, pics
P["row"] = np.arange(len(P)); S = P[P.m.isin([k[0] for k in K]) & (P.i >= 260) & (P.date >= "2015-01-01")]; T = S.iloc[g.choice(len(S), 1500, replace=False)]; A = {k: Z[k] for k in Z.files}; old = pics(A, T.row.values); f = np.mean([np.asarray(fwd({k[2:]: jnp.asarray(w[k]) for k in w.files if k[0] == n}, old)) for n in "01"], 0); Q = [live(m, d) for m, d in zip(T.m, T.date)]; ok = np.array([q is not None for q in Q]); new = np.array([reader.paint(*q[:4]) for q in Q if q is not None])
s = reader.score(new); print("net alone, largest difference:", np.abs(reader.score(old) - f).max()); print("pictures identical:", (new == old[ok]).all((1, 2)).mean(), "of", ok.sum(), "usable of", len(T)); print("score link live v study:", np.corrcoef(s, f[ok])[0, 1], "| volatility ratio, 1% and 99%:", np.percentile(np.array([q[4] for q in Q if q is not None]) / T.vol.values[ok], [1, 99]))
if __name__ == "__main__" and "judge" in sys.argv:
    S = S[S.date.dt.weekday == 2]; S = S.assign(s=np.concatenate([reader.score(pics(A, S.row.values[a:a + 4000])) for a in range(0, len(S), 4000)])); kind = dict(K); W, B = {}, {}
    for m, x in G.items():
        if m in kind: t = x.date.dt.tz_localize("UTC").astype("int64").values; t = t // (10 ** 9 if t[0] > 10 ** 14 else 1); B[m] = [[a + 14 * 3600 + 1800, d.date(), *y] for a, d, y in zip(t, x.date, x[["o", "h", "l", "c", "v", "adj"]].values)]; B[m] = (B[m], {str(b[1]): i for i, b in enumerate(B[m])})
    Y = {}
    for r in S.itertuples():
        d = str(r.date.date()); b, ix = B[r.m]; i = ix.get(d)
        if i is None or i + 1 >= len(b): continue
        nx = b[i + 1]; q = nx[2] * nx[7] / nx[5]; x = dict(week=d, market=r.m, kind=kind[r.m], score=r.s, vol=r.vol, quote=q, late="0", logged=str(r.date.date() + pd.Timedelta(days=1).to_pytimedelta()) + "T03:00:00Z"); W.setdefault(d, []).append(x); Y[d, r.m] = evaluate.outcome(x, b[i:i + 12])
    weeks = [str(d.date()) for d in pd.date_range("2015-01-07", "2025-06-11", freq="7D")]; print("whole past:", evaluate.judge(W, Y, weeks, .02)); print("two-year stretches:", [round(evaluate.judge(W, Y, weeks[a:a + 104], .02)["skill"]["p"], 3) for a in range(0, 440, 104)])
    fake = {d: [x | dict(score=v) for x, v in zip(q, np.random.default_rng(int(d.replace("-", ""))).normal(size=len(q)))] for d, q in W.items()}; print("random scores:", evaluate.judge(fake, Y, weeks, .02)["skill"])
    from scipy import stats
    z = np.random.default_rng(1).standard_t(5, (40000, 52)); t = lambda q: q.mean(1) / q.std(1, ddof=1) * q.shape[1] ** .5; a, b = stats.t.sf(t(z[:, :26]), 25) < .02, stats.t.sf(t(z), 51) < .04; print("false alarms over both looks:", (a | b).mean())
    for q in (.018, .009): u = z / z.std() * .0545 + q; print("true link", q, "found at 2 years", (stats.t.sf(t(u[:, :26]), 25) < .02).mean(), "by 4 years", ((stats.t.sf(t(u[:, :26]), 25) < .02) | (stats.t.sf(t(u), 51) < .04)).mean())
