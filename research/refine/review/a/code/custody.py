"""Own custody: how many coin moves, and how much cash margin is needed to stay open since 2015."""
import runpy, sys, io, contextlib; sys.path.insert(0, "/home/user/mint/research/refine/review/a/code")
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path("/home/user/mint/research/refine/review/a/code/margin.py")
from ledger import *
M, c, path, hi, lo, f6, t6 = (g[k] for k in ("M", "c", "path", "hi", "lo", "f6", "t6")); b = dd.account(M, c); O = {}
for z in (.02, .0375):
    r, st, _ = refined(M, c, band=z, nband=.02, **OWN); C, S, E = st[:, 0], st[:, 1], st[:, 4]
    dC = np.abs(C[1:] - C[:-1] * (M.p6[1:-1] / M.p6[:-2])) / E[1:]; s0 = int(np.searchsorted(t6.values, np.datetime64("2020-01-01"))); n = float((dC[s0:] > 1e-9).sum() / 5.5); O[f"zone {z:.2%} | coin moves a year"] = n
    O[f"zone {z:.2%} | their cost in points at $10 a move on $10,000 / $50,000 / $250,000"] = [n * 10 / a * 100 for a in (1e4, 5e4, 2.5e5)]
    for tg in (.125, .15, .20, .25, .30):
        q = {}
        for dl, dn in ((0, "at once"), (4, "1 day"), (12, "3 days"), (28, "7 days")):
            for y in ("2015-10-01", "2020-01-01"): s1 = int(np.searchsorted(t6.values, np.datetime64(y))); o, tr, cl_, _, _ = path(M.p6, hi, lo, C, S, E, f6, True, tg, .02, dl, 0., s1, .01); q[f"{dn} since {y[:4]}"] = [float(np.nanmin(o[:, 0])), cl_]
        O[f"zone {z:.2%} | margin {tg:.1%}"] = dict(worst_ratio_and_closings=q, gain=[pair(refined(M, c, band=z, nband=.02, dead=tg)[0], b)[w]["gain"] for w in W])
# all marks: contract at full size (.375, trend out) and margin m closes at a rise of (m/.375 - .01)/1.01
O["rise that closes a full short, by margin"] = {f"{m:.1%}": 100 * (m / .375 - .01) / 1.01 for m in (.125, .15, .2, .25)}
save("custody", O)
for k, v in O.items(): print(k, rnd(v))
