"""Real funds that follow the rule, less the plain fund of the same market. Total return, fees inside. Before the .5% a year for lending of the plain fund unless said."""
from core import *
E = "/home/user/raw/etf"
def px(m): j = json.load(open(f"{E}/{m}.json"))["chart"]["result"][0]; t = pd.to_datetime(j["timestamp"], unit="s").normalize(); s = pd.Series(np.array(j["indicators"]["adjclose"][0]["adjclose"], float), t).dropna(); s = s[(s > 0) & (s.index < END)]; return s[~s.index.duplicated()]
O = {}; X = {}
for a, c in (("MTUM", "SPY"), ("IMTM", "EFA"), ("EEMO", "EEM"), ("XMMO", "MDY"), ("IEFM.L", "IMEU.L"), ("IWMO.L", "IWDA.L"), ("PDP", "SPY"), ("QMOM", "SPY"), ("IMOM", "EFA")):
    p = pd.concat([px(a), px(c)], axis=1).dropna(); med = p.rolling(5, center=True, min_periods=3).median(); p = p.where((p / med - 1).abs() < .12).ffill(); w = p.resample("ME").last(); r = w.pct_change().dropna(); r.columns = ["a", "c"]; be = r.cov().iloc[0, 1] / r.c.var(); d = r.a - r.c; h = r.a - be * r.c; X[a] = d; O[f"{a} less {c}"] = dict(pct_a_year=float(d.mean() * 1200), sr=boot_sr(d), after_beta=boot_sr(h), beta=float(be), from_jul_2020=boot_sr(d["2020-07":])["sr"], pct_from_jul_2020=float(d["2020-07":].mean() * 1200), first=str(d.index[0])[:7])
X = pd.DataFrame(X); M = X[["MTUM", "IMTM", "EEMO", "XMMO", "IEFM.L"]]["2015-02":]; b_ = book(M, look=36, minlook=12); O["five funds together, equal risk, .5% lending"] = boot_sr(book(M - .005 / 12, minlook=12)); O["five funds, simple average since Feb 2015"] = dict(boot_sr(M.mean(axis=1) - .005 / 12), pct=float(M.mean(axis=1).mean() * 1200 - .5))
j = jkp(); O["link_of_MTUM_less_SPY_with_us_strength_in_data_set"] = float(pd.concat([X.MTUM, j.usa], axis=1).dropna().corr().iloc[0, 1]); X.to_parquet(f"{RAW}/strength_funds.parquet"); save("funds", O)
for k, v in O.items(): print(k, clean(v))
