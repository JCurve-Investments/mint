"""Clues with the time they were known. S = clue per market and day, in [-1, 1]."""
import numpy as np, pandas as pd, pit
from mk import *
L = D + "lib_unpack/"
def known_day(t):  # New York day by whose 16:00 the row was public; later rows count for the next weekday
    n = pd.DatetimeIndex(t).tz_convert("America/New_York").tz_localize(None); d = n.normalize() + pd.to_timedelta((n.hour * 60 + n.minute > 16 * 60).astype(int), unit="D"); return d + pd.offsets.BDay(0)
def past_z(x, minp, cap=2.):  # divided by its own past spread around zero, capped, halved
    s = (x ** 2).expanding(min_periods=minp).mean() ** .5; return (x / s.shift(1)).clip(-cap, cap) / 2
def spf():
    s = pit.load(L + "spf.parquet"); out = []
    for t, g in s.groupby("release_time_utc"): out.append((t, g.pivot_table(index="quarters_ahead", columns="series_id", values="value")))
    rows = {}
    for (t0, a), (t1, b) in zip(out[:-1], out[1:]):
        gdp = lambda x, i, j: 100 * (np.log(x["spf.RGDP"].get(j, np.nan)) - np.log(x["spf.RGDP"].get(i, np.nan)))
        rows[t1] = dict(G=gdp(b, 0, 3) - gdp(a, 1, 4), I=(b["spf.CPI"].reindex([1, 2, 3]).values - a["spf.CPI"].reindex([2, 3, 4]).values).mean(), B=(b["spf.TBILL"].reindex([1, 2, 3]).values - a["spf.TBILL"].reindex([2, 3, 4]).values).mean())
    x = pd.DataFrame(rows).T; x["day"] = known_day(x.index.tz_convert("UTC") + pd.Timedelta("16h")); return x.set_index("day").sort_index()     # day stamp: end of that day, so the next weekday
def spf_daily():
    x = spf(); z = pd.DataFrame({k: past_z(x[k], 8) for k in x}); return z.reindex(CAL.union(z.index)).ffill(limit=75).reindex(CAL), x
GROW = {"PAYEMS": ("d", 1, 1), "UNRATE": ("d", -1, 1), "ICSA": ("l", -1, .5), "RSAFS": ("l", 1, 1), "INDPRO": ("l", 1, 1), "HOUST": ("l", 1, 1), "DGORDER": ("l", 1, 1), "UMCSENT": ("d", 1, 1), "JTSJOL": ("l", 1, 1)}
INFL = {"CPILFESL": ("l", 1, 1), "PCEPILFE": ("l", 1, 1), "PPIFIS": ("l", 1, 1), "CES0500000003": ("l", 1, 1)}
def surprises(name, kind, sign):
    a = pit.load(L + f"alfred_{name}.parquet").sort_values(["release_time_utc", "event_time"]); now = {}; rows = []
    for t, g in a.groupby("release_time_utc", sort=True):
        for e, v in zip(g.event_time, g.value): now[e] = v
        f = g[g.first_print]
        if not len(f): continue
        e = f.event_time.max(); k = sorted(now); i = k.index(e)
        if i == 0: continue
        p = now[k[i - 1]]; rows.append((t, 100 * np.log(now[e] / p) if kind == "l" else now[e] - p))
    x = pd.Series(dict(rows)); v = x.values; s = np.full(len(v), np.nan); miss = []
    for n in range(24, len(v)):
        h = np.clip(v[max(0, n - 60):n], *np.percentile(v[max(0, n - 60):n], [5, 95])); X = np.c_[np.ones(len(h) - 1), h[:-1]]; b = np.linalg.lstsq(X.T @ X + np.diag([0, .1 * h.var() * len(h) + 1e-12]), X.T @ h[1:], rcond=None)[0]
        m = v[n] - b[0] - b[1] * np.clip(v[n - 1], h.min(), h.max()); sd = np.sqrt(np.mean(np.square(miss[-60:]))) if len(miss) >= 12 else np.nan; s[n] = np.clip(sign * m / sd, -3, 3) if sd else np.nan; miss.append(np.clip(m, -3 * sd, 3 * sd) if sd == sd else m)
    return pd.Series(s, known_day(x.index)).dropna()
def surprise_index(hl=30, group=None):
    out = {}
    for k, G in (("G", GROW), ("I", INFL)):
        tot = pd.Series(0., pd.date_range(CAL[0], CAL[-1]))
        for n, (kd, sg, w) in G.items(): s = surprises(n, kd, sg) * w; tot = tot.add(s.groupby(level=0).sum(), fill_value=0)
        x = tot.ewm(halflife=hl, adjust=False).mean(); x = x[tot.ne(0).idxmax():].reindex(CAL); x.iloc[:0] = np.nan; out[k] = past_z(x.where(x.notna()), 250)
    return pd.DataFrame(out)
def liquidity(w=65):
    a = fred("WALCL"); t = fred("WDTGAL"); r = fred("RRPONTSYD").reindex(a.index, method="ffill").fillna(0) * 1000
    n = a - t.reindex(a.index) - r; n.index = n.index + pd.Timedelta(days=2)     # Wednesday level, public Thursday 16:30, so known on Friday
    x = np.log(n).diff(13); return past_z(x, 100).reindex(CAL.union(n.index)).ffill(limit=8).reindex(CAL)
def signed(G, I, B, C, gold):
    S = pd.DataFrame(np.nan, CAL, C.index); g = (G + I) / 2
    for m in C.index:
        S[m] = -g if C[m] in ("bond", "fx") else (G - I) / 2 if C[m] == "index" else gold if m in PM else g if m in IND else 0 * g
    return S
def A1(C): z, _ = spf_daily(); return signed(z.G, z.I, z.B, C, (z.I - z.B) / 2)
def A3(C, hl=30): z = surprise_index(hl); return signed(z.G, z.I.fillna(0), None, C, -z.G)
def A2(C):
    S = pd.DataFrame(np.nan, CAL, C.index); us2 = day("DGS2", 10).ffill(); u = past_z(us2 - us2.shift(260), 750); q = lambda c: usable(rate(c).diff(12)); usr = q("US")
    for m in C.index:
        if C[m] == "bond" or m in PM: S[m] = -u
        elif C[m] == "index":
            if IDX[m]: S[m] = -past_z(q(IDX[m]).clip(-6, 6), 750)
        elif C[m] == "fx":
            if FX[m][2]: S[m] = past_z((q(FX[m][2]) - usr).clip(-6, 6), 750)
        else: S[m] = 0 * u
    return S
def A5(C):
    l = liquidity(); S = pd.DataFrame({m: 0 * l if C[m] == "bond" or m in FARM else l for m in C.index}); S.loc[:"2008-12-31"] = np.nan; return S
def load():
    R = pd.read_parquet(RUN + "R.parquet"); m = pd.read_parquet(RUN + "meta.parquet"); R.loc[:"1994-12-31", "^BVSP"] = np.nan; return R, m.C, m.K
if __name__ == "__main__":
    R, C, K = load(); z, x = spf_daily(); print(x.describe().round(2)); print(x.tail(4).round(2)); s = surprise_index(); print(s.dropna().iloc[[0, 500, -1]], s.std()); l = liquidity(); print(l.dropna().iloc[[0, -1]])
    for n, f in (("A1", A1), ("A2", A2), ("A3", A3), ("A5", A5)): S = f(C); S.to_parquet(RUN + f"S_{n}.parquet"); print(n, S.count().gt(0).sum(), S.std().mean().round(2), S.first_valid_index())
    for n, (k, sg, w) in {**GROW, **INFL}.items(): v = surprises(n, k, sg); print(n, len(v), v.index[0].date(), "mean", round(v.mean(), 2), "sd", round(v.std(), 2), "serial link", round(v.autocorr(), 2))
