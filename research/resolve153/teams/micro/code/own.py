"""Translation T1 (own long/short book at up to 20% of MINT's risk) of the Bitcoin clues of DIR-H3, BYAKUGAN and FG-BTCFLOW. The clues come from Project 226's own code."""
import sys, os; sys.argv = sys.argv[:1]
sys.path.insert(0, "/home/user/mint/research/p226/teams/early/code"); import lib, b_btc
from mc import *
CAP = {}
def grab(code, z, *a, **k): CAP[code] = z.dropna()
b_btc.full = grab
for n, f in (("DIR-H3", b_btc.dirh3), ("BYAKUGAN", b_btc.byak), ("FG-BTCFLOW", b_btc.m4)):
    try: f()
    except Exception as e: print(n, "failed", type(e).__name__, e)
r = b.rets().btc
for code, z in CAP.items():
    H = 7 if code == "FG-BTCFLOW" else 1; z = z[z.index < END]; z = (z / z.expanding(60).std()).dropna()[b.START:]; B = {l: res.book(z, r[z.index[0]:], .001, H, late=l) for l in (0, 1)}; o = J(*B[0], code, late=B[1][1]); y = np.log1p(r).shift(-1).reindex(z.index); o["honest_link"] = honest({"b": (z, np.log1p(r).shift(-1).reindex(z.index))}, H); o["extreme_only"] = None
    m = res.extreme(z).shift(1); k = b.multiply(mb=m.reindex(M.index).fillna(1.))[0]; o["T3_only_the_extreme"] = b.gain(M.best[z.index[0]:], k[z.index[0]:]); g = res.gate(B[0][1]); q = B[0]; o["T2_gate_open_share"] = float(g.mean()); save("own_" + code, o)
