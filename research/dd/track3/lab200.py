"""Made-up markets: the 200-day rule and fixes F1 to F4 on the twelve worlds, new seeds 9200000 on, 200 histories a world (the same histories for every rule)."""
import sys, os, tempfile; os.environ["NUMBA_CACHE_DIR"] = tempfile.mkdtemp(); sys.path[:0] = ["/home/user/mint/research/dd", "/home/user/mint/research/dd/teams/entry", "/home/user/mint/research/dd/teams/lab", "/home/user/mint/research/dd/track3"]
from multiprocessing import Pool
import lab; from lab import *; from lab import _rpf; from cands import books; from c1 import state
def rule(fix): return lambda M: dict(wb=books(M, lambda p, s: state(p, s, 200, .5, fix, 30)), wg=gold_hold(M))
V = {"rule": rule(None)} | {f: rule(f) for f in ("F1", "F2", "F3", "F4")}
def under(x): e = np.cumprod(1 + x); u = e < np.maximum.accumulate(e); m = k = 0; return max((len(list(g)) for v, g in __import__("itertools").groupby(u) if v), default=0)
def job(a):
    c, s = a; M, b = get(c, s); r = rf(M).values; O = []
    for n, fn in V.items():
        x = acct(M, fn(M)).values; o = one(x, b, r, MO); k = o["vol"] / o["vol_mint"]; h = acct(M, dict(wb=k * M.base["wb"], wg=k * M.base["wg"])).values; k *= (x - r).std() / (h - r).std(); h = acct(M, dict(wb=k * M.base["wb"], wg=k * M.base["wg"])).values
        O.append(o | dict(cond=c, seed=s, rule=n, d2=o["rpf"] - _rpf(h, r), ev2=36500 * (x - h).mean() * o["vol_mint"] / o["vol"], under=under(x), under_mint=under(b)))
    lab._W.clear(); lab._B.clear(); return O
if __name__ == "__main__":
    job((list(WORLDS)[1], 9200000)); job((list(WORLDS)[2], 9200000))   # compile once, then fork
    J = [(c, 9200000 + i) for c in WORLDS for i in range(200)]
    with Pool(3) as p: R = [o for O in p.imap_unordered(job, J, 8) for o in O]
    t = pd.DataFrame(R); t.to_parquet("/tmp/t3/lab200.parquet"); O = {}
    for n in V:
        for c in WORLDS:
            z = t[(t.rule == n) & (t.cond == c)].sort_values("seed"); O[f"{n} | {c}"] = summary(z) | dict(under=float(z.under.median()), under_mint=float(z.under_mint.median()))
        z = t[(t.rule == n) & ~t.cond.str.startswith("0 ") & ~t.cond.str.startswith("11")]; q = z.groupby("seed").d2.mean(); w = z.groupby("seed").ev2.mean(); O[f"{n} | all ten"] = dict(d2_rpf=float(q.mean()), d2_rpf_se=float(q.std() / len(q) ** .5), ev2_pts=float(w.mean()), ev2_se=float(w.std() / len(w) ** .5))
    json.dump(clean(O), open("/home/user/mint/research/dd/track3/out/lab200.json", "w"), indent=1)
    for k, v in O.items(): print(k, {a: (np.round(v[a], 2).tolist()) for a in ("ret_median", "fall_median", "fall_95", "d2_rpf", "d2_rpf_se", "better2", "ev2_pts", "ev2_se", "under", "under_mint") if a in v})
