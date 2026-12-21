#!/usr/bin/env python3
"""Table metrics for the lead thread: 1-session volatility accuracy of each exported model on the development period
2020-01-01..2025-06-30 (native session clock, next-session r² target, common rows). Descriptive.
Run after `study.py export`: python3 research/v3vol/metrics.py -> research/v3vol/out/metrics.json"""
import os, sys, csv, json, datetime as dt
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import study as S  # noqa: E402

res = {}
nom = json.load(open(os.path.join(S.OUT, "results.json")))
nom = nom.get("nominated") or nom.get("nominated_if_pending_fail")
for a in ("btc", "gold"):
    rows = list(csv.DictReader(open(os.path.join(S.OUT, f"forecasts_native_{a}.csv"))))
    rows = [r for r in rows if dt.date(2020, 1, 1) <= dt.date.fromisoformat(r["close_date"]) and r["r_next"] not in ("nan", "")]
    models = [k for k in rows[0] if k not in ("close_date", "r_next")]
    F = {m: np.array([float(r[m]) for r in rows]) for m in models}
    rn = np.array([float(r["r_next"]) for r in rows])
    ok = np.isfinite(rn)
    core = [m for m in models if not m.startswith("C7")]  # C7 starts later for BTC; score it separately
    for m in core:
        ok &= np.isfinite(F[m])
    out = {}
    for m in core:
        h = F[m][ok]; y = rn[ok] ** 2; z = rn[ok] / np.sqrt(h)
        out[m] = dict(qlike=round(float(S.qlike(h, y).mean()), 4),
                      corr_log_vol=round(float(np.corrcoef(np.log(h), np.log(y + 1e-12))[0, 1]), 3),
                      mae_vol_pct=round(float(np.mean(np.abs(np.sqrt(h) - np.abs(rn[ok])))) * 100, 4),
                      sd_z=round(float(z.std()), 3), share_abs_z_gt3=round(float(np.mean(np.abs(z) > 3)), 4))
    base, best = "B0_ewma20", nom[a]
    d = S.qlike(F[base][ok], rn[ok] ** 2) - S.qlike(F[best][ok], rn[ok] ** 2)
    p, mean, ci = S.C.block_boot_p(d, 20)
    res[a] = dict(n=int(ok.sum()), period=[rows[0]["close_date"], rows[-1]["close_date"]], models=out,
                  current="B0_ewma20", improved=best, qlike_gain_improved_vs_current=round(mean, 4),
                  gain_ci90=[round(x, 4) for x in ci], p_one_sided=p)
    print(a, json.dumps(res[a], indent=1))
json.dump(res, open(os.path.join(S.OUT, "metrics.json"), "w"), indent=1)
