#!/usr/bin/env python3
"""MI-1 Track C: event lists and point-in-time cause features. NO forward return is computed here."""
import os, sys, re, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); WM = os.environ.get("WM", "/tmp/mi1/why_moved")
sys.path.insert(0, os.path.join(HERE, "..", "..", "timemachine", "data")); import pit  # noqa: E402
CUT = pd.Timestamp("2025-07-01", tz="UTC"); Z_BTC = 3.0; H = pd.Timedelta("1h")

def minute(n):
    d = pd.read_parquet(f"{WM}/{n}.parquet").set_index("t"); assert d.index.max() < CUT
    d = d.reindex(pd.date_range(d.index[0], d.index[-1], freq="1min")); d[["v", "tb"]] = d[["v", "tb"]].fillna(0)
    d["c"] = d.c.ffill(); d["o"] = d.o.fillna(d.c); return d

def releases():
    out = []
    for n, k in (("e_fomc_release", "FOMC"), ("e_cpi_release", "CPI"), ("e_nfp_release", "NFP")):
        out += [(pd.Timestamp(r["t"]), k) for r in pit.series(n)]
    return pd.DataFrame(out, columns=["t", "k"]).query("t < @CUT").sort_values("t").reset_index(drop=True)

def btc_events():
    p = minute("perp_BTCUSDT"); lc = np.log(p.c)
    g = p.resample("1h"); h = pd.DataFrame({"v": g.v.sum(), "tb": g.tb.sum(), "c": g.c.last()})  # index = window start
    h["r"] = np.log(h.c).diff(); h["sig"] = np.sqrt((h.r ** 2).rolling(720).mean().shift(1)); h["z"] = h.r / h.sig
    # volume relative to the same hour of day over the previous 30 days (known at the window end)
    h["relv"] = np.log(h.v / h.v.groupby(h.index.hour).transform(lambda x: x.rolling(30).median().shift(1)))
    h["imb"] = 2 * h.tb / h.v - 1; h["imbz"] = (h.imb - h.imb.rolling(720).mean().shift(1)) / h.imb.rolling(720).std().shift(1)
    m = pd.read_parquet(f"{WM}/metrics.parquet").set_index("t"); oi = m.sum_open_interest.where(m.sum_open_interest > 0)
    # last OI record stamped at or before each hour boundary, at most 15 minutes old
    oi = oi.reindex(h.index.append(h.index[-1:] + H), method="ffill", tolerance=pd.Timedelta("15min"))
    h["doi"] = (np.log(oi.shift(-1)) - np.log(oi)).reindex(h.index)
    h["doi_q"] = h.doi.rolling(720, min_periods=400).rank(pct=True)  # rank among the last 30 days, this hour included
    lr = np.log(h.c); h["trend30"] = lr.shift(1) - lr.shift(721); h["pre24"] = lr.shift(1) - lr.shift(25)
    f = pd.DataFrame(pit.series("b_btc_funding_8h_v")); fc = [c for c in f.columns if c not in ("t", "available_at")][0]
    fs = pd.Series(f[fc].astype(float).values, pd.to_datetime(f.t, utc=True)).sort_index(); h["fund"] = fs.reindex(h.index, method="ffill")
    rel = releases(); h["rel"] = ""
    for t, k in zip(rel.t, rel.k):
        s = t.floor("1h")
        if s in h.index: h.loc[s, "rel"] = k
    b = h[(h.z.abs() >= Z_BTC) & (h.index + pd.Timedelta("26h") < CUT)]; keep, last = [], None
    for t in b.index:  # non-overlapping: next window starts at least 25 h after the last window ended
        if last is None or t >= last + pd.Timedelta("26h"): keep.append(t); last = t
    return b.loc[keep].copy(), h, p, len(b)

if __name__ == "__main__":
    e, h, p, nraw = btc_events(); print("raw", nraw, "kept", len(e)); print(e.groupby(e.index.year).size().to_dict()); print(e.rel.value_counts().to_dict())
    print(e[["z", "relv", "imb", "imbz", "doi", "doi_q"]].describe().to_string()); s = np.sign(e.z)
    print("up share", (s > 0).mean(), "flow same sign", (np.sign(e.imbz) == s).mean())
    for q in (.02, .05, .1, .2): print("OI rank <=", q, (e.doi_q <= q).sum(), "of", e.doi_q.notna().sum())
    print("hours", e.index.hour.value_counts().sort_index().to_dict()); print("relv<q", {x: int((e.relv < x).sum()) for x in (0, .5, .7, 1, 1.5, 2)})
    # news pages needed
    idx = pd.read_parquet(f"{WM}/news_cd.parquet").groupby("page").t.min(); xs = np.array([x.timestamp() for x in idx])
    def pg(t): return np.interp(t.timestamp(), xs, idx.index)
    P = set()
    for t in e.index[e.index < "2025-01-25"]: P |= set(range(int(pg(t - 24 * H)), int(pg(t + H)) + 1))
    print("pages", len(P)); json.dump(sorted(P), open(f"{WM}/pages.json", "w")); e.to_parquet(f"{WM}/ev_btc.parquet")
