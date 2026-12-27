"""Market panel: daily returns above cash, classes, costs. Nothing from 1 July 2025."""
import numpy as np, pandas as pd, os
D = "/home/user/w/data/r3/macro/"; RUN = "/home/user/w/run/r3/macro/"; END = pd.Timestamp("2025-07-01"); Y = "/home/user/w/data/raw/tech1/yahoo.parquet"
CAL = pd.bdate_range("1985-01-01", "2025-06-30")
def fred(s):
    x = pd.read_csv(f"{D}fred/{s}.csv", index_col=0, parse_dates=True).iloc[:, 0]; x = pd.to_numeric(x, errors="coerce"); x = x[x.index < END].dropna(); x.index = x.index.astype("datetime64[ns]"); return x
def day(s, lim=5): return fred(s).reindex(CAL, method=None).ffill(limit=lim)
def rate(c):
    s = fred(f"IR3TIB01{c}M156N")
    if c == "JP": o = fred("IRSTCI01JPM156N"); s = pd.concat([o[o.index < s.index[0]], s])
    return s
def usable(m):  # monthly average of month m is used from the end of month m+1
    m = m.copy(); m.index = m.index + pd.offsets.MonthEnd(2); return m.reindex(CAL.union(m.index)).ffill(limit=66).reindex(CAL)
IDX = {"^GSPC": "US", "^AEX": "NL", "^AXJO": "AU", "^BSESN": "", "^BVSP": "", "^FCHI": "FR", "^FTSE": "GB", "^GDAXI": "DE", "^GSPTSE": "CA", "^HSI": "", "^IBEX": "ES", "^JKSE": "ID", "^KLSE": "", "^KS11": "KR", "^MXX": "MX", "^N225": "JP", "^NZ50": "NZ", "^SSMI": "CH", "^STI": "", "^STOXX50E": "EZ", "^TWII": ""}
FX = {"EUR": ("DEXUSEU", 1, "EZ"), "GBP": ("DEXUSUK", 1, "GB"), "AUD": ("DEXUSAL", 1, "AU"), "NZD": ("DEXUSNZ", 1, "NZ"), "JPY": ("DEXJPUS", -1, "JP"), "CAD": ("DEXCAUS", -1, "CA"), "CHF": ("DEXSZUS", -1, "CH"), "SEK": ("DEXSDUS", -1, "SE"), "NOK": ("DEXNOUS", -1, "NO"), "KRW": ("DEXKOUS", -1, "KR"), "MXN": ("DEXMXUS", -1, "MX"), "ZAR": ("DEXSFUS", -1, "ZA"), "SGD": ("DEXSIUS", -1, ""), "TWD": ("DEXTAUS", -1, ""), "THB": ("DEXTHUS", -1, "")}
IND = ["CL=F", "NG=F", "HO=F", "RB=F", "HG=F", "PL=F", "PA=F"]; PM = ["GC=F", "SI=F"]; FARM = ["ZC=F", "ZW=F", "ZS=F", "ZM=F", "ZL=F", "ZO=F", "SB=F", "KC=F", "CT=F", "OJ=F", "LE=F", "HE=F", "GF=F"]
def clean(P, lim):
    L = np.log(P.where(P > 0)); F = L.ffill(limit=5); r = F.diff(); n = r.shift(-1); bad = (r.abs() > lim) & (n.abs() > lim) & (np.sign(r) != np.sign(n)) & ((r + n).abs() < .15)
    L = L.mask(bad); r = L.ffill(limit=5).diff(); return np.expm1(r.clip(-1.2, .8)).where(L.notna() | L.ffill(limit=5).notna())
def yahoo(ms, col="adj"):
    d = pd.read_parquet(Y, columns=["date", "m", col], filters=[("m", "in", list(ms)), ("date", "<", END)]); d["date"] = d.date.astype("datetime64[ns]"); assert d.date.max() < END
    return d.pivot(index="date", columns="m", values=col).reindex(CAL)
def panel():
    R, C, K = {}, {}, {}; cash = day("DGS3MO", 10).ffill()
    for s, c in (("DGS2", 1e-4), ("DGS5", 1e-4), ("DGS10", 2e-4), ("DGS30", 2e-4)):
        y = day(s, 1200 if s == "DGS30" else 10) / 100; T = int(s[3:]); dur = (1 - (1 + y / 2) ** (-2 * T)) / y
        r = -dur.shift(1) * y.diff() + (y.shift(1) - cash.shift(1) / 100) / 252
        if s == "DGS30": raw = day(s, 10); r = r.where(raw.notna() & raw.shift(1).notna())     # no 30-year yield from 2002 to 2006
        R[s] = r; C[s] = "bond"; K[s] = c
    r = clean(yahoo(IDX, "c"), .2); us = cash / 100
    for m, c in IDX.items():
        l = usable(rate(c)).reindex(CAL) / 100 if c else us; l = l.fillna(us).clip(upper=.2)
        if m in ("^BSESN", "^BVSP"): l = us + .06
        R[m] = r[m] + (.025 - l.shift(1)) / 252; C[m] = "index"; K[m] = 3e-4
    rus = usable(rate("US")) / 100
    for m, (s, sg, c) in FX.items():
        x = day(s); q = np.expm1(sg * np.log(x).diff()); car = (usable(rate(c)) / 100 - rus).clip(-.15, .15) if c else 0 * rus
        R[m] = q + car.shift(1).fillna(0) / 252; C[m] = "fx"; K[m] = 2e-4
    r = clean(yahoo(IND + PM + FARM, "c"), .35).clip(-.25, .25)
    for m in IND + PM + FARM: R[m] = r[m]; C[m] = "comm"; K[m] = 5e-4
    R = pd.DataFrame(R); return R.astype(float), pd.Series(C), pd.Series(K)
def swing(r, hl=40): return (r.clip(-.25, .25) ** 2).ewm(halflife=hl, min_periods=60, ignore_na=True).mean() ** .5
FRI = CAL[CAL.dayofweek == 4]
def book(S, R, C, K, weekly=True, gross=False, parts=False):
    """S: clue known by the end of day t. Held from the close of t+1, so it earns from t+2."""
    v = swing(R) * 252 ** .5; W = (S * .10 / v.clip(lower=.01)).clip(-10, 10).where(R.notna())
    if weekly: W = W[W.index.dayofweek == 4].reindex(CAL).ffill(limit=6)
    W = W.fillna(0); H = W.shift(2).fillna(0); pay = H * R.fillna(0); cost = H.diff().abs().fillna(0) * K; net = pay if gross else pay - cost
    out = {}; on = S.notna() & R.notna() & v.notna()
    for k in C.unique():
        ms = C.index[C == k]; n = on[ms].sum(axis=1).shift(2).clip(lower=1); b = net[ms].sum(axis=1) / n
        s = (b.where(b != 0) ** 2).ewm(halflife=250, min_periods=120, ignore_na=True).mean() ** .5 * 252 ** .5
        out[k] = (b * (.10 / s).clip(upper=20).shift(2)).where(s.shift(2).notna() & (S[ms].abs().sum(axis=1).rolling(250, min_periods=1).sum().shift(2) > 0))
    out = pd.DataFrame(out); t = out.mean(axis=1); return (t, out, H) if parts else t
def stat(x, a=None, b=None, n=4000, seed=1, block=63):
    x = x.loc[a:b].dropna(); x = x.loc[x.ne(0).idxmax():] if len(x) else x; v = x.values; T = len(v)
    if T < 250: return dict(sharpe=None, days=T)
    sh = v.mean() / v.std() * 252 ** .5; g = np.random.default_rng(seed); m = T // block + 1; st = g.integers(0, T - block, (n, m)); cs = np.r_[0, np.cumsum(v)]; c2 = np.r_[0, np.cumsum(v * v)]
    mu = (cs[st + block] - cs[st]).sum(1) / (m * block); s2 = (c2[st + block] - c2[st]).sum(1) / (m * block); bs = mu / np.sqrt(s2 - mu ** 2) * 252 ** .5; se = bs.std()
    from scipy.stats import norm
    sh, se = float(sh), float(se); return dict(sharpe=round(sh, 3), se=round(se, 3), t=round(sh / se, 2), p=round(float(norm.sf(sh / se)), 4), points_at_10=round(sh * 10, 1), start=str(x.index[0].date()), end=str(x.index[-1].date()), years=round(T / 252, 1))
if __name__ == "__main__":
    R, C, K = panel(); R.to_parquet(RUN + "R.parquet"); pd.DataFrame(dict(C=C, K=K)).to_parquet(RUN + "meta.parquet")
    a = pd.DataFrame(dict(start=R.apply(lambda x: x.first_valid_index()), n=R.count(), mean=R.mean() * 252, sd=R.std() * 252 ** .5, mx=R.max(), mn=R.min())).round(3); print(a.to_string())
