#!/usr/bin/env python3
"""BRK-2: slow demand-flow signals for BTC (PREREG_BRK2.md, commit 6ae27b311). Writes out/brk2_results.json."""
import json, os
import numpy as np
import pandas as pd
from scipy.stats import rankdata

BDATA = os.environ.get("BDATA", "/home/user/bdata")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
CUT = pd.Timestamp("2025-07-01")
A, B = pd.Timestamp("2019-01-01"), pd.Timestamp("2025-06-30")
NB = 5000
rng = np.random.default_rng(20261222)
HALF_COST = 0.00175 / 2


def daily(df, col):
    s = df.set_index("t")[col]
    s.index = s.index.tz_convert(None).normalize()
    return s[~s.index.duplicated(keep="last")].sort_index()


def load():
    h = pd.read_parquet(f"{BDATA}/BTCUSDT_1h.parquet").set_index("t")["c"]
    c = h.resample("D").last(); c.index = c.index.tz_convert(None)
    st = daily(pd.read_parquet(f"{BDATA}/stable.parquet"), "supply")
    cb = daily(pd.read_parquet(f"{BDATA}/cb_BTC-USD.parquet"), "c")
    ut = daily(pd.read_parquet(f"{BDATA}/cb_USDT-USD.parquet"), "c")
    cm = pd.read_parquet(f"{BDATA}/cm_btc.parquet")
    cm = pd.DataFrame({k: daily(cm, k) for k in ("FlowInExNtv", "FlowOutExNtv", "SplyCur")})
    idx = pd.date_range("2017-09-01", "2025-06-30", freq="D")
    d = pd.DataFrame(index=idx)
    d["c"] = c.reindex(idx)
    d["stable"] = st.reindex(idx).ffill()
    d["cb"] = cb.reindex(idx)
    d["usdt"] = ut.reindex(idx)
    d = d.join(cm.reindex(idx))
    assert d.index.max() < CUT
    return d


def signals(d):
    s = pd.DataFrame(index=d.index)
    s["F1"] = np.log(d.stable).diff(28)
    prem = d.cb / d.c - 1
    s["F2"] = prem.rolling(7, min_periods=5).mean()
    prem_adj = d.cb / (d.c * d.usdt) - 1
    s["F2_usdt_adj"] = prem_adj.rolling(7, min_periods=5).mean()
    net = (d.FlowInExNtv - d.FlowOutExNtv).rolling(7).sum() / d.SplyCur
    s["F3"] = net
    return s.shift(1)  # one full day publication lag


def resid(y, x):
    X = np.c_[np.ones(len(x)), x]
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return y - X @ b


def spearman_boot(a, b, block, sign):
    ra, rb = rankdata(a), rankdata(b)
    ra = (ra - ra.mean()) / ra.std(); rb = (rb - rb.mean()) / rb.std()
    obs = float((ra * rb).mean()) * sign
    n = len(a); nb = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(NB, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(NB, -1)[:, :n] % n
    bs = np.empty(NB)
    for i in range(NB):  # re-rank each resample
        x, y = rankdata(a[idx[i]]), rankdata(b[idx[i]])
        bs[i] = np.corrcoef(x, y)[0, 1] * sign
    p = float(max(((bs - bs.mean()) >= obs).mean(), 1 / NB))
    return obs, p


def overlay(d, sig, sign):
    r = np.log(d.c).diff().shift(-1)  # return from close t to t+1
    trend = np.log(d.c / d.c.shift(30))
    pos = (trend > 0).astype(float)
    med = sig.rolling(365, min_periods=180).median()
    fav = (sign * (sig - med) > 0)
    scale = np.where(med.isna(), 1.0, np.where(fav, 1.0, 0.5))
    out = {}
    for name, p in (("tsmom", pos), ("overlay", pos * scale)):
        p = pd.Series(p, index=d.index)
        pnl = p * r - p.diff().abs().fillna(0) * HALF_COST
        out[name] = pnl
    res = {}
    for h, a, b in (("2019-2021", "2019-01-01", "2021-12-31"), ("2022-2025H1", "2022-01-01", "2025-06-29")):
        def cagr(x):
            x = x[a:b].dropna(); return float(np.exp(x.sum() * 365 / len(x)) - 1) * 100
        res[h] = dict(tsmom=round(cagr(out["tsmom"]), 2), overlay=round(cagr(out["overlay"]), 2),
                      diff=round(cagr(out["overlay"]) - cagr(out["tsmom"]), 2))
    res["gate"] = all(res[h]["diff"] >= 2.0 for h in ("2019-2021", "2022-2025H1"))
    return res


def main():
    d = load(); s = signals(d)
    trend = np.log(d.c / d.c.shift(30))
    spec = {"F1": (+1, 14), "F2": (+1, 7), "F3": (-1, 7)}
    res = {}
    for k, (sign, hz) in spec.items():
        y = np.log(d.c.shift(-hz) / d.c)
        df = pd.DataFrame({"s": s[k], "y": y, "t": trend})[A:B].dropna()
        rs, ry = resid(df.s.values, df.t.values), resid(df.y.values, df.t.values)
        obs, p = spearman_boot(rs, ry, 2 * hz, sign)
        raw, praw = spearman_boot(df.s.values, df.y.values, 2 * hz, sign)
        halves = {}
        for h, a, b in (("2019-2021", "2019", "2021"), ("2022-2025H1", "2022", "2025")):
            x = df[a:b]
            halves[h] = round(float(pd.Series(resid(x.s.values, x.t.values)).corr(
                pd.Series(resid(x.y.values, x.t.values)), method="spearman")) * sign, 3)
        res[k] = dict(n=len(df), ic_trend_adj_signed=round(obs, 4), p=p, ic_raw_signed=round(raw, 4), p_raw=praw,
                      halves_trend_adj_signed=halves, economic=overlay(d, s[k], sign))
    # reported: USDT-adjusted premium
    y = np.log(d.c.shift(-7) / d.c)
    df = pd.DataFrame({"s": s["F2_usdt_adj"], "y": y, "t": trend})[A:B].dropna()
    obs, p = spearman_boot(resid(df.s.values, df.t.values), resid(df.y.values, df.t.values), 14, +1)
    res["F2_usdt_adj_reported"] = dict(n=len(df), ic_trend_adj_signed=round(obs, 4), p=p)
    ids = ["F1", "F2", "F3"]; ps = np.array([res[k]["p"] for k in ids]); order = np.argsort(ps); run = 0
    for i, j in enumerate(order):
        run = max(run, min(1.0, (3 - i) * ps[j])); res[ids[j]]["holm"] = round(run, 4)
    for k in ids:
        res[k]["pass"] = bool(res[k]["holm"] < 0.05 and res[k]["economic"]["gate"])
    os.makedirs(OUT, exist_ok=True)
    json.dump(res, open(f"{OUT}/brk2_results.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
