import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fast as F, sim, u3, hybrid as Hy
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
Db, Dg = F.history(); R = {}
S = {"mu_z": np.full(len(Db.days), 0.0), "sig": np.ones(len(Db.days))}
core = {}
for a, D in (("btc", Db), ("gold", Dg)):
    w, _ = Hy.positions(D, S, u3.ewma_vol(D), gate=np.zeros(len(D.days), bool))
    r = sim.run(D, w, "CORE", band=0.1)
    px = np.where(np.isfinite(D.px), D.px, np.nan)
    H, net, _ = F.simulate(a, px[None], D.decide[None], D.funding_daily[None])
    core[a] = r["net"]
    R[a] = dict(max_diff_net=float(np.abs(net[0] - r["net"]).max()), max_diff_held=float(np.abs(H[0] - r["held"]).max()), core=sim.metrics(D, r))
i0 = next(i for i, d in enumerate(Db.days) if d >= sim.DEV[0])
b, g = F.realised("btc", core["btc"][None], Db.decide[None])[:, i0:], F.realised("gold", core["gold"][None], Dg.decide[None])[:, i0:]
acc = .5 * b + .5 * g
ac = lambda x: np.array([np.corrcoef(np.abs(q[1:]), np.abs(q[:-1]))[0, 1] for q in x])
def st(x, rb): return dict(cagr=(np.prod(1 + x, 1) ** (365 / x.shape[1]) - 1) * 100, vol=x.std(1) * 365 ** .5 * 100, dd=F.maxdd(x) * 100, volcluster=ac(rb))
real = st(acc, np.nan_to_num(Db.ret_known)[None, i0:])
T = acc.shape[1]
for tag, since in (("A3", sim.DEV[0]), ("A3_full_history_worlds", None)):
    P = F.resample(F.weekly(Db, Dg, since), 1000, F.WARM + T, seed=20261223); A = F.account(P)
    syn = st(A["acc"][:, F.WARM:], P["rb"][:, F.WARM:])
    R[tag] = {k: dict(real=float(real[k][0]), band=[float(q) for q in np.percentile(syn[k], [5, 50, 95])]) for k in real}
    for k, v in R[tag].items(): v["inside"] = bool(v["band"][0] <= v["real"] <= v["band"][2])
json.dump(R, open(f"{OUT}/part_a.json", "w"), indent=1, default=float); print(json.dumps(R, indent=1, default=float))
np.savez("/tmp/w/core.npz", btc=core["btc"], gold=core["gold"])
