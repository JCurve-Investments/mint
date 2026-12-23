"""Review: Lo-Mamaysky-Wang rectangle 'passes' (volatility artefact?), Bitcoin/gold event counts against the outside report, power."""
import os, sys; sys.path.insert(0, "/home/user/mint/research/tech1/patterns"); os.chdir("/tmp/rev")
from context import *
P = pd.read_parquet(f"{R}/panel.parquet"); T = P[split(P, "target") & (P.date >= "2023-01-01")]; E = pd.read_parquet(f"{R}/events.parquet"); E = E[E["pat"] < 16]
a = attach(T, E, 2); a = a[a.brk == 1]
for g, q in a.groupby("kind"): u = q.groupby("date").agg(s=("dir", "sum"), r=("raw10", "first")); u = u[u.s != 0].dropna(); print("2023-Jun 2025", g, "events", len(q), "dates", q.date.nunique(), "right way %", round(100 * (np.sign(u.s) == np.sign(u.r)).mean(), 1), "of", len(u))
D = P[split(P, "exam") & P.liquid & P.y5x.notna() & P.vol_ratio.notna()].copy(); D["yr"] = D.date.dt.year; D["vq"] = D.groupby("kind").vol_ratio.rank(pct=True).mul(10).clip(upper=9.99).astype(int); D["vv"] = D.groupby("kind").vol.rank(pct=True).mul(10).clip(upper=9.99).astype(int); D["u"] = D.groupby(["kind", "yr"]).y5x.rank(pct=True); D["u2"] = D.groupby(["kind", "yr", "vq", "vv"]).y5x.rank(pct=True)
L = pd.read_parquet(f"{R}/lmw.parquet").merge(D[["m", "seg", "i", "u", "u2", "vol_ratio", "date"]], on=["m", "seg", "i"])
for s, n in ((6, "rectangle top"), (7, "rectangle bottom")):
    q = L[L.s == s]; mo = pd.factorize(q.date.dt.strftime("%Y%m"))[0]; print(n, "median vol_ratio", round(q.vol_ratio.median(), 3), "against all", round(D.vol_ratio.median(), 3))
    for c in ("u", "u2"):
        b = np.minimum((q[c].values * 10).astype(int), 9); C = np.zeros((mo.max() + 1, 10)); np.add.at(C, (mo, b), 1); c0 = C.sum(0) / C.sum(); M = C[np.random.default_rng(3).integers(0, len(C), (4000, len(C)))].sum(1); print("  ", {"u": "as tested", "u2": "compared with days of like volatility"}[c], (100 * c0).round(1).tolist(), "p", ((((M / M.sum(1, keepdims=True)) - c0) ** 2).sum(1) >= ((c0 - .1) ** 2).sum()).mean())
