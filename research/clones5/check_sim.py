"""Do the worlds look like Bitcoin? (Bitcoin 2015 to June 2025, daily)"""
import sys, os, numpy as np; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "confidence")); import worlds5, json
from clones import trend, vol, bench
def f(r):
    a = np.abs(r); m = lambda x: x.mean(1, keepdims=True); z = a - m(a); ac = lambda L: float(np.median((z[:, L:] * z[:, :-L]).mean(1) / (z ** 2).mean(1))); k = (r - m(r)) / r.std(1, keepdims=True); b = bench(r)[0][:, 365:]
    return dict(vol_year=100 * float(np.median(r.std(1))) * 365 ** .5, kurtosis=float(np.median((k ** 4).mean(1))), cluster_1d=ac(1), cluster_30d=ac(30), worst_day=100 * float(np.median(r.min(1))), trend_reward_for_risk=float(np.median(b.mean(1) / b.std(1))) * 365 ** .5, hold_reward_for_risk=float(np.median(r.mean(1) / r.std(1))) * 365 ** .5)
from partd import T as S
b = S.btcdays()["2015-01-01":"2025-06-30"].pct_change().dropna().values[None]; o = dict(bitcoin=f(b), worlds=f(worlds5.world("nothing", 400, 510001)["r"])); json.dump(o, open("out/check_sim.json", "w"), indent=1); [print(k, {a: round(c, 2) for a, c in v.items()}) for k, v in o.items()]
