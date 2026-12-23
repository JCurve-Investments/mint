"""Amendment 1: the same tests with sizes starting at entry, and the candidate with version 1's cap kept. usage: fix.py  (runs run.py's code, writes only out/inv1_fixed.json and a series file)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(f"{HERE}/run.py").read(); head, tail = src.split("\nO = {}; base = ")
__file__ = f"{HERE}/run.py"; exec(compile(head, "run.py", "exec")); F = {}
base = B_.best.values; mb, mg = path(T["btc"], SZ(T["btc"].s)), path(T["gold"], SZ(T["gold"].s))
def atentry(tr, size, days):
    m = np.ones(len(days))
    for a, b, z in zip(days.searchsorted(tr.t0, "left"), days.searchsorted(tr.t1, "left"), size): m[a:b] = z
    return m
t, w, p, book, k = early(); on = book(np.ones(len(p))) != 0
for n, f in (("R2", SZ), ("R4", CORE)):
    m = atentry(t, f(t.s), p.index); F[f"{n} 2012-18 against twin, Bitcoin book"] = gain(book(np.full(len(p), twin(m, on & k)))[k], book(m)[k])
ex = pd.read_parquet("/tmp/work/fin/exposure.parquet").btc.reindex(ix).fillna(0).values      # written by final/exposure.py: average holding of the four Bitcoin books, share of the Bitcoin half
mc = np.where(ex > 0, np.minimum(mb, np.maximum(.85 / np.where(ex > 0, ex, 1), 1)), mb); a = B_.btc.values != 0
cap = account(mc, mg); F["days over the cap, active days, highest"] = [int(((mb * ex > .851) & a).sum()), int(a.sum()), float((mb * ex)[a].max())]
F["cap kept"] = show(cap, base) | dict(against_twin=gain(twins(mc, mg), cap)); pd.DataFrame(dict(capped=cap, size_btc=mb, size_btc_capped=mc, size_btc_core=path(T["btc"], CORE(T["btc"].s)), size_gold=mg, size_gold_core=path(T["gold"], CORE(T["gold"].s))), ix).to_parquet("/tmp/e8/raw/t3/inv1_capped.parquet")
json.dump(F, open(f"{HERE}/out/inv1_fixed.json", "w"), indent=1, default=lambda v: round(float(v), 5)); print(json.dumps(F, indent=0, default=lambda v: round(float(v), 3)))
