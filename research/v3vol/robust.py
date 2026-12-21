#!/usr/bin/env python3
"""V3-VOL robustness and descriptive checks (NOT tests; no claims rest on them). Development data only.
Run after study.py: python3 research/v3vol/robust.py -> research/v3vol/out/robustness.json"""
import os, sys, json, datetime as dt
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import study as S  # noqa: E402

PERIODS = ((2013, 2019), (2020, 2022), (2023, 2025))


def sub(A, fb, fc, b, c):
    out = {}
    for y0, y1 in PERIODS:
        msk = np.array([dt.date(y0, 1, 1) <= d <= dt.date(y1, 12, 31) for d in A.days])
        if not np.any(msk & np.isfinite(fb) & np.isfinite(fc)):
            continue
        o = S.score(A, np.where(msk, fb, np.nan), fc, b, c, start=dt.date(y0, 1, 1))[0]
        out[f"{y0}-{y1}"] = dict(n=o["n"], gain=round(o["gain"], 4), p=o["p"])
    return out


def horizon_table(A, h):
    r = A.r; r2 = r ** 2; okp = np.isfinite(r)
    tgt = S.fwd_mean(r2, h)
    f = {"B0_ewma20": S.ewma(r)}
    X1 = S.har_level(np.abs(r)); f["B1_har_abs"] = S.walk_level(X1, np.abs(r), r2, okp & np.isfinite(X1).all(1), h=h)
    X2 = S.har_level(np.sqrt(A.pk_raw)); f["B2_range_har"] = S.walk_level(X2, np.abs(r), r2, okp & np.isfinite(X2).all(1), h=h)
    i0 = int(np.searchsorted(np.array(A.days), S.SCORE_FROM[A.asset])) - 2
    f["B3_garch"] = S.garch_walk(r, i0, False, hs=(h,))[h]
    f["B4_gjr"] = S.garch_walk(r, i0, True, hs=(h,))[h]
    for k in ("C1", "C7"):
        f[k] = S.models_for(A, h=h, which={k})[k][0]
    out = {}
    for rows, keys in (("all_C1_rows", [k for k in f if k != "C7"]), ("C7_rows", list(f))):
        sel = np.array([d >= S.SCORE_FROM[A.asset] for d in A.days]) & np.isfinite(tgt)
        for k in keys:
            sel &= np.isfinite(f[k])
        # non-overlapping scoring every h rows keeps the numbers comparable across h
        idx = np.flatnonzero(sel)[::h]
        out[rows] = dict(n=len(idx), first=str(A.days[idx[0]]),
                         qlike={k: round(float(S.qlike(f[k][idx], tgt[idx]).mean()), 4) for k in keys},
                         corr_log={k: round(float(np.corrcoef(np.log(f[k][idx]), np.log(tgt[idx] + 1e-12))[0, 1]), 3) for k in keys})
    return out, f


def tracking(A, f):
    """Vol-targeting view: z = r_{t+1}/sqrt(forecast); ideal sd 1, few |z|>3."""
    r = A.r
    rn = np.r_[r[1:], np.nan]
    sel = np.array([d >= S.SCORE_FROM[A.asset] for d in A.days]) & np.isfinite(rn)
    for v in f.values():
        sel &= np.isfinite(v)
    out = {}
    for k, v in f.items():
        z = rn[sel] / np.sqrt(v[sel])
        out[k] = dict(sd_z=round(float(z.std()), 3), share_abs_z_gt3=round(float(np.mean(np.abs(z) > 3)), 4),
                      mean_abs_err_vol=round(float(np.mean(np.abs(np.sqrt(v[sel]) - np.abs(rn[sel])))), 6))
    return dict(n=int(sel.sum()), first=str(A.days[np.flatnonzero(sel)[0]]), models=out)


def main():
    res = {}
    for a in ("btc", "gold"):
        A = S.Asset(a).build_terms()
        R = res[a] = {}
        fb, fc, _ = S.same_rows_pair(A, "B2", "C1")
        R["T1T2_subperiods"] = sub(A, fb, fc, "B2", "C1")
        fb, fc, _ = S.same_rows_pair(A, "C1", "C3")
        R["C3_subperiods"] = sub(A, fb, fc, "C1", "C3")
        if a == "gold":  # timing robustness: GVZ/VIX from the previous day
            keep = dict(A.terms)
            A.terms["C3"] = np.r_[[[np.nan]], keep["C3"][:-1]]
            fb, fc, _ = S.same_rows_pair(A, "C1", "C3"); o = S.score(A, fb, fc, "C1", "C3")[0]
            R["C3_lag1"] = dict(gain=o["gain"], p=o["p"], n=o["n"])
            A.terms = keep
        # IMV-selected (descriptive; selection used the same data)
        for h in (1, 5, 21):
            t, f = horizon_table(A, h)
            R[f"horizon_{h}"] = t
            if h == 1:
                R["tracking_h1"] = tracking(A, f)
        print(a, json.dumps(R, indent=0)[:3000], flush=True)
    json.dump(res, open(os.path.join(S.OUT, "robustness.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
