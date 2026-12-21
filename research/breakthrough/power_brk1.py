#!/usr/bin/env python3
"""BRK-1 track P: power and learnability (PREREG_BRK1.md s3). Inputs are the historical effect sizes and 90% CIs that
each study published (sources in the table); no forward or holdout data is read.
years_80 = years of forward data for 80% power, one-sided alpha 5%, if the true effect equals the historical one;
years_80_half = same if the true effect is half (the usual shrinkage from in-sample to live)."""
import json, os
import numpy as np
import pandas as pd

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
BDATA = os.environ.get("BDATA", "/home/user/bdata")
Z = 1.645 + 0.842

# name, forward test, effect %/yr, ci90 low, ci90 high, years of history behind the CI, source
TESTS = [
    ("HYBF vs quant-only (BTC)", "FWD-HYB", -0.86, -8.81, 6.99, 4.5, "ll06yn final_btc.json G1"),
    ("REGIME vs quant-only (gold)", "FWD-HYB", 0.42, -0.44, 1.39, 4.5, "ll06yn final_gold.json G1"),
    ("U3-ML vs base (BTC)", "SH-2", 2.7, -5.4, 10.6, 4.5, "evowtm REPORT_PHASE3"),
    ("Carry K1 cost-aware switching", "FWD-CARRY C2B", 1.63, 0.87, 2.40, 5.0, "ee9zkn results_btc.json K1"),
    ("One-book vs hybrid (BTC)", "FWD-CARRY ONEBOOK", 9.02, 6.46, 12.19, 5.0, "ee9zkn results_btc.json K8 CX"),
    ("BTC 1m TSMOM alpha", "BM", 19.8, 1.8, 37.1, 5.5, "V2-P2 report"),
    ("BRK-1 S5 execution hour 17 vs 00 UTC", "none (lead)", 4.78, None, None, 3.5, "this study"),
]


def main():
    rows = []
    for name, fwd, eff, lo, hi, yrs, src in TESTS:
        if lo is None:
            continue
        se1 = (hi - lo) / (2 * 1.645) * np.sqrt(yrs)  # standard error of a 1-year mean
        def yr(e):
            return float("inf") if e <= 0 else (Z * se1 / e) ** 2
        rows.append(dict(test=name, forward=fwd, effect_pct_yr=eff, te_pct_yr=round(se1, 2),
                         years_80=round(yr(eff), 1), years_80_half=round(yr(eff / 2), 1),
                         mde_1yr=round(Z * se1, 1), mde_3yr=round(Z * se1 / np.sqrt(3), 1), source=src))
    # P3 learnability: volatility vs alpha
    learn = {}
    for sym in ("BTCUSDT", "PAXGUSDT"):
        p = os.path.join(BDATA, f"{sym}_1h.parquet")
        if not os.path.exists(p):
            continue
        c = pd.read_parquet(p).set_index("t")["c"].resample("D").last().dropna()
        r = np.log(c).diff().dropna()
        z = (r / r.ewm(span=20).std().shift(1)).dropna()[30:]
        k = float(((z - z.mean()) ** 4).mean() / z.var() ** 2)
        ann_vol = float(r.std() * np.sqrt(365))
        # days to know sigma to +-10% (1 s.e.): Var(s^2)/s^4 = (k-1)/n ; se(s)/s ~ 0.5*sqrt((k-1)/n)
        n_vol = (k - 1) / (4 * 0.10 ** 2)
        # years to detect +5%/yr alpha at a tracking error of half the asset's vol (typical timing overlay)
        te = 0.5 * ann_vol
        learn[sym] = dict(ann_vol_pct=round(ann_vol * 100, 1), kurtosis_standardised=round(k, 1),
                          days_to_vol_pm10pct=round(n_vol), years_to_alpha5_80pct=round((Z * te / 0.05) ** 2, 1),
                          tracking_error_assumed_pct=round(te * 100, 1))
    out = dict(power=rows, learnability=learn)
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(f"{OUT}/brk1_power.json", "w"), indent=1)
    print(pd.DataFrame(rows).drop(columns="source").to_string(index=False))
    print(json.dumps(learn, indent=1))


if __name__ == "__main__":
    main()
