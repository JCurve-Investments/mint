"""THREE-1 shared parts. Only data before 2025-07-01."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "bottleneck"))
import base
from base import *
HERE = os.path.dirname(os.path.abspath(__file__)); T3 = f"{RAW}/t3"
def save(n, r): json.dump(r, open(f"{HERE}/out/{n}.json", "w"), indent=1, default=lambda o: round(float(o), 5)); print("##", n, json.dumps(r, default=lambda o: round(float(o), 4)), flush=True)
def tbill():
    a = pd.read_csv(f"{T3}/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; a = pd.to_numeric(a, errors="coerce").ffill(); return (a / 36500).reindex(pd.date_range(a.index[0], END - D)).ffill()
def best():
    """The best known system (version 1 with the four-part split), daily net return by calendar day, and its parts."""
    p = px6(); P, days = gold_world(); S = lambda x: pd.Series(np.asarray(x), days); v1 = Z.run(P, "v1_low", Z.LOW); sp = books(p)
    X = pd.DataFrame(dict(btc=sp, carry=S(.75 * P["fb"][0] * Z.LOW - .01 / 365), gold=S(v1["g"][0]))); X["best"] = .5 * X.btc + .5 * X.carry + .5 * X.gold; return X[:END - D]
def eqgain(a, b):
    """b against a at a's risk, points a year, with block bootstrap se and p."""
    r = gain_stats(a, b, a.index); return dict(gain=r["gain"], se=r["se"], p=r["p"], years_better=r["years_better"], per_year=r["per_year"], worst_fall=r["worst_fall"])
def meanboot(x, L=91, B=5000, seed=97, ppy=365):
    x = np.asarray(x, float); n = len(x); C = np.r_[0, np.cumsum(x)]; C2 = np.r_[0, np.cumsum(x * x)]; g = np.random.default_rng(seed); i = g.integers(0, n - L + 1, (B, n // L)); m = (C[i + L] - C[i]).sum(1) / (n // L * L); s = np.sqrt((C2[i + L] - C2[i]).sum(1) / (n // L * L) - m * m); q = m / s; r = x.mean() / x.std(); return dict(sharpe=r * ppy ** .5, se=q.std() * ppy ** .5, p=float((q - q.mean() >= r).mean()))
