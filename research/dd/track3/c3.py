"""C3: catastrophe insurance (SHRIX) and what MINT's idle 40% could earn instead of T-bills."""
from c1 import *; import scipy.stats as st
M = real(); c = rf(M); b = account(M, mint(M)); O = {}; pm = account(M, mint(M), parts=True)
L = {t: pd.read_parquet(f"{T3}/y/{t}.parquet").adj for t in "SHRIX SRRIX CBYYX MERFX ARBFX MNA FLOT JAAA SPY BIL".split()}
PUB = {2015: 5.36, 2016: 6.72, 2017: -3.22, 2018: 2.82, 2024: 13.11}   # SHRIX, yearly total returns shown by Zacks (seen through web search, 24 Dec 2026)
def repair():
    """AFTER the first run the reviewer found that Yahoo's file lacks SHRIX's payouts before 2019 and all of SRRIX's, so payouts looked like losses. SHRIX: payout days of 2013 and 2014 set to 0, other years moved to the published yearly return (spread over the year's days). SRRIX: payout days set to 0 (rough: no published yearly table found)."""
    for t, D in dict(SHRIX=("2013-12-18", "2014-11-12", "2015-11-13", "2016-12-01"), SRRIX=("2014-12-12", "2015-12-10", "2016-12-08", "2023-12-15", "2024-11-08")).items():
        r = L[t].pct_change().fillna(0); r[pd.to_datetime(D)] = 0.
        if t == "SHRIX":
            for y, v in PUB.items(): i = r.index.year == y; r[i] = np.expm1(np.log1p(r[i]) + (np.log1p(v / 100) - np.log1p(r[i]).sum()) / i.sum())
        L[t] = (1 + r).cumprod()
    L["MERFX"] = L["MERFX"]["2009":]; L["ARBFX"] = L["ARBFX"]["2009":]   # the same fault in the early 1990s and 2000 to 2002
if "raw" not in sys.argv: repair()
def cal(s): return s.reindex(pd.date_range(s.index[0], min(s.index[-1], pd.Timestamp("2025-06-30")))).ffill().pct_change().fillna(0)
R = {k: cal(s) for k, s in L.items()}; ir = pd.Series(np.maximum(M.ir, 0), M.days); t3 = pd.read_csv(f"{RAW}/t3/dtb3.csv"); t3 = pd.Series(pd.to_numeric(t3.iloc[:, 1], errors="coerce").values / 36500, pd.to_datetime(t3.iloc[:, 0])).ffill(); t3 = t3[t3.index < END].reindex(pd.date_range("1989-01-01", "2025-06-30")).ffill()
def sharpe(x, L_="6M", B=4000):
    """Yearly Sharpe above T-bills with an error from half-year blocks of monthly results."""
    e = (x - t3.reindex(x.index)).groupby(x.index.to_period("M")).sum()[1:]; v = e.values; n = len(v); s = v.mean() / v.std(ddof=1) * 12 ** .5; i = (np.random.default_rng(5).integers(0, n - 5, (B, n // 6))[..., None] + np.arange(6)).reshape(B, -1); q = v[i]; z = q.mean(1) / q.std(1) * 12 ** .5; se = z.std(); m = s * .25 / (.25 + se ** 2); return dict(sharpe=s, se=se, p=float(st.norm.sf(s / se)), pct_above_bills=float(v.mean() * 1200), vol=float(v.std() * 12 ** .5 * 100), worst_month=100 * v.min(), months=n, chance_after_shrinkage=float(st.norm.cdf(m / (1 / (4 + 1 / se ** 2)) ** .5)), without_best_year=None)
for k in ("SHRIX", "SRRIX", "CBYYX", "MERFX", "ARBFX", "MNA", "FLOT", "JAAA"):
    x = R[k]; o = sharpe(x); y = 100 * ((1 + x).groupby(x.index.year).prod() - 1); o["by_year"] = y.round(1).to_dict(); o["worst_fall"] = 100 * float(mdd(x)); mo = lambda z: z.groupby(z.index.to_period("M")).sum(); j = pd.concat([mo(x), mo(b), mo(pm.btc * 2), mo(pm.gold * 2), mo(R["SPY"]), mo(c)], axis=1, keys=["x", "mint", "btc", "gold", "spy", "c"]).dropna(); o["links"] = {q: float(j.x.corr(j[q])) for q in ("mint", "btc", "gold", "spy")}; w = j.mint <= j.mint.quantile(.2); ex = 1200 * (j.x - j.c); o["above_bills_in_mints_worst_fifth"] = float(ex[w].mean()); o["above_bills_other_months"] = float(ex[~w].mean()); O[k] = o; print(k, str(x.index[0])[:10], json.dumps(clean(o)))
m = (R["SHRIX"] - t3.reindex(R["SHRIX"].index)).groupby(R["SHRIX"].index.to_period("M")).sum() * 100; print("worst SHRIX months", m.nsmallest(6).round(1).to_dict())
E = json.load(open(f"{HERE}/phase1/episodes.json"))["episodes"]; O["in_falls"] = {k: [round(100 * float((1 + R[k][e["start"]:e["bottom"]]).prod() - 1 - ((1 + t3[e["start"]:e["bottom"]]).prod() - 1)), 2) for e in E if e["start"] >= str(R[k].index[0])[:10]] for k in ("SHRIX", "SRRIX", "MERFX")}; print("above bills in MINT's falls", {k: (sum(v > 0 for v in q), len(q), round(sum(q), 1)) for k, q in O["in_falls"].items()})
json.dump(clean(O), open(f"{OUT}/c3{'_raw' * ('raw' in sys.argv)}.json", "w"), indent=1); pd.DataFrame({k: v for k, v in R.items()}).to_parquet(f"{T3}/funds_daily.parquet")
