"""Daily holdings of the best system, for turnover and the cap check. Needs ENGINE_ROOT, TRY=3, E8_RAW. usage: exposure.py <out.parquet>"""
import sys; sys.path.insert(0, "/home/user/wt/e8/research/three")
from base3 import *
p = px6(); H = {}
for h in P1.HOURS: _, w, _ = P1.book(p, h); H[h] = pd.Series(w, p.index[p.index.hour == h])
A = pd.DataFrame({h: s.reindex(p.index).ffill().shift(1) for h, s in H.items()}).fillna(0); day = (A.index - pd.Timedelta(seconds=1)).normalize()
btc = A.mean(axis=1).groupby(day).mean(); tb = sum(s.diff().abs().groupby(s.index.normalize()).sum() for s in H.values()) / 4
P, days = gold_world(); v = Z.run(P, "v1_low", Z.LOW); g = pd.Series(v["Hg"][0], days)
X = pd.DataFrame(dict(btc=btc, btc_turn=tb, gold=g.reindex(btc.index).ffill(), gold_turn=g.diff().abs().reindex(btc.index).fillna(0)))["2014-09-29":"2025-06-30"]; X.to_parquet(sys.argv[1]); print(X.describe())
