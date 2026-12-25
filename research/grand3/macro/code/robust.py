"""Neighbours of MIX3, a small version, and falls at the same swing for A6."""
import json
from clues import *
R, C, K = load(); A = "2008-01-01"; O = {}; SS = {n: pd.read_parquet(RUN + f"S_{n}.parquet") for n in ("A1", "A2", "A3")}
def mix(f=lambda n, S: S, cols=None, k=1., drop=None):
    c = cols or list(R); b = []
    for n, S in SS.items(): b.append(book(f(n, S)[c], R[c], C[c], K[c] * k)) if n != drop else None
    return pd.concat(b, axis=1).mean(axis=1)
def put(n, x): O[n] = dict(all=stat(x), since2008=stat(x, A)); print(n, "all", O[n]["all"]["sharpe"], O[n]["all"]["se"], "| 2008 on", O[n]["since2008"]["sharpe"], O[n]["since2008"]["se"], flush=True)
base = mix(); put("MIX3", base); put("double cost", mix(k=2.)); put("5 sessions later", mix(lambda n, S: S.shift(5))); put("21 sessions later", mix(lambda n, S: S.shift(21))); put("sign only", mix(lambda n, S: np.sign(S)))
for d in SS: put(f"without {d}", mix(drop=d))
for c in ("bond", "index", "fx", "comm"): put(f"without {c}", mix(cols=[m for m in R if C[m] != c]))
s15, s60 = A3(C, 15), A3(C, 60); put("A3 memory 15 days", mix(lambda n, S: s15 if n == "A3" else S)); put("A3 memory 60 days", mix(lambda n, S: s60 if n == "A3" else S))
small = ["DGS10", "DGS30", "^GSPC", "^N225", "^GDAXI", "EUR", "JPY", "AUD", "GC=F", "CL=F"]; sm = mix(cols=small); put("ten markets only", sm); O["link ten markets with all"] = float(sm[A:].corr(base[A:]))
f = lambda x: float((1 - np.exp(x.dropna().cumsum()) / np.exp(x.dropna().cumsum()).cummax()).max() * 100); O["worst fall of MIX3 at its own swing"] = dict(all=round(f(base), 1), since2008=round(f(base[A:]), 1), swing=round(float(base[A:].std() * 252 ** .5 * 100), 1)); yrs = base[A:].groupby(base[A:].index.year).sum() * 100; O["by year, points"] = {int(a): round(float(b), 1) for a, b in yrs.items()}; print(O["worst fall of MIX3 at its own swing"], O["by year, points"])
be = mix(k=0.); O["Sharpe before costs, since 2008"] = stat(be, A)["sharpe"]; json.dump(O, open("../out/robust.json", "w"), indent=1)
