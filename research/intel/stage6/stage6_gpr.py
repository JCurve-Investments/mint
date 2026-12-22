"""Stage 6 amendment 1 (AMENDMENT_1_GPR.md): H6 Gold and H7 Gold with the GPR daily index in place of GDELT.
Reuses stage6.py's code unchanged (Asset, HAR/QLIKE, walk-forward OLS, bootstrap, Holm). Does not touch results.json.
Run: python3 research/intel/stage6/stage6_gpr.py  -> results_gpr.json"""
import os, sys, json, datetime as dt
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage6 as S
from stage6 import pit, GD0, SPLIT_GD, HS, H0, COST

def gpr_attention():
    """A_gpr on the GDELT day grid 2017-01-01 .. 2025-06-30, PREREG formula with log GPRD in place of log volume."""
    days = [dt.date(2017, 1, 1) + dt.timedelta(k) for k in range((dt.date(2025, 6, 30) - dt.date(2017, 1, 1)).days + 1)]
    m = {S.D(r["t"]): r["gprd"] for r in pit.series("g_gpr_1d") if r["gprd"]}
    v = np.array([m.get(d, np.nan) for d in days], float)
    lv = np.log(np.where(v > 0, v, np.nan)); n = len(lv)
    dev = np.full(n, np.nan)
    for i in range(28, n):
        ref = lv[[i - 7, i - 14, i - 21, i - 28]]
        if np.isfinite(lv[i]) and np.isfinite(ref).sum() >= 3: dev[i] = lv[i] - np.nanmedian(ref)
    a = np.full(n, np.nan)
    for i in range(118, n):
        w = dev[i - 90:i]; w = w[np.isfinite(w)]
        if np.isfinite(dev[i]) and len(w) >= 60: a[i] = dev[i] / (np.std(w) + 1e-9)
    return days, {d: i for i, d in enumerate(days)}, a, int(np.isnan(v).sum())

def main():
    A = S.Asset("Gold", "y_gold_fut_lh", dt.date(2000, 8, 29), dt.date(2001, 1, 1))
    days, ix, Ag, nmiss_raw = gpr_attention()
    gd_at = lambda day, lagd=0: (Ag[ix[day - dt.timedelta(days=lagd)]] if (day - dt.timedelta(days=lagd)) in ix else np.nan)
    R = {"amendment": "AMENDMENT_1_GPR.md", "gpr_missing_days_2017_2025": nmiss_raw, "primary": {}, "secondary": {}, "pnl": {}}
    prim, sec = {}, {}
    # ---------------- H6 Gold: HAR + c*A_gpr(D) for the next bar's variance (same mapping as stage6.py: GDELT day = bar date d)
    for lagd, tag in ((0, ""), (1, " lag+1"), (7, " lag+7 (publication)")):
        ex = np.array([gd_at(A.d[i], lagd) for i in range(A.n)]); nmiss = int(np.sum(~np.isfinite(ex) & (np.array(A.d) >= GD0)))
        ex = np.where(np.isfinite(ex), ex, 0.0)
        out = S.vol_test(A, ex, GD0, SPLIT_GD, "GPR abnormal attention" + tag, flag=(ex >= 2.0).astype(float)); out["missing_set_to_0"] = nmiss
        if tag: R["secondary"][f"H6 Gold{tag}"] = out; sec[f"H6 Gold{tag}"] = out["p"]
        else: R["primary"]["H6 Gold"] = out; prim["H6 Gold"] = out["p"]
    # ---------------- H7 Gold: abnormal geopolitical attention -> gold return (signal at row i = day date(i) - 1)
    for lagd, tag in ((1, ""), (2, " lag+1"), (8, " lag+7 (publication)")):
        s = np.array([gd_at(A.d[i], lagd) for i in range(A.n)])
        for h in HS:
            resid = A.fwd[h] - A.base[h]
            th = S.wf_coef(s[:, None], resid, lag=h, start=A.ix_on_or_after(GD0), min_n=250)[:, 0]
            rows = [i for i in range(A.n) if A.d[i] >= GD0 and np.isfinite(s[i]) and np.isfinite(th[i]) and np.isfinite(A.fwd[h][i])
                    and np.isfinite(A.base[h][i]) and np.isfinite(A.mu[h][i])]
            sd_all = np.nanstd(resid[A.train0:A.ix_on_or_after(SPLIT_GD) - h])
            for later in (True, False):
                rr = [i for i in rows if (A.d[i] >= SPLIT_GD) == later]
                if len(rr) < 50: continue
                fm = A.base[h][rr] + th[rr] * s[rr]
                sc = S.score_returns(A.fwd[h][rr], fm, A.base[h][rr], A.mu[h][rr], [sd_all] * len(rr), None)
                dd = (A.fwd[h][rr] - A.base[h][rr]) ** 2 - (A.fwd[h][rr] - fm) ** 2; o, p, ci = S.boot_p(dd)
                sc.update(mse_gain=o, mse_gain_ci=ci, p=p, theta_last=float(th[rr][-1]), n=len(rr))
                key = f"H7 Gold h{h}{tag}"
                slot = R["primary"] if (h == H0 and not tag) else R["secondary"]
                slot.setdefault(key, {})["later_half" if later else "earlier_half_diag"] = sc
                if later:
                    (prim if (h == H0 and not tag) else sec)[key] = p
                    if h == H0 and not tag:
                        sig = np.where(np.abs(s[rr]) >= 1, np.sign(th[rr] * s[rr]), 0)
                        nonover = list(range(0, len(rr), 5))
                        R["pnl"]["H7 Gold"] = S.pnl(sig[nonover], A.fwd[h][rr][nonover], COST["Gold"], [A.d[rr[j]] for j in nonover])
    # ---------------- Holm across all 18 primary tests (16 from results.json + these 2)
    old = json.load(open(os.path.join(S.HERE, "results.json")))
    raw = {k: v for k, v in old["primary"].items()}
    allp = {k: (v["p"] if "p" in v else v["later_half"]["p"]) for k, v in raw.items()}
    allp.update(prim); assert len(allp) == 18, len(allp)
    R["raw_p_all18"] = allp; R["holm_all18"] = S.holm(allp); R["pass"] = {k: v < 0.05 for k, v in R["holm_all18"].items()}
    R["holm_secondary_gpr"] = S.holm(sec)
    json.dump(R, open(os.path.join(S.HERE, "results_gpr.json"), "w"), indent=1, default=lambda o: float(o) if isinstance(o, np.floating) else str(o))
    for k in sorted(prim): print(f"{k:12s} raw p={prim[k]:.3f} holm(18)={R['holm_all18'][k]:.3f}")
    for k in sorted(sec): print(f"  sec {k:30s} raw p={sec[k]:.3f}")
    print("any of 18 pass:", any(R["pass"].values()))

if __name__ == "__main__":
    main()
