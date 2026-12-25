import sys; sys.path.insert(0, "/home/user/mint/research/refine/review/a/code")
from ledger import *
O = {}
for f, M in markets().items():
    assert M.days.max() < CUT; c = dd.mint(M); b = dd.account(M, c); b2 = dd.account(M, c, mult=2.)
    for n, k, m in (("coins as collateral", {}, 1), ("own custody", OWN, 1), ("coins as collateral, double cost", {}, 2), ("own custody, double cost", OWN, 2), ("gold no slippage", dict(gslip=False), 1), ("slippage on every trade", dict(slip_all=True), 1), ("band 1%", dict(band=.01), 1), ("band 4%", dict(band=.04), 1), ("reset always", dict(band=0.), 1)):
        r, st, B = refined(M, c, m, **k); O[f"{f} | {n}"] = pair(r, b if m == 1 else b2)
        if f == "3%" and not n.startswith(("gold", "band")): O[f"{f} | {n}"]["points_2020"] = (B["2020":"2025-06-26"].mean() * 36500).to_dict()
    if f == "3%":
        d = dd.account(M, c, parts=True)["2020":"2025-06-26"]; O["recorded points_2020"] = (d.drop(columns=["wb", "wg", "rb", "rg"]).mean() * 36500).to_dict()
        c2 = mint200(M); b20 = dd.account(M, c2); rf = pd.Series(np.maximum(M.ir, 0), M.days)
        for s, nm in ((1, "200-day 100%"), (.62, "200-day 62%"), (.9, "200-day 90%"), (.6, "200-day 60%")):
            for v, k in (("", {}), (" own custody", OWN)):
                r = refined(M, c2, **k)[0]; O[nm + v] = pair(s * r + (1 - s) * rf, s * b20 + (1 - s) * rf)
        O["200-day refined against recorded MINT"] = pair(refined(M, c2)[0], b)
        # no future data: change prices after a date, earlier equity must not move
        import copy; Q = copy.deepcopy(M); j = 3000; Q.p6[4 * j + 1:] *= np.linspace(1, 3, len(Q.p6) - 4 * j - 1); Q.r6 = np.diff(Q.p6) / Q.p6[:-1]; O["future check, must be 0"] = float(np.abs(refined(Q, dd.mint(Q))[0].values[:j] - refined(M, c)[0].values[:j]).max())
save("step1", O)
for k, v in O.items(): print(k, rnd(v))
