"""usage: run3.py practice | exam | extra"""
import sys, json, pickle, os, clones3 as Q
from clones3 import *; import pandas as pd
from data3 import POOL, NEW, ALL, GROUP, O, COMMOD
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
def save(n, o): json.dump(o, open(f"{OUT}/{n}.json", "w"), indent=1, default=lambda v: round(float(v), 5)); print("##", n, json.dumps(o, default=lambda v: round(float(v), 3)))
cl = lambda m: "commodity" if GROUP[m] in COMMOD | {"gold"} else GROUP[m]
def load(n="main"): p = pickle.load(open(f"{O}/panel_{n}.pkl", "rb")); d = Data({k: x.values for k, x in p["P"].items()}, p["y"].values, p["mac"].values, [cl(m) for m in ALL]); d.W = p["W"]; d.V = p["V"].values; d.yr = d.W.year.values; return d
ix = lambda L: np.array([ALL.index(m) for m in L])
def boot(v, L=13, n=6000): v = np.asarray(v, float); T = len(v); C = np.r_[0, np.cumsum(v)]; g = np.random.default_rng(960003); i = g.integers(0, T - L + 1, (n, T // L)); m = (C[i + L] - C[i]).sum(1) / (T // L * L); return float(m.std()), float((m - m.mean() >= v.mean()).mean())
def link(d, s, w, m, ctrl=True, weekly=False, demean=False):
    """Correlation of score (controls removed inside the sample; no result is used for that) with next week's result; error and p from 13-week blocks."""
    y = d.y[np.ix_(w, m)].copy(); s = s.copy(); k = np.isfinite(y) & np.isfinite(s); C = d.C[np.ix_(w, m)][k]; x = s[k]
    if ctrl: C = np.c_[C, np.ones(len(x))]; x = x - C @ np.linalg.lstsq(C, x, rcond=None)[0]
    X = np.zeros_like(y); X[k] = x; Y = np.where(k, y, 0.)
    if demean: Y = np.where(k, Y - (Y.sum(0) / np.maximum(k.sum(0), 1)), 0.); X = np.where(k, X - X.sum(0) / np.maximum(k.sum(0), 1), 0.)
    N = k.sum(); sc = 1 / np.sqrt((X ** 2).sum() / N * (Y ** 2).sum() / N) / (N / len(w)); v = (X * Y).sum(1) * sc
    if weekly: return v, X * Y
    if len(w) < 30: return dict(link=float(v.mean()))
    e, p = boot(v); return dict(link=float(v.mean()), se=e, p=p, n=int(N))
sharpe = lambda r: float(r.mean() / r.std() * 52 ** .5) if r.std() > 0 else 0.
pts = lambda r: 10 * sharpe(r)               # points a year at 10% yearly risk
def bench(d, w, m): X = d.X[np.ix_(w, m)]; return dict(raw_clues=X.sum(2), trend=np.sign(d.C[np.ix_(w, m)][..., :3]).mean(2), long=np.ones(X.shape[:2]))
def row(d, s, w, m, band=False): r, g, _ = book(s, d.y[np.ix_(w, m)], d.V[np.ix_(w, m)], band); return dict(points=pts(r), points_before_cost=10 * float(g.mean() / r.std() * 52 ** .5) if r.std() > 0 else 0., **link(d, s, w, m), whole_link=link(d, s, w, m, False)["link"])
def practice():
    d = load(); m = ix(POOL); w = np.flatnonzero((d.yr >= 2005) & (d.yr <= 2012)); R = {}; tr = np.flatnonzero(d.yr < 2005)[:-1]
    for n in NAMES: s = adaptive_run(n, d, d.yr, 2005, m, m)[w]; R[n] = row(d, s, w, m, n == "V1")
    R["D1 fixed at 2004"] = row(d, fit("D1", d, tr, m)(w, m), w, m)
    for k, s in bench(d, w, m).items(): R[k] = row(d, s, w, m)
    b = lambda L: max(L, key=lambda n: R[n]["points"]); fam = {f: b([n for n in NAMES if FAM[n] == f]) for f in dict.fromkeys(FAM.values())}; o = b([n for n in NAMES if n[0] in "WCRV"]); F = dict(families=fam, direction=fam["direction"], other=o, adaptive=fam["adaptive"]); json.dump(F, open(f"{OUT}/finalists.json", "w"))
    for k, c in enumerate(CLUES): x = d.X[np.ix_(w, m)][..., k]; R["clue " + c] = link(d, x, w, m) if x.any() else None
    all_ = np.flatnonzero(d.yr < 2013)[:-1]; R["slopes D1 to 2012"] = dict(zip(CLUES, np.round(ridge(d.X[np.ix_(all_, m)][np.isfinite(d.y[np.ix_(all_, m)])], d.y[np.ix_(all_, m)][np.isfinite(d.y[np.ix_(all_, m)])]), 4))); R["finalists"] = F; save("practice", R)
if __name__ == "__main__": globals()[sys.argv[1]]() if sys.argv[1] in globals() else __import__("exam3").__dict__[sys.argv[1]]()
