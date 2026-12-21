#!/usr/bin/env python3
"""DIR-2: breadth test of the DIR-1 trend (H1) and flight-to-safety (H8) leads (research/direction/PREREG_DIR2.md).
Scores and abstention are DIR-1's, unchanged. Run after dir2_data.py: python3 research/direction/dir2.py"""
import os, sys, json, math, gzip
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dir1  # noqa: E402
from dir2_data import TICKERS, fname, DATA  # noqa: E402

START = pd.Timestamp("2004-01-01", tz="UTC")
END = pd.Timestamp("2025-06-30", tz="UTC")
HAVENS = {"ZN=F": 1, "ZB=F": 1, "JPY=X": -1, "CHF=X": -1}


def load_px(tk):
    df = pd.read_csv(os.path.join(DATA, fname(tk)))
    df["t"] = pd.to_datetime(df["t"], utc=True)
    df["avail"] = pd.to_datetime(df["available_at"], utc=True)
    df = df[df["t"] < dir1.HOLD].sort_values("avail").reset_index(drop=True)
    return df


def grid(tk, invert=False):
    px = load_px(tk)
    if invert:
        px["close"] = 1.0 / px["close"]
    days = pd.date_range(px["avail"].iloc[0].normalize(), END, freq="D")
    j = dir1.asof_index(px, pd.Series(days))
    new = np.r_[False, j[1:] != j[:-1]] & (j >= 0)
    D = pd.DataFrame({"day": days[new], "row": j[new]}).reset_index(drop=True)
    c, rows = px["close"].values, D["row"].values
    L = 0 if tk.endswith("-USD") else 1
    ex = {}
    for h in (1, 5, 21):
        v = np.full(len(D), np.nan)
        for m in range(len(D) - h - L):
            v[m] = c[rows[m + h + L]] / c[rows[m + L]] - 1
        ex[h] = v
    return D, c, ex


def trend_score(tk, D, c):
    rows = D["row"].values
    lr = np.r_[np.nan, np.diff(np.log(c))]
    sig60 = pd.Series(lr).rolling(60, min_periods=60).std().values
    ks = (28, 91, 182) if tk.endswith("-USD") else (20, 63, 126)
    comps = []
    for k in ks:
        r = np.full(len(rows), np.nan)
        ok = rows - k >= 0
        r[ok] = np.log(c[rows[ok]] / c[rows[ok] - k])
        comps.append(np.clip(r / (sig60[rows] * math.sqrt(k)), -3, 3))
    return dir1.rowwise_mean(comps, 3)


def safety_score(D):
    days = D["day"]
    spx, vix = dir1.load("y_spx_lh", ["close"]), dir1.load("y_vix_lh", ["close"])
    i_s, i_v = dir1.asof_index(spx, days), dir1.asof_index(vix, days)
    spx5 = np.log(dir1.cur_value(spx, "close", i_s) / dir1.lag_value(spx, "close", i_s, 5))
    vix5 = np.log(dir1.cur_value(vix, "close", i_v) / dir1.lag_value(vix, "close", i_v, 5))
    return dir1.rowwise_mean([-dir1.trailing_z(spx5, days), dir1.trailing_z(vix5, days)], 2)


def panel(kind):
    cal = pd.date_range(START, END, freq="D")
    pos = {d: i for i, d in enumerate(cal)}
    C, U, U5, U21, per = [], [], [], [], {}
    names = TICKERS if kind == "T1" else list(HAVENS)
    for tk in names:
        D, c, ex = grid(tk, invert=(kind == "T2" and HAVENS[tk] < 0))
        s = trend_score(tk, D, c) if kind == "T1" else safety_score(D)
        call = dir1.calls_from(s, D["day"])
        m = (D["day"] >= START).values & np.isfinite(call) & np.isfinite(ex[1])
        if m.sum() < 500:
            per[tk] = dict(dropped=True, decisions=int(m.sum()))
            continue
        arr = [np.full(len(cal), np.nan) for _ in range(4)]
        idx = np.array([pos[d] for d in D["day"][m]])
        arr[0][idx] = call[m]
        for a, h in zip(arr[1:], (1, 5, 21)):
            v = ex[h][m]
            a[idx] = np.where(np.isfinite(v), (v > 0).astype(float), np.nan)
        C.append(arr[0]); U.append(arr[1]); U5.append(arr[2]); U21.append(arr[3])
        e, n, hit = dir1.eh(call[m], arr[1][idx])
        pre = (D["day"][m] < dir1.SEG).values
        per[tk] = dict(calls=n, coverage=float((call[m] != 0).mean()), hit=hit, eh=e,
                       eh_pre2020=dir1.eh(call[m][pre], arr[1][idx][pre])[0],
                       eh_2020=dir1.eh(call[m][~pre], arr[1][idx][~pre])[0],
                       always_up=float(np.nanmean(arr[1][idx][call[m] != 0])))
    return cal, np.array(C), np.array(U), np.array(U5), np.array(U21), per


def pooled(C, U, mask=None):
    num = den = 0
    for c, u in zip(C, U):
        if mask is not None:
            c = np.where(mask, c, np.nan)
        e, n, _ = dir1.eh(c, u)
        if n and np.isfinite(e):
            num += e * n
            den += n
    return num / den if den else np.nan


def run():
    out, pv = {}, {}
    for kind in ("T1", "T2"):
        cal, C, U, U5, U21, per = panel(kind)
        obs = pooled(C, U)
        N = len(cal)
        ge = tot = 0
        for k in range(30, N - 29, 5):
            v = pooled(np.roll(C, k, axis=1), U)
            if np.isfinite(v):
                tot += 1
                ge += v >= obs - 1e-12
        p = ge / tot
        pv[kind] = p
        pre = (cal < dir1.SEG)
        kept = [k for k, v in per.items() if not v.get("dropped")]
        out[kind] = dict(markets=len(kept), dropped=[k for k, v in per.items() if v.get("dropped")],
                         pooled_eh=obs, p_shift=p, shifts=tot,
                         pooled_eh_pre2020=pooled(C, U, pre), pooled_eh_2020=pooled(C, U, ~pre),
                         share_markets_eh_pos=float(np.mean([per[k]["eh"] > 0 for k in kept])),
                         calls=int(sum(per[k]["calls"] for k in kept)),
                         pooled_eh_h5=pooled(C, U5), pooled_eh_h21=pooled(C, U21), per_market=per)
    d1 = json.load(open(os.path.join(dir1.OUT, "dir1.json")))
    allp = {k: v["p_shift"] for k, v in d1["tests"].items()} | pv
    adj = dir1.holm(allp)
    for kind in ("T1", "T2"):
        o = out[kind]
        o["holm_p_12"] = adj[kind]
        o["gate"] = dict(holm=adj[kind] < 0.05, segments=o["pooled_eh_pre2020"] > 0 and o["pooled_eh_2020"] > 0,
                         breadth=o["share_markets_eh_pos"] >= 0.6)
        o["pass"] = all(o["gate"].values())
    out["dir1_reference"] = {"btc_H1_eh": d1["tests"]["H1"]["eh"], "gold_H8_eh": d1["tests"]["H8"]["eh"]}
    out["holm_family"] = adj
    with open(os.path.join(dir1.OUT, "dir2.json"), "w") as f:
        json.dump(out, f, indent=1, default=lambda o: None if (isinstance(o, float) and not math.isfinite(o)) else float(o))
    return out


if __name__ == "__main__":
    o = run()
    for kind in ("T1", "T2"):
        v = o[kind]
        print(kind, {k: (round(x, 4) if isinstance(x, float) else x) for k, x in v.items() if k != "per_market"})
        for tk, r in v["per_market"].items():
            print("  ", tk, {k: (round(x, 4) if isinstance(x, float) else x) for k, x in r.items()})
