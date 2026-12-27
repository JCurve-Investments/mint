"""run2 equals the judge; later prices do not move earlier rows; a flat free world keeps its value; planted jumps close when they must."""
from ledger2 import *
o = {}
for n, k in {"spec v1": {}, "v2": V2, "harsh": V2 | HARSH, "hour 7, 72 h": V2 | dict(hour=7, delay=72)}.items():
    o["difference to judge, " + n] = float(np.abs(J.go(.03, **k)[2].values - go2(.03, **k)[2].values).max())
M, m, vb, (p, H, L) = J.world(.03); on = np.ones(M.n + 1); on[2000:2300] = 0; wk = np.r_[M.days.dayofweek < 5, True]; A = tuple(float((P0 | V2)[k]) for k in KEYS)
f = lambda p, H, L, a=A, pg=M.pg, ir=M.ir, fu=M.fund: run2(p, H, L, m["wb"], vb, m["wg"], pg, M.dec, ir, fu, a, .05, on, .5, 0, 0, wk)
q, h, l = p.copy(), H.copy(), L.copy(); c = 24 * 2200; q[c:] *= 2; h[c:] *= 2; l[c:] *= 2; o["later prices move earlier rows"] = float(np.abs(f(p, H, L)[:2199] - f(q, h, l)[:2199]).max())
z = dict(coinx=0, coinf=0, both=0, ffee=0, gfee=0, gcost=0, bor=0, cf=0, slip=0, sv=0); a = tuple(float((P0 | V2 | z)[k]) for k in KEYS); x = np.full_like(p, 100.)
o["flat free world, value off by"] = float(np.abs(f(x, x[1:], x[1:], a, np.ones(M.n), np.zeros(M.n), np.zeros(M.n))[1:, 0] - 1).max())
for u in (1.4, 2.2, 2.8): h = np.full(len(p) - 1, 100.); h[24 * 3000 + 5] = 100 * u; o[f"planted hour x{u}: closings"] = (lambda r: float(r[-1, 9] - r[2990, 9]))(run2(x, h, x[1:], np.zeros_like(m["wb"]), vb, m["wg"], M.pg, M.dec, M.ir, M.fund, A, 0., np.ones(M.n + 1), .5, 0, 0, wk))
save("check", o); print(o)
