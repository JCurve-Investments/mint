"""FINAL-109 learn: shared parts. RESOLVE-153's machine (lib.py) unchanged, plus two new share panels and the old years. Run from /tmp/work/f109_learn."""
import sys, os; sys.path.insert(0, "/home/user/mint/research/resolve153/teams/learn/code"); sys.path.insert(0, "/home/user/mint/research/final109")
import lib; lib.W_ = "/tmp/work/f109_learn"
from lib import *; from lib import _s; import status as ST
W_ = lib.W_; F1 = f"{RAW}/f109_learn"; SETS = ("us", "land", "new", "new4"); CUT = "2005-01-05"
def build():
    t = pd.read_parquet(f"{F1}/shares.parquet"); assert t.date.max() < END
    for nm, k in (("us", t.g == "us"), ("land", t.g != "us")):
        q = t[k]; g = q.drop_duplicates("m").set_index("m").g; piv = lambda c: q.pivot_table(index="date", columns="m", values=c, aggfunc="last").astype("float32"); P = piv("adj"); f = P / piv("c"); O, H, L, V = piv("o") * f, piv("h") * f, piv("l") * f, piv("v")
        if nm == "us": j = P.index.dayofweek < 5; P, O, H, L, V = [x[j] for x in (P, O, H, L, V)]
        else:                                                            # Israel and Saudi Arabia trade on Sundays: moved to the next weekday's row
            m = lambda x: x.groupby(x.index + pd.to_timedelta(np.where(x.index.dayofweek == 5, 2, np.where(x.index.dayofweek == 6, 1, 0)), "D")).last(); P, O, H, L, V = [m(x) for x in (P, O, H, L, V)]
        P = lib.fix(P); pd.to_pickle(dict(P=P, O=O, H=H, L=L, V=V, g=g.reindex(P.columns), cost=pd.Series(.0005 if nm == "us" else .0015, P.columns), coin=False), f"{W_}/daily_{nm}.pkl")
    for nm in SETS: p = panel(nm); print(nm, p["X"].shape, p["live"].sum(1)[[T0("1995-01-04"), T0("2005-01-05"), T0("2015-01-07"), -1]])
SHARE = {}
def pan(nm):
    """Weekly panel; miners and futures of RESOLVE-153's first set are left out here (own group there)."""
    if nm not in SHARE: p = panel(nm); SHARE[nm] = sub(p, p["g"] != "goldlike") if nm == "new" else p
    return SHARE[nm]
SPAN = {"new years": (CUT, None), "old years": ("1995-01-04", CUT)}
def span(k): a, z = SPAN[k]; return slice(T0(a), T0(z) if z else len(WED))
def joint(S, names, k):
    """S[set] = (new, twin) weekly sums. Each version of each set at risk 1 over the span, then the mean over sets: one book, errors from blocks of all sets together."""
    i = span(k); A = []
    for v in (0, 1):
        q = [S[n][v][i] for n in names if n in S]; q = [x / np.nanstd(x) for x in q if np.isfinite(x).sum() > 80]; A.append(np.nanmean(np.stack(q, 1), 1) if q else None)
    return A
def diff(S, names, k):
    a, z = joint(S, names, k); return None if a is None or np.isfinite(a).sum() < 100 else compare(a, z)
def pool2(L): L = [(q["gain"], q["se"]) for q in L if q]; return ST.pool(L)
def report(code, S, S2=None):
    """S at normal costs, S2 at doubled costs. Primary: two new sets 2005 on, and old years of all sets."""
    r = dict(a_new=diff(S, ("us", "land"), "new years"), b_old=diff(S, SETS, "old years"), a_all=diff(S, SETS, "new years")); r["each"] = {f"{n} {k}": diff(S, (n,), k) for n in SETS for k in SPAN}; r["primary"] = pool2([r["a_new"], r["b_old"]]); r["all"] = pool2([r["a_all"], r["b_old"]])
    if S2: r["primary_x2"] = pool2([diff(S2, ("us", "land"), "new years"), diff(S2, SETS, "old years")]); r["all_x2"] = pool2([diff(S2, SETS, "new years"), diff(S2, SETS, "old years")])
    f = lambda q: "none" if q is None else f"{q['gain']:+.2f} ({q['se']:.2f}) [{q['sr_new']:.2f} vs {q['sr_old']:.2f}]"; print(f"{code:16s} PRIMARY {r['primary'][0]:+.3f} ({r['primary'][1]:.3f}) | new sets {f(r['a_new'])} old years {f(r['b_old'])} | ALL {r['all'][0]:+.3f} ({r['all'][1]:.3f}) hi {r['all'][0] + 1.645 * r['all'][1]:+.3f}", "x2 %+.2f" % r["all_x2"][0] if S2 else "", "| " + " ".join(f"{k[:-6]}{'' if k.endswith('new years') else '*'} {q['gain']:+.2f}" for k, q in r["each"].items() if q), flush=True); return r
if __name__ == "__main__": build()
