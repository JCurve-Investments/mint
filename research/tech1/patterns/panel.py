"""TECH-1 panel: cleaned prices, market facts, pattern events and outcomes. usage: panel.py build. Writes to E8_RAW/tech1 only."""
import os, sys, zlib, numpy as np, pandas as pd
from multiprocessing import Pool
from detect import *
R = os.environ.get("E8_RAW", "/tmp/e8/raw") + "/tech1"; END = pd.Timestamp("2025-07-01"); HS = (1, 5, 10, 20, 60)
STABLE = ("WBTC", "PAXG", "BTCST", "WBETH", "BFUSD", "UST", "USD", "EUR", "BTC", "XAUT", "BKRW", "IDRT", "BIDR", "TRY", "AUD", "GBP", "RUB", "UAH", "NGN", "TUSD", "FDUSD", "DAI", "USDE", "RLUSD")
FACTS = ["r5", "r20", "r60", "r250", "from_high", "from_low", "vol_ratio", "high20", "low20", "high55", "low55"]
def load():
    y = pd.read_parquet(f"{R}/yahoo.parquet"); y = y[y.date < END]; f = y.adj / y.c
    for k in "ohlc": y[k] = y[k] * f
    y["turn"] = y.v * y.c; c = pd.read_parquet(f"{R}/coins.parquet"); c = c[c.date < END]; c["base"] = c.m.str[:-4]; c = c[~c.base.isin(STABLE) | (c.m == "BTCUSDT")]
    c["kind"] = "coin"; c["role"] = np.where([zlib.crc32(b"tech1" + s.encode()) % 2 for s in c.m], "e", "p"); c.loc[c.m == "BTCUSDT", ["kind", "role"]] = "btc", "t"; c["turn"] = c.v; return pd.concat([y, c])[["m", "kind", "role", "date", "o", "h", "l", "c", "turn"]]
def one(a):
    (m, kind, role), d = a; d = d.sort_values("date").reset_index(drop=True); cr = kind in ("coin", "btc"); ppy = 365 if cr else 252
    lr = np.log(d.c).diff(); s = lr.rolling(60, min_periods=20).std().shift(1); bad = (lr.abs() > 8 * s) & (lr.shift(-1) * lr < 0) & (lr.shift(-1).abs() > .5 * lr.abs()) & (lr.abs() > .05); d = d[~bad].reset_index(drop=True)      # one-day price spikes that reverse at once: data errors
    g = d.date.diff().dt.days.fillna(1).gt(5 if cr else 20).cumsum(); P, E = [], []
    for seg, x in d.groupby(g):
        x = x.reset_index(drop=True)
        if len(x) < 300: continue
        c = np.log(x.c.values); r = np.r_[np.nan, np.diff(c)]
        if (np.abs(r) < 1e-9).mean() > .2: continue
        hi, lo = np.log(np.maximum.reduce([x.h.values, x.c.values])), np.log(np.where(x.l > 0, np.minimum(x.l.values, x.c.values), x.c.values)); far = (hi - lo) > .5; hi, lo = np.where(far, c, hi), np.where(far, c, lo)
        o = x.o.values; ok = np.isfinite(o) & (o > 0); lo_o = np.log(np.where(ok, o, 1)); use = ok & (lo_o <= hi + 1e-9) & (lo_o >= lo - 1e-9); prev = np.r_[np.nan, c[:-1]]; stale = np.nanmean(np.abs(lo_o - prev)[use] < 1e-9) > .5 if use.any() else True
        fill = np.where(use, lo_o, c) if not stale else c; S = pd.Series(c); v = np.sqrt((pd.Series(r) ** 2).ewm(halflife=30, min_periods=30).mean()).values; v = np.maximum(v, 1e-5); T = len(c)
        F = pd.DataFrame(dict(m=m, kind=kind, role=role, date=x.date, seg=seg, i=np.arange(T), c=c, vol=v)); rr = pd.Series(r)
        for n in (5, 20, 60, 250): F[f"r{n}"] = (c - S.shift(n).values) / (v * n ** .5)
        F["from_high"] = (c - S.rolling(250, min_periods=100).max().values) / (v * 250 ** .5); F["from_low"] = (c - S.rolling(250, min_periods=100).min().values) / (v * 250 ** .5); F["vol_ratio"] = np.log(v / rr.rolling(250, min_periods=100).std().values)
        for n in (20, 55): F[f"high{n}"] = (c > S.shift(1).rolling(n).max().values) * 1.; F[f"low{n}"] = (c < S.shift(1).rolling(n).min().values) * 1.
        tu = pd.Series(np.nan_to_num(x.turn.values)); F["vol_break"] = np.log((tu + 1) / (tu.rolling(50, min_periods=20).mean() + 1)); F["turn50"] = np.log(tu.rolling(30, min_periods=20).median() + 1)
        nx = np.r_[fill[1:], np.nan]                                        # fill at the next open
        for h in HS: F[f"y{h}"] = (S.shift(-h).values - nx) / (v * h ** .5)   # close h sessions after the signal
        F["y10late"] = (S.shift(-11).values - S.shift(-1).values) / (v * 10 ** .5); F["raw10"] = S.shift(-10).values - nx
        F["liquid"] = (x.turn.rolling(30, min_periods=20).median().fillna(0) > 1e6).values if cr else True
        for n in ("y1", "y5", "y10", "y20", "y60", "y10late", "r5", "r20", "r60", "r250", "from_high", "from_low"): F[n] = F[n].clip(-6, 6)
        P.append(F); D_ = detect(hi, lo, c)
        for col, dr, code in (("high20", 1., 16.), ("low20", -1., 17.)):         # plain breakouts for comparison: first 20-day high or low in 10 sessions
            z = np.flatnonzero(F[col].values > 0); z = z[np.r_[True, np.diff(z) > 10]] if len(z) else z; Q = np.zeros((len(z), 13)); Q[:, 0], Q[:, 1], Q[:, 2], Q[:, 3], Q[:, 4], Q[:, 11], Q[:, 12] = code, dr, z, z, 1, 1, 1; D_ = np.concatenate([D_, Q])
        e = pd.DataFrame(D_, columns=COLS + ["keep1", "keep2"]); e["m"], e["seg"] = m, seg; tb = np.full((len(e), 3), np.nan)
        for q, (p, dr, t1, t2, br) in enumerate(e[["pat", "dir", "t1", "t2", "brk"]].values):   # 2 volatility units before 1 against, within 20 sessions; back inside within 5
            if t2 < 0 or t2 + 1 >= T: continue
            t = int(t2); s = dr * br; u = v[t] * 10 ** .5; w = s * (c[t + 1:t + 21] - nx[t]) / u; a_, b_ = np.flatnonzero(w >= 1.), np.flatnonzero(w <= -.5); a0, b0 = a_[0] if len(a_) else 99, b_[0] if len(b_) else 99; tb[q, 0] = 1. if a0 < b0 else 0.
            tb[q, 1] = 1. if (s * (c[t + 1:t + 6] - c[t - 1]) <= 0).any() else 0.; tb[q, 2] = s * (c[min(t + 60, T - 1)] - nx[t]) / (v[t] * 60 ** .5)
        e["target_first"], e["false_break"], e["run60"] = tb.T; E.append(e)
    return (pd.concat(P), pd.concat(E)) if P and E else None
def build():
    d = load(); d = d[~d.kind.isin(["bench"])]
    with Pool(4) as p: L = [x for x in p.imap_unordered(one, [(k, g) for k, g in d.groupby(["m", "kind", "role"])], chunksize=4) if x]
    P = pd.concat([x[0] for x in L]).reset_index(drop=True); E = pd.concat([x[1] for x in L]).reset_index(drop=True)
    for c in P.columns[P.dtypes == "float64"]: P[c] = P[c].astype("float32")
    P["grp"] = P.kind.map({"share": "share", "other": "other", "coin": "coin"}).fillna("target"); ok = P.liquid
    for n in ("y1", "y5", "y10", "y20", "y60", "y10late"): P[n + "x"] = P[n] - P[n].where(ok).groupby([P.grp, P.date]).transform("mean").where(P.grp != "target", 0)
    P.to_parquet(f"{R}/panel.parquet"); E.to_parquet(f"{R}/events.parquet"); print(len(P), P.m.nunique(), len(E), P.groupby(["kind", "role"]).m.nunique().to_dict())
if __name__ == "__main__": globals()[sys.argv[1]]()
