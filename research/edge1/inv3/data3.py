"""EDGE-1 inv3: prices without contract jumps, and the weekly clue panel. Nothing dated 2025-07-01 or later is kept."""
import json, os, numpy as np, pandas as pd
RAW = "/tmp/e8/raw"; O = f"{RAW}/e1/inv3"; END = pd.Timestamp("2025-07-01"); D = pd.Timedelta(days=1)
POOL = "ZW ZC ZS CT SB KC LE CL NG HO HG 6E 6J 6B 6A ZN ZB ES NQ".split()
NEW = "PL PA HE GF OJ ZO ZR ZM ZL RB YM RTY 6C 6S 6N 6M ZF ZT NKD KE BZ 6Z".split(); LAST = ["GC", "BTC"]; ALL = POOL + NEW + LAST
GROUP = dict(ZW="grain", ZC="grain", ZS="grain", ZO="grain", ZR="grain", ZM="grain", ZL="grain", KE="grain", CT="soft", SB="soft", KC="soft", CC="soft", OJ="soft", LE="meat", HE="meat", GF="meat", CL="energy", NG="energy", HO="energy", RB="energy", BZ="energy", HG="metal", PL="metal", PA="metal", GC="gold", BTC="bitcoin", ZN="bond", ZB="bond", ZF="bond", ZT="bond", ES="share", NQ="share", YM="share", RTY="share", NKD="share", **{k: "currency" for k in "6E 6J 6B 6A 6C 6S 6N 6M 6Z".split()})
COMMOD = {"grain", "soft", "meat", "energy", "metal"}
def close(m):
    if m in POOL + ["GC"]: a = pd.read_csv(f"{RAW}/b1/{m}F.csv", index_col=0, parse_dates=True).close
    else:
        r = json.load(open(f"{O}/y_{m}{'' if m == 'BTC' else 'F'}.json"))["chart"]["result"][0]; tz = r["meta"]["exchangeTimezoneName"]; a = pd.Series(r["indicators"]["quote"][0]["close"], pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(tz).tz_localize(None).normalize(), dtype=float)
    a = a[a > 0].dropna(); a = a[~a.index.duplicated(keep="last")].sort_index(); return a[a.index < END]
MON = dict(H=3, K=5, N=7, U=9, Z=12, F=1, G=2, J=4, M=6, Q=8, V=10, X=11)
Q_ = "HMUZ"; LISTED = dict(ZW="HKNUZ", KE="HKNUZ", ZC="HKNUZ", ZO="HKNUZ", ZS="FHKNQUX", ZM="FHKNQUVZ", ZL="FHKNQUVZ", ZR="FHKNUX", CT="HKNVZ", SB="HKNV", KC="HKNUZ", CC="HKNUZ", OJ="FHKNUX", LE="GJMQVZ", HE="GJKMNQVZ", GF="FHJKQUVX", HG="FGHJKMNQUVXZ", PL="FJNV", PA="HMUZ", GC="GJMQZ", ZN=Q_, ZB=Q_, ZF=Q_, ZT=Q_, ES=Q_, NQ=Q_, YM=Q_, RTY=Q_, NKD=Q_, **{k: Q_ for k in "6E 6J 6B 6A 6C 6S 6N 6M 6Z".split()})
def last_day(m, y, mo, bd):
    """Expected last trading day of a contract (exchange rule, holidays ignored). bd = trading days."""
    g = GROUP[m]; F = pd.Timestamp(y, mo, 1); L = F + pd.offsets.MonthEnd(0); before = lambda d, n: bd[bd < d][-n] if (bd < d).sum() >= n else None
    if g == "grain": return before(pd.Timestamp(y, mo, 15), 1)
    if m == "HE": k = bd[(bd >= F) & (bd <= L)]; return k[9] if len(k) > 9 else None
    if m == "LE": return before(L + D, 1)
    if m == "GF": k = pd.date_range(F, L); return k[k.dayofweek == 3][-1]
    if m == "CL": return before(F - pd.DateOffset(months=1) + pd.Timedelta(days=24), 3)
    if m in ("HO", "RB"): return before(F, 1)
    if m == "BZ": return before(F - pd.DateOffset(months=1), 1)
    if m == "NG": return before(F, 3)
    if g in ("metal", "gold"): return before(L + D, 3)
    if m == "SB": return before(F, 1)
    if m == "KC": return before(L + D, 9)
    if m == "CC": return before(L + D, 12)
    if m == "CT": return before(L + D, 17)
    if m == "OJ": return before(L + D, 15)
    if m in ("ZN", "ZB"): return before(L + D, 8)
    if m in ("ZF", "ZT"): return before(L + D, 1)
    k = pd.date_range(F, L)
    if g == "share": return k[k.dayofweek == 4][2]
    w = k[k.dayofweek == 2][2]; return before(w, 1 if m == "6C" else 2)
def rolls(m, ix):
    """Positions in ix of the first bar AFTER each expected last trading day."""
    if m == "BTC": return np.array([], int)
    ms = [MON[c] for c in LISTED.get(m, "FGHJKMNQUVXZ")]; o = []
    for y in range(ix[0].year, ix[-1].year + 2):
        for mo in ms:
            d = last_day(m, y, mo, ix)
            if d is not None and ix[0] < d < ix[-1]: o.append(np.searchsorted(ix, d, side="right"))
    return np.unique([k for k in o if k < len(ix)])
def daily(m, clean=True):
    c = close(m); r = np.log(c).diff().clip(-.25, .25)
    if clean: k = rolls(m, c.index); k = np.unique(np.r_[tuple(k + j for j in range(3 if m in ("PL", "PA") else 2))]); k = k[(k > 0) & (k < len(r))]; r.iloc[k] = np.nan
    return r
