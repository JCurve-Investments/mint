"""MARKETS-1 (PREREG_MARKETS1.md). usage: markets1.py <dir with coins.parquet and fut.json> <dir with Binance hourly zips> [count]"""
import datetime as dt, json, os, sys
import numpy as np, pandas as pd
from scipy import stats as st
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "filter")); ZIPS, RD = sys.argv[2], sys.argv[1]; COUNT = "count" in sys.argv; sys.argv = sys.argv[:1]
import filter1 as f
SEC = dict(metals="SI=F PL=F PA=F HG=F", energy="CL=F BZ=F NG=F HO=F RB=F", grains="ZC=F ZW=F ZS=F ZL=F ZM=F", softs="KC=F SB=F CC=F CT=F OJ=F", livestock="LE=F HE=F GF=F", bonds="ZN=F ZB=F ZF=F",
           shares="ES=F NQ=F YM=F NIY=F ^GDAXI ^FTSE ^N225 ^HSI", currencies="EURUSD=X GBPUSD=X AUDUSD=X NZDUSD=X CADUSD=X CHFUSD=X JPYUSD=X DX-Y.NYB")
SEC = {s: k for k, v in SEC.items() for s in v.split()}; COST = dict(coins=.0015, others=.0005)

def rising(c, k): return (c / c.shift(k) > 1).where(c.shift(k).notna())
def state(c, grp): return (c / c.shift(30) > 1) if grp == "coins" else (c.rolling(50).mean() > c.rolling(200).mean())
def trades(name, c, grp, ok, company):
    """c: closes on the market's own days. ok(day): counted buy? company(day): share of its group rising."""
    s = state(c, grp).values; l = np.log(c.values); sd = pd.Series(np.diff(l, prepend=l[0])).pow(2).rolling(60).mean().pow(.5).values; tide = c.rolling(200).mean(); tide = (tide > tide.shift(20)).where(tide.shift(20).notna()).values
    O = []; w = np.flatnonzero(s[1:] & ~s[:-1]) + 1; x = np.flatnonzero(~s[1:] & s[:-1]) + 1
    for i in w:
        d = c.index[i]; j = x[x > i]; j = j[0] if len(j) else len(l) - 1
        if i < 220 or j == i or not ok(d) or tide[i] != tide[i]: continue
        b = company(d)
        if b != b: continue
        r = l[j] - l[i] - 2 * COST[grp]; O.append(dict(m=name, d=d, end=c.index[j], days=j - i, r=r, res=float(np.clip(r / (sd[i] * 30 ** .5), -10, 10)), S1=b >= .5, S2=bool(tide[i])))
    return O

def coins():
    A = pd.read_parquet(f"{RD}/coins.parquet"); assert A.date.max() <= pd.Timestamp("2025-06-30"); A = A.sort_values(["s", "date"]); k = (A.groupby("s").date.diff().dt.days >= 3).groupby(A.s).cumsum(); A["s"] = A.s + k.map(lambda i: f"#{i}" if i else "")
    C = A.pivot(index="date", columns="s", values="c"); V = A.pivot(index="date", columns="s", values="qv"); med = V.rolling(90, min_periods=90).median(); age = V.notna().cumsum(); U = {}
    for m in pd.date_range("2018-01-01", "2025-06-01", freq="MS"):
        p = m - pd.Timedelta(days=1); v = med.loc[p].where((age.loc[p] >= 200) & V.loc[p].notna()).dropna().nlargest(30); U[m] = list(v.index)
    R = rising(C, 30); M = lambda d: U.get(d.replace(day=1), [])
    def comp(n):
        def g(d):
            q = [s for s in M(d) if s != n]; v = R.loc[d, q].dropna().astype(float); return v.mean() if len(v) >= 5 else np.nan
        return g
    names = sorted({s for u in U.values() for s in u}); return [t for n in names for t in trades(n, C[n].dropna(), "coins", lambda d, n=n: n in M(d), comp(n))], comp("BTC")

def others():
    D = json.load(open(f"{RD}/fut.json")); C = {k: pd.Series({pd.Timestamp(a): b for a, b in v}).sort_index() for k, v in D.items()}; R = {k: rising(c, 100).dropna().astype(float) for k, c in C.items()}
    def comp(n, sec):
        def g(d):
            v = [R[k].asof(d - pd.Timedelta(days=1)) for k in SEC if SEC[k] == sec and k != n and R[k].index[0] < d]; v = [x for x in v if x == x]; return float(np.mean(v)) if len(v) >= 2 else np.nan   # group known up to the day before (different closing times)
        return g
    return [t for n in SEC for t in trades(n, C[n], "others", lambda d: True, comp(n, SEC[n]))], comp("GC=F", "metals")

def test(T, s):
    fd = np.array([t["r"] <= 0 for t in T], float); no = np.array([not t[s] for t in T]); mo = np.array([t["d"].strftime("%Y%m") for t in T]); res = np.array([t["res"] for t in T]); yr = np.array([t["d"].year for t in T]); d, se, z = f.diff(fd, no, mo)
    Y = {int(y): (round(100 * (fd[(yr == y) & no].mean() - fd[(yr == y) & ~no].mean()), 1), int((yr == y).sum())) for y in np.unique(yr) if (yr == y).sum() >= 20 and 0 < no[yr == y].sum() < (yr == y).sum()}
    big = res >= np.quantile(res, .9); return dict(buys=len(T), without_sign_pct=round(100 * no.mean(), 1), fade_without=round(100 * fd[no].mean(), 1), fade_with=round(100 * fd[~no].mean(), 1), diff=round(100 * d, 1), lo=round(100 * (d - 1.96 * se), 1), hi=round(100 * (d + 1.96 * se), 1), p=float(st.norm.sf(z)),
        avg_without=round(res[no].mean(), 3), avg_with=round(res[~no].mean(), 3), kept_pct=round(100 * res[~no].sum() / res.sum(), 1), big_winners_blocked_pct=round(100 * no[big].mean(), 1), years=Y, years_right=f"{sum(v[0] > 0 for v in Y.values())}/{len(Y)}")

if __name__ == "__main__":
    S = f.load(ZIPS); day = lambda a: pd.Series(S[a]["1d"][1], pd.to_datetime(S[a]["1d"][0] - 86400, unit="s")).pipe(lambda x: x[~x.index.duplicated()])
    c, cb = coins(); o, cg = others(); G = {"coins": c, "others": o}; own = {"coins": trades("BTC", day("btc"), "coins", lambda d: d >= pd.Timestamp("2018-01-01") and d < pd.Timestamp("2025-07-01"), cb), "others": trades("GOLD", day("gold"), "others", lambda d: True, cg)}
    for k in G: print(k, "buys", len(G[k]), "markets", len({t["m"] for t in G[k]}), "months", len({t["d"].strftime("%Y%m") for t in G[k]}), "| home buys", len(own[k]))
    if COUNT: sys.exit()
    R = [dict(group=g, sign=s) | test(G[g], s) for g in G for s in ("S1", "S2")]; m = 0
    for i, r in enumerate(sorted(R, key=lambda r: r["p"])): m = max(m, min(1, r["p"] * (4 - i))); r["holm"] = round(m, 4)
    for r in R:
        h = own[r["group"]]; r["home"] = test(h, r["sign"]) if 0 < sum(t[r["sign"]] for t in h) < len(h) else dict(buys=len(h), note="sign never varies"); a, b = map(int, r["years_right"].split("/")); q = r["home"]
        r |= dict(M1=r["diff"] >= 10 and r["holm"] < .05, M2=r["avg_without"] <= 0, M3=a >= 2 / 3 * b, M4="diff" in q and q["diff"] > 0 and q["kept_pct"] >= 90); r["pass"] = r["M1"] and r["M2"] and r["M3"] and r["M4"]
    json.dump(R, open(f"{HERE}/out/markets1.json", "w"), indent=1, default=str); print(json.dumps(R, indent=0, default=str))
