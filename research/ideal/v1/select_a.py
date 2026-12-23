import json, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v1 as V, sim
Db, Dg = V.F.history(); WK = V.weeks(Db, Dg, sim.DEV[0])
RULES = sys.argv[1:] or ["A0", "A1", "A2", "A3", "A4", "A5"]
def job(nm):
    P = V.world(WK, nm, 4000, 11); cm = 2.0 if nm == "costs x2" else 1.0
    return nm, {r: V.stats(V.account(P, r, cm)) for r in RULES}
with Pool(4) as p: R = dict(p.imap_unordered(job, V.ECON))
json.dump(R, open(f"{os.path.dirname(os.path.abspath(__file__))}/out/select_{'_'.join(RULES)}.json", "w"), indent=1)
print(f"{'economy':28s}", *[f"{r:>7s}" for r in RULES])
for nm in V.ECON: print(f"{nm:28s}", *[f"{R[nm][r]['median']:7.1f}" for r in RULES], "| dd5", *[R[nm][r]["dd_worst5"] for r in RULES])
print(f"{'mean of medians':28s}", *[f"{sum(R[n][r]['median'] for n in V.ECON)/10:7.2f}" for r in RULES])
