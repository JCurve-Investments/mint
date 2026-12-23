#!/usr/bin/env python3
"""MI-1 Track C2: moves, cause labels and controls for every coin (point in time). NO post-move return is computed here.
mode 'net' = coin return minus trailing beta x BTC return; mode 'raw' = the coin's own return (Track C's definition)."""
import os, sys, functools
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
import universe as U
HERE, WP, OUT, CUT = U.HERE, U.WP, U.OUT, U.CUT; T = pd.Timedelta
sys.path.insert(1, os.path.join(HERE, "..", "why_moved")); import events as C  # noqa: E402  Track C code, read only
GRID = pd.date_range("2020-07-01", "2025-06-30 23:00", freq="1h", tz="UTC")

@functools.lru_cache(4)
def k5(s): d = pd.read_parquet(f"{WP}/k_{s}.parquet"); d["t"] = d.t.astype("datetime64[ns, UTC]"); assert d.t.max() < CUT; return d
def hourly(s):
    d = k5(s).set_index("t"); g = d.resample("1h"); h = pd.DataFrame({"v": g.v.sum(), "qv": g.qv.sum(), "tb": g.tb.sum(), "c": g.c.last(), "nb": g.c.count()}).reindex(GRID)
    h.loc[~(h.nb >= 12), ["v", "qv", "tb"]] = np.nan; h["r"] = np.log(h.c).diff(); return h
def rms(x): return np.sqrt((x ** 2).rolling(720, min_periods=600).mean().shift(1))
@functools.lru_cache(1)
def common():
    b = hourly("BTCUSDT"); b["z"] = b.r / rms(b.r); eu = C.minute("spot_EURUSDT"); er = np.log(eu.c.resample("1h").last()).diff()
    ez = (er / np.sqrt((er ** 2).rolling(720, min_periods=400).mean().shift(1))).reindex(GRID); rel = set(C.releases().t.dt.floor("1h")); return b, ez, pd.Series(GRID.isin(list(rel)), GRID)
def frame(s, mode):
    b, ez, rel = common(); h = hourly(s); rb = b.r
    if mode == "net":
        beta = (h.r.rolling(720, min_periods=600).cov(rb) / rb.where(h.r.notna()).rolling(720, min_periods=600).var()).shift(1); h["beta"] = beta.clip(0, 3); h["x"] = h.r - h.beta * rb
    else: h["beta"] = 0.0; h["x"] = h.r
    h["sig"] = rms(h.x); h["z"] = h.x / h.sig; h["sigraw"] = rms(h.r); h["btcz"] = b.z
    h["relv"] = np.log(h.v / h.v.groupby(h.index.hour).transform(lambda x: x.rolling(30, min_periods=20).median().shift(1)))
    imb = 2 * h.tb / h.v - 1; q = imb.rolling(720, min_periods=600); h["imbz"] = (imb - q.mean().shift(1)) / q.std().shift(1)
    m = pd.read_parquet(f"{WP}/m_{s}.parquet")
    if len(m):
        oi = pd.Series(m.oi.values, m.t.astype("datetime64[ns, UTC]")); oi = oi[oi > 0]; G2 = GRID.append(GRID[-1:] + T("1h")); oi = oi.reindex(G2, method="ffill", tolerance=T("15min"))
        h["doi"] = (np.log(oi.shift(-1)) - np.log(oi)).reindex(GRID); h["doi_q"] = h.doi.rolling(720, min_periods=400).rank(pct=True)
    else: h["doi"] = h["doi_q"] = np.nan
    cx = h.x.fillna(0).cumsum(); h["trend30"] = cx.shift(1) - cx.shift(721); h["pre24"] = cx.shift(1) - cx.shift(25)
    f = pd.read_parquet(f"{WP}/f_{s}.parquet"); h["fund"] = pd.Series(f.f.values, f.t.astype("datetime64[ns, UTC]").dt.floor("1h")).groupby(level=0).last().reindex(GRID, method="ffill", limit=12) if len(f) else np.nan
    h["eurz"] = ez; h["SCHED"] = rel; return h
def coin_events(a):
    s, mode, zt, q = a; h = frame(s, mode); inU = np.zeros(len(h), bool); rk = np.full(len(h), np.nan)
    for r in q: i = (GRID >= r[0]) & (GRID < r[1]); inU |= i; rk[i] = r[2]
    h["rank"] = rk; b = h[inU & (h.z.abs() >= zt) & (GRID + T("26h") < CUT) & h.relv.notna() & h.imbz.notna()]; keep, last = [], None
    for t in b.index:
        if last is None or t >= last + T("26h"): keep.append(t); last = t
    e = b.loc[keep].copy(); e.insert(0, "coin", s); e["nraw"] = len(b); e.index.name = "t"; return e.reset_index()
def label(e, relv_cut=1.0, oi_cut=0.05):
    e = e.sort_values(["t", "coin"], ignore_index=True); s = np.sign(e.z); e["s"] = s; e["hasoi"] = e.doi_q.notna(); e["MACRO"] = e.eurz * s >= 2
    e["INFO"] = e.SCHED | e.MACRO; e["FORCED"] = (e.doi_q <= oi_cut) & (e.imbz * s > 0); e["THIN"] = e.relv < relv_cut; e["NOID"] = ~(e.INFO | e.FORCED | e.THIN)
    yr = e.t.dt.year; e["half"] = np.where(e.t < "2023-01-01", 1, 2); e["day"] = e.t.dt.floor("1D"); e["week"] = (e.t - pd.Timestamp("2020-06-29", tz="UTC")).dt.days // 7
    e["C_absz"] = np.log(e.z.abs()); e["C_vol"] = np.log(e.sig); e["C_trend"] = s * np.sign(e.trend30); e["C_pre"] = (s * e.pre24 / (e.sig * 24 ** .5)).clip(-6, 6); e["C_fund"] = (s * e.fund * 1e4).clip(-30, 30).fillna(0)
    e["C_dir"] = s; e["C_btc"] = (s * e.btcz).clip(-6, 6).fillna(0); e["C_rank"] = np.log(e["rank"]); e["C_nooi"] = (~e.hasoi).astype(float)
    for k in (1, 2, 3): e[f"C_h{k}"] = (e.t.dt.hour // 6 == k).astype(float)
    for y in range(2021, 2026): e[f"C_y{y}"] = (yr == y).astype(float)
    e["tier"] = np.where(e["rank"] <= 10, 1, np.where(e["rank"] <= 25, 2, 3)); e["breadth"] = e.groupby("t").coin.transform("size"); return e
def events(mode="net", zt=3.0, cache=True):
    f = f"{WP}/ev_{mode}_{zt}.parquet"
    if not (cache and os.path.exists(f)):
        u = pd.read_csv(f"{OUT}/universe.csv", parse_dates=["q0", "q1"]); q = {s: list(zip(g.q0, g.q1, g["rank"])) for s, g in u.groupby("s")}
        if mode == "raw": q["BTCUSDT"] = [(pd.Timestamp("2020-09-01", tz="UTC"), CUT, 1)]
        with ProcessPoolExecutor(3) as ex: P = list(ex.map(coin_events, [(s, mode, zt, v) for s, v in sorted(q.items())]))
        pd.concat([p for p in P if len(p)]).to_parquet(f, index=False)
    return pd.read_parquet(f)
if __name__ == "__main__":
    for m in ("net", "raw"):
        e = events(m); e = label(e[e.coin != "BTCUSDT"]); print(m, "raw rows", int(e.groupby("coin").nraw.first().sum()), "kept", len(e), "coins", e.coin.nunique(), "hasoi", int(e.hasoi.sum()))
        print(e.groupby(e.t.dt.year)[["INFO", "SCHED", "MACRO", "FORCED", "THIN", "NOID", "hasoi"]].sum().assign(n=e.groupby(e.t.dt.year).size()).to_string()); print(e[["z", "relv", "imbz", "doi", "doi_q", "beta", "sig"]].describe().round(3).to_string())
