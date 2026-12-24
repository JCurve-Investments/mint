"""E2w: wider list of live market-neutral, arbitrage and hedged funds; E2 multi: drop-one, market-hedged, shrinkage; E6 combination."""
import subprocess, time, io, contextlib
from core import *
with contextlib.redirect_stdout(io.StringIO()): import funds as F
W = "VMNIX CVSIX MERFX ARBFX HSGFX BDMIX HDG FTLS CCOR MNA JHQAX GTAPX LBHIX TMSRX".split()
for t in W:
    p = f"{D_}/y/{t}.parquet"
    if os.path.exists(p): continue
    r = subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=631152000&period2=1751241600&interval=1d"], capture_output=True, text=True).stdout
    try: j = json.loads(r)["chart"]["result"][0]; ix = pd.to_datetime(j["timestamp"], unit="s").tz_localize("UTC").tz_convert("America/New_York").tz_localize(None).normalize(); s = pd.Series(np.array(j["indicators"]["adjclose"][0]["adjclose"], float), ix).dropna(); s = s[(s > 0) & (s.index < END)]; s[~s.index.duplicated()].to_frame("adj").to_parquet(p)
    except Exception as e: print(t, "none", r[:80])
    time.sleep(.7)
def grp(L, hedge=False):
    _, Z, _ = F.panel(L + ["SPY"]); sp = Z.pop("SPY"); Z = Z[[c for c in L if c in Z]]
    if hedge: be = pd.DataFrame({c: Z[c].rolling(252, min_periods=120).cov(sp) for c in Z}).div(sp.rolling(252, min_periods=120).var(), axis=0).shift(2); Z = Z - be.mul(sp, axis=0) - be.abs() * .0
    v = Z.rolling(120, min_periods=60).std().shift(2); w = (1 / v).where(Z.notna()); w = w.div(w.sum(axis=1), axis=0); m = np.arange(len(w)) % 21 == 0; w = w.where(np.repeat(m[:, None], w.shape[1], 1)).ffill(limit=21).fillna(0); x = (w * Z.fillna(0)).sum(axis=1) - w.diff().abs().sum(axis=1).fillna(0) * .0005; return x[w.sum(axis=1).cumsum() > 0], Z
def shrink(g, se, prior=.75): m = g * prior ** 2 / (prior ** 2 + se ** 2); s = (1 / (1 / prior ** 2 + 1 / se ** 2)) ** .5; return dict(mean=m, sd=s, chance_positive=float(st.norm.cdf(m / s)))
O = {}; M6 = F.GR["multi"]
def rec(nm, L, hedge=False):
    x, Z = grp(L, hedge); r, a = F.money(x); O[nm] = dict(first=str(x.index[0])[:10], periods=periods(x, 252), mint=r, vol=float(x.std() * 1587), pct=float(x.mean() * 25200), shrunk=shrink(r["eq_pp"], r["se"])); print(nm, f(O[nm]["periods"]["all"]), f(O[nm]["periods"]["from_2015"]), f(O[nm]["periods"]["from_2020"]), round(r["eq_pp"], 2), round(r["se"], 2), "p", round(r["p"], 3), "money", round(r["capital_share"], 2), O[nm]["shrunk"]); return x, Z
x, _ = rec("multi as planned", M6); xh, _ = rec("multi, market hedged", M6, True)
for t in M6: rec(f"multi without {t}", [q for q in M6 if q != t])
xw, Zw = rec("wide list", W); xwh, _ = rec("wide list, market hedged", W, True); xa, _ = rec("all 20 funds hedged", M6 + W, True); F.acct("E2w_all_hedged", F.money(xa)[1])
O["wide_single"] = {t: dict(first=str(Zw[t].dropna().index[0])[:10], sr=sr(Zw[t].dropna(), 252, 126)) for t in Zw}; print({t: f(v["sr"]) for t, v in O["wide_single"].items()})
pd.DataFrame(dict(multi=x, multi_h=xh, wide=xw, wide_h=xwh, all_h=xa)).to_parquet(f"{OUT}/wide.parquet"); save("wide", O)
