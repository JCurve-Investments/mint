"""Test 8, repaired (amendment 1): old currencies with the interest gap, free floaters only; old indexes with a day's delay (stale prices)."""
from t_trend import *
import json as J
def rate(s): x = pd.read_csv(f"{F}/ir_{s}.csv" if os.path.exists(f"{F}/ir_{s}.csv") else f"{RAW}/income/fred_{s}.csv", index_col=0, parse_dates=True).iloc[:, 0]; x = pd.to_numeric(x, errors="coerce").dropna(); return x[x.index < END]
R = dict(DEXJPUS="INTDSRJPM193N", DEXUSUK="IR3TIB01GBM156N", DEXCAUS="IR3TIB01CAM156N", DEXUSAL="IR3TIB01AUM156N", DEXUSNZ="IR3TIB01NZM156N", DEXNOUS="IR3TIB01NOM156N", DEXSDUS="IR3TIB01SEM156N", DEXDNUS="IR3TIB01DKM156N", DEXSZUS="IR3TIB01CHM156N"); FLOAT = dict(DEXUSAL="1983-12-12", DEXUSNZ="1985-03-04", DEXSDUS="1992-11-19", DEXNOUS="1992-12-10")
ix = pd.date_range("1973-01-01", END - D, freq="B"); us = rate("IR3TIB01USM156N").shift(1).reindex(ix, method="ffill"); P, G = {}, {}
for s, k in R.items():
    x = fred(s); x = 1 / x if s not in ("DEXUSUK", "DEXUSAL", "DEXUSNZ") else x; x = x[max("1973-04-01", FLOAT.get(s, "1973-04-01"), str(rate(k).index[0])[:10]):]; P[s] = x; q = rate(k).shift(1); G[s] = (q.reindex(ix, method="ffill", limit=60) - us) / 100 / 252
p = pd.DataFrame(P).reindex(ix).ffill(limit=5); g = pd.DataFrame(G); q = p.pct_change(fill_method=None); S = score(p, (20, 63, 126)); C = calls(S); O = {}
def run(a, z, k=0, gap=True): Q, live = book(C.shift(k)[a:z], (q + (g if gap else 0))[a:z], .0004, ppy=252, cap=3); return Q
for a, z in (("1974", "2003"), ("1974", "1988"), ("1989", "2003"), ("2004", "2025")): Q = run(a, z); O[f"currencies {a}-{z}"] = dict(net=sr(Q[1], 252), gross=sr(Q[0], 252)["sr"], doubled=sr(Q[2], 252)["sr"], day_later=sr(run(a, z, 1)[1], 252)["sr"], without_interest=sr(run(a, z, 0, False)[1], 252)["sr"])
c, S_, qi = None, None, None; I = {s: yh(s).c for s in "^GSPC ^IXIC ^N225 ^FTSE ^GDAXI ^HSI ^FCHI ^GSPTSE ^AORD ^STI ^KS11 ^TWII ^BSESN ^MXX ^AEX ^SSMI ^KLSE ^JKSE ^DJI ^BFX ^ATX".split()}
pi = pd.DataFrame(I)["1973":]; pi = pi[pi.index.dayofweek < 5].ffill(limit=5); qi = pi.pct_change(fill_method=None).clip(-.4, .4); Ci = calls(score(pi, (20, 63, 126)))
QI = {k: book(Ci.shift(1)["1974":"2003"], qi["1974":"2003"], .0004, ppy=252, cap=3)[0][k] for k in (0, 1, 2)}; HI = book((Ci.notna() * 1.)["1974":"2003"], qi["1974":"2003"], .0004, ppy=252, cap=3)[0][1]; O["indexes 1974-2003, a day later"] = dict(net=sr(QI[1], 252), over_always_long=eqgain(HI, QI[1], ppy=252))
QF = run("1974", "2003"); m = lambda k: pd.concat([QF[k], QI[k]], axis=1, sort=True).fillna(0).mean(axis=1); O["PRIMARY new years, repaired"] = dict(net=sr(m(1), 252), doubled=sr(m(2), 252)["sr"], gross=sr(m(0), 252)["sr"])
Q4 = run("2004", "2025"); Qi4 = book(Ci.shift(1)["2004":], qi["2004":], .0004, ppy=252, cap=3)[0]; cal = lambda k: (Q4[k].add(Qi4[k], fill_value=0) / 2).reindex(pd.date_range("2014-06-01", END - D)).fillna(0); O["mint"] = mint(cal(0), cal(1), cal(2)); O["2004 on together"] = sr(pd.concat([Q4[1], Qi4[1]], axis=1, sort=True).fillna(0).mean(axis=1), 252); series("DIR2-T1", cal(1))
W = coins(); r, fd = W["r"], W["f"].fillna(0); Z = calls(score(W["c"], (28, 91, 182))).clip(lower=0); Q, _ = book(Z, r, .0015, fd * 0); O["DIR-H1 long only, spot"] = dict(net=sr(Q[1]), doubled=sr(Q[2]), over_always_long=eqgain(book((Z.notna() * 1.).where(Z.notna()), r, .0015, fd * 0)[0][1], Q[1]), mint=mint(Q[0], Q[1], Q[2])); series("DIR-H1-long", Q[1])
save("fx", O)
