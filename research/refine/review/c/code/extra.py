import sys; sys.path.insert(0, "/home/user/mint/research/refine/review/c/code")
from ledger import *
o = {}
for X in (.16, .1875, .24):
    w, a, eq, mv = [], [], [], []
    for h in range(24):
        x = go(.03, hour=h, X=X)[2]["2015-10-01":]; e = (x.cx + x.D.clip(lower=0)) / x.E / 2; l = e + .125 * (-x.q).clip(lower=0) / x.E; w.append(100 * l.max()); a.append(100 * l.mean()); eq.append(100 * e.mean()); mv.append((x.moves.iloc[-1] - x.moves.iloc[0]) / 9.75)
    o[f"X {X}"] = dict(worst_over_hours=max(w), median_worst=float(np.median(w)), avg_with25=np.mean(a), avg_equity=np.mean(eq), moves=np.mean(mv))
one = ret(go(.03, X=.375, ffee=0., coinf=.001)[2]); sp = ret(go(.03)[2]); th = ret(go(.03, coinx=.0005, mark6=1, inst=1)[2]); one6 = ret(go(.03, X=.375, ffee=0., mark6=1)[2])
o["safety_cost_spec"] = gain(sp, one, "2020"); o["safety_cost_their_conventions"] = gain(th, one6, "2020")
# fixed specification: 20-point collateral 0.1875 and 0.24 blocked etc. in step2; gain at 10x of real funding
o["gain_real_funding_X24"] = gain(ret(go("actual", X=.24)[2]), dd.account(*world("actual")[:2]), "2020")
# made-up check: price later changed, earlier rows must not move
M, m, vb, (p, H, L) = world(.03); p2, H2, L2 = p.copy(), H.copy(), L.copy(); c = 24 * 3000; p2[c:] *= 2; H2[c:] *= 2; L2[c:] *= 2; A = tuple(float(P0[k]) for k in KEYS)
r1 = run(p, H, L, m["wb"], vb, m["wg"], M.pg, M.dec, M.ir, M.fund, A); r2 = run(p2, H2, L2, m["wb"], vb, m["wg"], M.pg, M.dec, M.ir, M.fund, A); o["future_change_moves_past"] = float(np.abs(r1[:2999] - r2[:2999]).max())
# accounting identity on a flat price with no costs or rates: value must stay 1
z = dict(coinx=0, coinf=0, both=0, ffee=0, gfee=0, gcost=0, bor=0, cf=0, slip=0, sv=0); a = tuple(float((P0 | z)[k]) for k in KEYS); f = np.full_like(p, 100.); r3 = run(f, f[1:], f[1:], m["wb"], vb, m["wg"], np.ones(M.n), M.dec, np.zeros(M.n), np.zeros(M.n), a); o["flat_world_error"] = float(np.abs(r3[1:, 0] - 1).max())
save("extra", o)
