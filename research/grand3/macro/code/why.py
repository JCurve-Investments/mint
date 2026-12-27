"""Causes: stale old prices, overlap with price trend, value beside MINT."""
import json, sys
sys.argv = ["x", "none"]; import old
from clues import *
O = {}
f = old.fbonds(); SR = old.SR; I, IC, _ = old.markets()
def lags(X, a, b): return [round(float(np.nanmean([X[c][a:b].autocorr(k) for c in X if X[c][a:b].count() > 60])), 3) for k in (1, 2, 3)]
sh = I[[c for c in I if c[0] == "S" and c != "SEK"]]; us = I[["DGS5", "DGS10"]]
O["serial link of monthly returns, lags 1 2 3 (a true price averaged over months gives .25, 0, 0)"] = {n: {p: lags(X, a, b) for p, a, b in (("1965-88", "1965-01", "1988-04"), ("1988-07", "1988-05", "2007-12"), ("2008-25", "2008-01", "2025-05"))} for n, X in (("foreign bonds", f), ("shares", sh), ("US bonds, month end", us))}
print(json.dumps(O, indent=0))
CF = pd.Series("fb", f.columns); K3 = pd.Series(3e-4, f.columns); S = old.a2(CF)
for d in (1, 2, 3):   # wait longer before trading: stale prices would lose, a real clue would not
    t = old.book(S.shift(d), f, CF, K3)["fb"]; O[f"NEWB, {d} month(s) later"] = {p: old.st(t[a:b])["sharpe"] for p, a, b in (("1965-88", "1965-01", "1988-04"), ("1988-07", "1988-05", "2007-12"), ("2008-25", "2008-01", "2025-05"))}
tr = f.shift(1).rolling(12).mean(); tr = old.pz(tr, 36); t0 = old.book(tr, f, CF, K3)["fb"]; t1 = old.book(S, f, CF, K3)["fb"]; j = pd.concat([t1, t0], axis=1).dropna(); 
def alpha(y, x, per): 
    q = pd.concat([y, x], axis=1).dropna(); b = np.polyfit(q.iloc[:, 1], q.iloc[:, 0], 1); e = q.iloc[:, 0] - b[0] * q.iloc[:, 1]; return dict(link=round(float(q.corr().iloc[0, 1]), 2), own_sharpe=round(float(q.iloc[:, 0].mean() / q.iloc[:, 0].std() * per ** .5), 2), left_after_trend=round(float(e.mean() / e.std() * per ** .5), 2), trend_sharpe=round(float(q.iloc[:, 1].mean() / q.iloc[:, 1].std() * per ** .5), 2))
O["NEWB against a 12-month price trend of the same bonds"] = {"all": alpha(t1["1965-01":], t0["1965-01":], 12), "since 1988": alpha(t1["1988-05":], t0["1988-05":], 12)}
R, C, K = load(); q = np.log1p(R.fillna(0)).cumsum(); T = sum(np.sign(q - q.shift(k)) for k in (21, 63, 252)) / 3; T = T.where(R.notna()); T0 = book(T, R, C, K); T0.to_frame("t").to_parquet(RUN + "trend_book.parquet"); B = pd.read_parquet(RUN + "books_a.parquet"); B["MIX3"] = B[["A1", "A2", "A3"]].mean(axis=1)
O["clues against price trend of the same 62 markets, 2008 on"] = {n: alpha(B[n]["2008":], T0["2008":], 252) for n in B}; mixt = lambda a: (B.MIX3 / B.MIX3["2008":].std() * a + T0 / T0["2008":].std() * (1 - a))["2008":]; O["trend alone, half trend half MIX3"] = [stat(mixt(0))["sharpe"], stat(mixt(.5))["sharpe"], stat(mixt(.5))["se"]]
M = pd.read_csv("/home/user/w/r/research/grand2/challenger/out/daily.csv", index_col=0, parse_dates=True).MINT; Md = np.log1p(M).cumsum().reindex(CAL, method="ffill").diff()["2020-01-02":]; m3 = B.MIX3.reindex(Md.index)
def yr(x): return float(np.expm1(x.sum() / ((x.index[-1] - x.index[0]).days / 365.25))) * 100
def fall(x): c = np.exp(x.cumsum()); return float((1 - c / c.cummax()).max()) * 100
cash = (day("DGS3MO", 10).ffill() / 25200).reindex(Md.index)
base = Md.std(); O["MINT with MIX3 beside it, 2020 to June 2025, same swing"] = {}
for w in (0, .1, .2, .3):
    for h in (1, .5):
        z = m3 - (1 - h) * m3.mean(); y = (1 - w) * (Md - cash) + w * z * (base / m3.std()); y = y * (base / y.std()) + cash; O["MINT with MIX3 beside it, 2020 to June 2025, same swing"][f"{int(w*100)}% of risk, effect x{h}"] = [round(yr(y), 1), round(fall(y), 1)]
O["link MIX3 with MINT"] = round(float(Md.corr(m3)), 2)
json.dump(O, open("../out/why.json", "w"), indent=1); print(json.dumps(O, indent=0))
