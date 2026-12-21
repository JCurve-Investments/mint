#!/usr/bin/env python3
"""REV-1 core: panel, opportunity labels, oracle swings, strategy simulator (PREREG_REV1.md sections 1-3)."""
import json, os
import numpy as np
import pandas as pd

RDATA = os.environ.get("RDATA", "/home/user/rdata")
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CUT = pd.Timestamp("2025-07-01")
D_SEG = (pd.Timestamp("2020-01-01"), pd.Timestamp("2022-12-31"))
C_SEG = (pd.Timestamp("2023-01-01"), pd.Timestamp("2025-06-30"))
CFG = {
    "btc": dict(lag=0, fee=0.0005, slip=0.0003, vol_slip=0.02, ann=365, target=0.40),
    "gold": dict(lag=1, fee=0.0005, slip=0.0007, vol_slip=0.02, ann=252, target=0.12),
}
FEATS = ["f1_mom_z", "f2_ma200", "f3_dist_high", "f4_vol_regime", "f5_vol_compress", "f6_volume", "f7_vix_z",
         "f8_spx_60", "f9_usd_60", "f10_rate_60", "f11_crowd", "f12_ret_365"]


def _yahoo(name, lag):
    s = pd.read_parquet(f"{RDATA}/{name}.parquet").set_index("date").c
    return s.shift(lag) if lag else s


def panel(asset):
    """Daily panel; every column at row t uses data known at close t."""
    if asset == "btc":
        px = pd.read_parquet(f"{RDATA}/btc_1d.parquet").set_index("date")
        df = pd.DataFrame({"c": px.c, "vol": px.qv})
        fund = pd.read_parquet(f"{RDATA}/btc_funding.parquet").set_index("date").rate
        df["f11_crowd"] = fund.reindex(df.index).rolling(7, min_periods=5).mean() * 3 * 365
        mlag = 0
    else:
        px = pd.read_parquet(f"{RDATA}/gold_1d.parquet").set_index("date")
        df = pd.DataFrame({"c": px.c, "vol": px.v.replace(0, np.nan)})
        cot = pd.read_parquet(f"{RDATA}/gold_cot.parquet").set_index("date").mm_net_oi
        cot.index = cot.index + pd.Timedelta(days=3)  # published Friday for Tuesday report
        z = (cot - cot.rolling(156, min_periods=52).mean()) / cot.rolling(156, min_periods=52).std()
        df["f11_crowd"] = z.reindex(df.index.union(z.index)).ffill().reindex(df.index)
        mlag = 1  # US closes come after the 13:30 ET settlement
    assert df.index.max() < CUT, "holdout loaded"
    df = df[df.c > 0].copy()
    lp = np.log(df.c)
    df["r"] = lp.diff()
    df["sigma"] = np.sqrt((df.r ** 2).ewm(span=20, min_periods=20).mean())
    s20 = df.r.rolling(20).std()
    ann = CFG[asset]["ann"]
    df["f1_mom_z"] = (lp - lp.shift(30)) / (df.sigma * np.sqrt(30))
    df["f2_ma200"] = lp - np.log(df.c.rolling(200).mean())
    df["f3_dist_high"] = lp - np.log(df.c.rolling(ann).max())
    df["f4_vol_regime"] = np.log(s20 / s20.rolling(ann).median())
    df["f5_vol_compress"] = np.log(df.r.rolling(10).std() / df.r.rolling(60).std())
    df["f6_volume"] = np.log(df.vol.rolling(5).mean() / df.vol.rolling(60).mean())
    idx = df.index
    def mac(name):  # as-of join: last value dated <= t (after lag)
        s = _yahoo(name, 0)
        s = s.reindex(s.index.union(idx)).ffill()
        s = s.shift(1) if mlag else s  # gold: previous US close
        return s.reindex(idx)
    vix, spx, dxy, tnx = mac("vix"), mac("spx"), mac("dxy"), mac("tnx")
    # 252/60 US sessions expressed on this asset's clock: use calendar-equivalent windows
    w60 = 84 if asset == "btc" else 60
    w252 = 365 if asset == "btc" else 252
    df["f7_vix_z"] = (vix - vix.rolling(w252).mean()) / vix.rolling(w252).std()
    df["f8_spx_60"] = np.log(spx / spx.shift(w60))
    df["f9_usd_60"] = np.log(dxy / dxy.shift(w60))
    df["f10_rate_60"] = tnx - tnx.shift(w60)
    df["f12_ret_365"] = lp - lp.shift(w252)
    # quant base (conventional base C)
    if asset == "btc":
        sig = (lp - lp.shift(30)) > 0
    else:
        sig = df.c.rolling(50).mean() > df.c.rolling(200).mean()
    df["base_sig"] = sig.astype(float)
    df["vsize"] = np.minimum(1.0, CFG[asset]["target"] / (df.sigma * np.sqrt(ann)))
    df["base_w"] = df.base_sig * df.vsize
    df["cost_unit"] = CFG[asset]["fee"] + CFG[asset]["slip"] + CFG[asset]["vol_slip"] * df.sigma.fillna(0.03)
    return df


def mint_positions(asset, idx):
    j = json.load(open(os.path.join(RDATA, f"replay_{asset}.json")))  # copy of origin/main docs/timemachine
    d = pd.DataFrame(j["days"], columns=["date", "price", "eq", "eq_frozen", "eq_bh", "regime", "pos"])
    d["date"] = pd.to_datetime(d.date)
    d = d.set_index("date")
    d = d[d.index < CUT]
    return d["pos"].reindex(idx).ffill(), d["eq"].reindex(idx).ffill()


def labels(df, asset, k, side=1, maxh=250):
    """L_t: net log return (theta units) of a side-trade entered at execution close, trailing stop theta."""
    lag = CFG[asset]["lag"]
    lp = np.log(df.c.values)
    th = k * df.sigma.values
    cu = df.cost_unit.values
    n = len(lp)
    out = np.full(n, np.nan)
    raw = np.full(n, np.nan)
    hold = np.full(n, np.nan)
    for t in range(n):
        e = t + lag
        if not np.isfinite(th[t]) or e >= n - 1:
            continue
        best = lp[e]
        done = False
        for j in range(e + 1, min(n, e + 1 + maxh)):
            x = side * lp[j]
            if x > side * best:
                best = lp[j]
            if side * lp[j] <= side * best - th[t] or j == e + maxh:
                g = side * (lp[j] - lp[e]) - cu[e] - cu[j]
                out[t], raw[t], hold[t] = g / th[t], g, j - e
                done = True
                break
        if not done:
            pass  # trade still open at data end: label unknown
    return out, raw, hold


def swings(df, k):
    """Directional-change zigzag on log close; theta fixed at the previous extreme. Returns list of dicts."""
    lp = np.log(df.c.values)
    sg = df.sigma.values
    dates = df.index
    n = len(lp)
    i0 = int(np.argmax(np.isfinite(sg)))
    mode, ext, exi = 1, lp[i0], i0  # start looking for an up swing from i0 (ext = running low)
    mode = 0
    hi, hii, lo, loi = lp[i0], i0, lp[i0], i0
    out = []
    th = k * sg[i0]
    last_ext_i = i0
    for i in range(i0 + 1, n):
        if mode == 0:  # undetermined
            if lp[i] > hi: hi, hii = lp[i], i
            if lp[i] < lo: lo, loi = lp[i], i
            if lp[i] - lo >= th: mode, ext, exi, last_ext_i, conf = 1, lp[i], i, loi, i
            elif hi - lp[i] >= th: mode, ext, exi, last_ext_i, conf = -1, lp[i], i, hii, i
            continue
        if mode * (lp[i] - ext) > 0:
            ext, exi = lp[i], i
        if mode * (ext - lp[i]) >= th:  # reversal confirmed: swing [last_ext_i -> exi] complete
            out.append(dict(dir=mode, start=dates[last_ext_i], conf=dates[conf], end=dates[exi], end_conf=dates[i],
                            i0=last_ext_i, ic=conf, i1=exi, ie=i, theta=th, A=mode * (lp[exi] - lp[last_ext_i])))
            th = k * sg[exi]
            mode, last_ext_i, conf = -mode, exi, i
            ext, exi = lp[i], i
            # confirmation of the new swing is immediate (price already theta off the extreme)
    return out


def simulate(df, asset, w, band=0.1, lag=None):
    """w: target weight decided at close t. Returns daily net return series (index = return date).
    lag=0 with band=0 treats w as the already-held position (used for the published MINT replay)."""
    lag = CFG[asset]["lag"] if lag is None else lag
    w = pd.Series(w, index=df.index).fillna(0).values
    n = len(w)
    held = np.zeros(n)
    cur = 0.0
    for t in range(n):
        x = w[t]
        if (x == 0 and cur != 0) or (x != 0 and cur == 0) or abs(x - cur) > band:
            cur = x
        held[t] = cur
    exe = np.roll(held, lag)
    if lag:
        exe[:lag] = 0
    r = df.r.values
    gross = np.zeros(n)
    gross[1:] = exe[:-1] * (np.exp(r[1:]) - 1)
    cost = np.abs(np.diff(np.r_[0, exe])) * df.cost_unit.values
    net = gross - cost
    return pd.DataFrame({"exe": exe, "gross": gross, "cost": cost, "net": np.nan_to_num(net)}, index=df.index)


def seg(s, a, b):
    return s[(s.index >= a) & (s.index <= b)]


def perf(net, ann):
    net = np.asarray(net)
    eq = np.cumprod(1 + net)
    yrs = len(net) / ann
    dd = (eq / np.maximum.accumulate(eq) - 1).min()
    sd = net.std()
    return dict(total_pct=round((eq[-1] - 1) * 100, 1), cagr_pct=round((eq[-1] ** (1 / yrs) - 1) * 100, 1),
                sharpe=round(net.mean() / sd * np.sqrt(ann), 2) if sd > 0 else 0.0, maxdd_pct=round(dd * 100, 1))


def block_boot_mean(x, block=20, reps=5000, seed=1):
    """One-sided p for mean(x) > 0 (circular block bootstrap of the centred series), mean and 90% CI."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    st = rng.integers(0, n, size=(reps, nb))
    ix = (st[:, :, None] + np.arange(block)[None, None, :]).reshape(reps, -1)[:, :n] % n
    bm = x[ix].mean(1)
    m = x.mean()
    p = float(((bm - m) >= m).mean())
    return dict(mean=float(m), ci90=[float(np.quantile(bm, 0.05)), float(np.quantile(bm, 0.95))], p=p, n=n)
