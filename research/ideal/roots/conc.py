"""Is '3 trades make 70% of profit' normal for this rule? 5.5-year made-up histories like 2020-25; and how noisy a comparison of two versions is."""
import json, os, sys
os.environ["TRY"] = "3"
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "v1"))
import final as Z
V, F = Z.V, Z.F; Y = 2008
def job(seed):
    P = F.resample(Z.WK["recent"], 250, F.WARM + Y, 4.0, seed); A = Z.run(P, "v1_low", Z.LOW); B = Z.run(P, "today_low", Z.LOW); out = []
    for i in range(250):
        E = []
        for h, p, lag in ((A["Hb"][i], A["b"][i], 1), (A["Hg"][i], A["g"][i], 2)):
            on = h > 1e-9; on[:F.WARM] = False; c = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); l = np.r_[0, np.cumsum(np.log1p(.5 * p))]
            E += [l[min(e + lag, len(p))] - l[min(s + lag, len(p))] for s, e in zip(c[::2], c[1::2])]
        t = np.log1p(A["acc"][i, F.WARM:]).sum(); E = np.sort(E)[::-1]
        d = A["acc"][i, F.WARM:] - B["acc"][i, F.WARM:]
        out.append((E[:3].sum() / t if t > .1 else np.nan, t, d.mean() * 36500, d.std() * 365 ** .5 * 100, A["acc"][i, F.WARM:].mean() * 36500, A["acc"][i, F.WARM:].std() * 365 ** .5 * 100))
    return out
if __name__ == "__main__":
    with Pool(4) as p: R = np.array(sum(p.map(job, range(9400, 9408)), []))
    s = R[:, 0]; ok = np.isfinite(s); e, sd, m, vol = R[:, 2].mean(), R[:, 3].mean(), R[:, 4].mean(), R[:, 5].mean()
    r = dict(paths=len(R), top3_share_median=100 * np.nanmedian(s), top3_below_66_pct=100 * float((s[ok] < .66).mean()), histories_without_real_profit_pct=100 * float((~ok).mean()), edge_vs_today=e, edge_noise_per_year=sd, years_to_confirm_edge=(2.8 * sd / e) ** 2, years_to_confirm_1pt=(2.8 * sd) ** 2, return_mean=m, vol=vol, years_to_confirm_profit=(2.8 * vol / m) ** 2)
    json.dump(r, open(f"{HERE}/conc.json", "w"), indent=1, default=float); print(json.dumps(r, indent=1, default=float))
