import sys; sys.path.insert(0, "/home/user/mint/research/round4/v2/code"); from ledger import *
PF_ = {"MINT version 2": {}, "GROWTH": dict(S=.3375, C=.216, Clo=.1512, Chi=.2808, Sband=.03375, k=.9, ma=1, crash=.1), "Full trend + crash orders": dict(ma=1, crash=.1)}
if __name__ == "__main__":
    C = pd.read_csv("/home/user/mint/research/refine/final/out/candidates_daily.csv", index_col=0, parse_dates=True); M = load("fund"); T = pd.Series(M["I"], M["ix"][::24])
    for (n, k), c in zip(PF_.items(), ("Refined Best MINT", "Refined GROWTH", "Full trend + crash orders")):
        st, acc, out, f = run(M, par(**k)); o = frame(M, out).iloc[1:]; e = o.E[o.index.hour == 0]; d = e.pct_change().shift(-1).dropna(); y = (d - C[c]).dropna(); x = C[c]; ee = (1 + x).cumprod(); z = o["2015-10-01":]
        print(n, "mine", np.round(gf(o.E, W20), 2), "record", round(100 * (ee["2025-06-26"] ** (365 / len(ee[:"2025-06-26"])) - 1), 2), round(-100 * (ee / np.maximum(ee.cummax(), 1) - 1).min(), 2), "gap a year", round(36500 * y.mean(), 2), "link", round(np.corrcoef(d.reindex(y.index), C[c].reindex(y.index))[0, 1], 4), "| closed", f, "T-bills lowest", round(100 * (z.bills / z.E).min(), 2), str((z.bills / z.E).idxmin()), "bills+way", round(100 * ((z.bills + z.way) / z.E).min(), 2), "hours below 0", int((z.bills < 0).sum()), "err", np.abs(o.err / o.E).max())
