"""Guard 2: the reviewer's own faults (guard_break.py, text unchanged but for the module, the output path and a missing price at a restart, which version 1 never gave), 10,000 real marks, gold sessions, the author's eleven planted faults, and the price of a false stop."""
import sys, io, json, contextlib, unittest; sys.dont_write_bytecode = True
R0 = "/home/user/mint/research/refine/"; G2 = R0 + "safe2/guard"; OUT = R0 + "safe2/out/"; sys.path[:0] = [G2]
import priceguard2; o = {}
import test_priceguard2 as TT
for n, c in (("version 1's 13 tests", TT.Old13), ("new tests", TT.New)): r = unittest.TextTestRunner(stream=io.StringIO()).run(unittest.defaultTestLoader.loadTestsFromTestCase(c)); o[n] = dict(run=r.testsRun, failed=[str(x[0]).split()[0] for x in r.failures + r.errors])
src = open(R0 + "review/c/code/guard_break.py").read().replace("from priceguard import Guard", "from priceguard2 import Guard").replace("refine/safe/guard/priceguard.py", "refine/safe2/guard/priceguard2.py").replace("refine/safe/guard", "refine/safe2/guard").replace("refine/review/c/out/guard.json", "refine/safe2/out/guard_reviewer_faults.json").replace("ratio=round(x.price / p[150], 3)", "ratio=None if x.price is None else round(x.price / p[150], 3)")
assert "review/c/out" not in src
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "guard_break on version 2", "exec"), {})
rf = json.load(open(OUT + "guard_reviewer_faults.json")); print({k: v for k, v in o.items()}); [print("  ", k, v) for k, v in rf.items()]
sys.path[:0] = [R0 + "safe/code"]
from g_guard import *                                              # their data, their holding engine; Guard replaced below
import importlib.util as IU; _s = IU.spec_from_file_location("guard_v1", R0 + "safe/guard/priceguard.py"); _m = IU.module_from_spec(_s); _s.loader.exec_module(_m); Guard1 = _m.Guard   # by path: the test file above points the name `priceguard` at version 2
Guard2 = priceguard2.Guard; OUT = R0 + "safe2/out/"; o = dict(o)
stops = lambda ok: int((np.diff(np.r_[0, (~ok).astype(int)]) == 1).sum())
def live(G):
    assert Guard1 is not Guard2 and Guard1.__module__ == "guard_v1"; g = G(); R = [g.update(j, q_(j)) for j in range(i0, n4 + 1)]; return np.array([r.price if r.price else np.nan for r in R], float), np.array([r.ok for r in R]), g
ys = (n4 - i0) / 1460; acc = lambda w, wg=wg0: account(M, dict(wb=w, wg=wg)).values; D = pd.date_range("2015-10-01", "2025-06-30"); o["real marks"] = {}; keep = {}
for nm, G in (("version 1", Guard1), ("version 2", Guard2)):
    P, ok, g = live(G); gp = p.copy(); gp[i0:] = np.where(np.isfinite(P), P, p[i0:]); okf = np.ones(n4, bool); okf[i0:] = ok[:n4 - i0]; keep[nm] = (gp, okf); w = hold(gp, okf)[0]; e = pd.Series(acc(w) - acc(hold(p)[0]), D)["2018-09-01":]; med = V.iloc[i0:].median(axis=1).values
    o["real marks"][nm] = dict(marks=len(ok), slots_held=int((~ok).sum()), stops=stops(ok), stops_a_year=stops(ok) / ys, held=[(str(t6[i0 + j]), g_) for j in np.flatnonzero(~ok) for g_ in [[a for t, a in g.log if t == i0 + j]]][:12], alarms_a_year=len(g.log) / ys, largest_gap_to_middle_pct=float(100 * np.nanmax(np.abs(P[ok] / med[ok] - 1))), MINT_on_guard_minus_plain=[36500 * float(e.mean()), se(e)]); print(nm, clean(o["real marks"][nm]))
Gd = gold_long(); Gd = Gd[Gd.dec.eq(True)].px; gl = pd.read_csv(f"{RAW}/b1/GLD.csv", parse_dates=["date"]).set_index("date").close; px = pd.read_parquet(S_ + "paxg_1h.parquet").c; x = px.reindex(px.index[px.index.hour == 21]); x.index = x.index.normalize(); Q = pd.DataFrame(dict(future=Gd, fund=gl, token=x))["2020-09-01":"2025-06-30"]; Q = Q[Q.future.notna()]
for nm, G in (("version 1", Guard1), ("version 2", Guard2)):
    g = G("move"); R = [g.update(d, {c: (float(v) if np.isfinite(v) else None) for c, v in zip(Q.columns, r)}) for d, r in zip(Q.index, Q.values)]; ok = np.array([r.ok for r in R]); rel = np.array([r.price or np.nan for r in R]) / Q.future.values; o["gold sessions, " + nm] = dict(sessions=len(ok), held=int((~ok).sum()), days=[str(d.date()) for d, k in zip(Q.index, ok) if not k], alarms_a_year=len(g.log) / (len(ok) / 252), level_over_future=[float(np.nanmin(rel) / rel[np.isfinite(rel)][0]), float(np.nanmax(rel) / rel[np.isfinite(rel)][0])]); print(o["gold sessions, " + nm])
# ---- eleven planted faults, 400 dates as before (same seed), damage 90 days later
rng = np.random.default_rng(3); lo = int(np.flatnonzero(M.days >= "2018-10-01")[0]); dates = rng.integers(lo, M.n - 100, 400); hrs = rng.integers(0, 4, 400); bd = M.days.get_indexer([pd.Timestamp("2015-10-01")])[0]
fr = lambda L: (lambda X, i, c: X.__setitem__((slice(i, i + L), c), X[i - 1, c])); mul = lambda x, L=1: (lambda X, i, c: X.__setitem__((slice(i, i + L), c), X[i:i + L, c] * x)); non = lambda L: (lambda X, i, c: X.__setitem__((slice(i, i + L), c), np.nan)); late = lambda L, k: (lambda X, i, c: X.__setitem__((slice(i, i + L), c), X[i - k:i - k + L, c].copy()))
FA = {"print x0.5": (mul(.5), 1), "print x0.9": (mul(.9), 1), "print x1.1": (mul(1.1), 1), "print x10": (mul(10.), 1), "10% low for a day": (mul(.9, 4), 4), "3% high for a week": (mul(1.03, 28), 28), "frozen a day": (fr(4), 4), "frozen three days": (fr(12), 12), "clock a day late, 30 days": (late(120, 4), 120), "no answer for a day": (non(4), 4), "no answer for three days": (non(12), 12), "NEW 20% low for a week": (mul(.8, 28), 28)}
def dm(w, eb, d_): e = np.cumprod(1 + acc(w)); j0 = max(d_ - bd - 1, 0); j = min(d_ - bd + 90, len(e) - 1); return 100 * ((e[j] / e[j0]) / (eb[j] / eb[j0]) - 1)
def seeded(G, a, b, X, gp_):
    g = G(); s = max(a - 40, i0)
    for j in range(s, a): g.update(j, q_(j))
    R = [g.update(j, q_(j, X)) for j in range(a, b)]; return np.array([r.price if r.price else gp_[a - 1] for r in R]), np.array([r.ok for r in R])
o["planted faults"] = {}
for nm, (f, L) in FA.items():
    o["planted faults"][nm] = {}
    for lab, cs in (("one source", [1]), ("two sources", [1, 0])):
        for v, G in (("version 1", Guard1), ("version 2", Guard2)):
            gp, okf = keep[v]; eb = np.cumprod(1 + acc(hold(gp, okf)[0])); Z, wrong, held = [], 0, 0
            for d_, h in zip(dates, hrs):
                i = 4 * d_ + h; b = min(i + L + 8, n4 + 1); X = Vv[:b].copy(); [f(X, i, c) for c in cs]; P2, ok2 = seeded(G, i, b, X, gp); q = gp.copy(); q[i:b] = P2; o2 = okf.copy(); e_ = min(b, n4); o2[i:e_] = ok2[:e_ - i]; Z.append(dm(hold(q, o2)[0], eb, d_)); wrong += int((ok2 & (np.abs(P2 / p[i:b] - 1) > .025)).sum()); held += int((~ok2).sum())
            a = np.abs(Z); o["planted faults"][nm][f"{lab}, {v}"] = dict(mean=float(a.mean()), worst=float(min(Z)), wrong_slots_used=wrong / 400, slots_held=held / 400)
    print(nm, clean(o["planted faults"][nm]), flush=True)
k11 = [k for k in FA if not k.startswith("NEW")]; o["eleven faults"] = {c: [float(np.mean([o["planted faults"][k][c]["mean"] for k in k11])), float(min(o["planted faults"][k][c]["worst"] for k in k11))] for c in o["planted faults"][k11[0]]}; print(o["eleven faults"])
# ---- a false stop: all prices right, but no order for so many slots
gp, okf = keep["version 2"]; eb = np.cumprod(1 + acc(hold(gp, okf)[0])); o["false stop"] = {}
for L in (1, 4, 12, 28):
    Z = []
    for d_, h in zip(dates, hrs): i = 4 * d_ + h; o2 = okf.copy(); o2[i:i + L] = False; Z.append(dm(hold(gp, o2)[0], eb, d_))
    Z = np.array(Z); o["false stop"][f"{L} slots"] = dict(changed_anything=100 * float((np.abs(Z) > 1e-6).mean()), mean=float(Z.mean()), mean_error=float(Z.std() / 20), mean_size=float(np.abs(Z).mean()), worst=float(Z.min()), best=float(Z.max()), worst_twentieth=float(np.sort(Z)[:20].mean()))
    print(L, clean(o["false stop"][f"{L} slots"]))
o["reviewer faults"] = json.load(open(OUT + "guard_reviewer_faults.json"));   # not `rf`: the star import above reuses that name
json.dump(clean(o), open(OUT + "guard.json", "w"), indent=1, default=str)
