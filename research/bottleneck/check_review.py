"""After the independent review: my own check of the findings that change a verdict. Can only lower a verdict."""
import warnings; warnings.filterwarnings("ignore"); import tests as T
from tests import *
cap = {}; T.save = lambda n, r: cap.__setitem__(n, r); S = {}
s = store("y_btc", "close"); s.index = s.index.normalize(); B = btc_day(); s = pd.concat([s[s.index < B.index[0]], B])
def score(P): num = den = 0.; n = {}; L = [(np.asarray(x, float), np.asarray(y, float)) for x, y, _ in P.values()]; r = [(rho(x, y)) for x, y in L if (np.isfinite(x) & np.isfinite(y)).sum() > 60]; return sum(a * k for a, k in r) / sum(k for _, k in r)
E22 = pd.read_csv(f"{RAW}/etf22.csv", index_col=0, parse_dates=True)
def etf(K):
    P = {}
    for m in E22: c = E22[m].dropna(); a, z = trend_book(c, K); l = np.log(c); P[m] = (z - a, (l.shift(-6) - l.shift(-1)) / l.diff().ewm(halflife=20).std(), c.index)
    return P
def btc(K): a, z = trend_book(s, K); x = (z - a)["2017-09-01":]; return rho(x.values, btc_from(x.index))[0]
S["look_backs: Bitcoin, 22 funds, 26 other markets"] = {str(K): [btc(K), score(etf(K)), score(fresh(K))] for K in ((21, 63, 126, 252), (20, 60, 120, 240), (22, 66, 132, 264), (19, 58, 120, 245), (25, 70, 140, 260), (30, 91, 182, 365))}
for m in OLD: OLD[m] = int(m != "SIF")
pooled("x", fresh((21, 63, 126, 252))); S["26 markets, only years the 22 funds do not cover"] = {k: cap["x"][k] for k in ("n", "rho", "p", "halves")}
p = px6(); a = books(p)["2018-01-01":END - D]
def m(K): u, z = trend_book(s, K); x = z - u; return P1.gain(a.values, books(p, lambda h, q: np.where(on_signal(q), np.where(x.reindex(q.index, method="ffill", limit=2).values < 0, .5, 1.), 0.))["2018-01-01":END - D].values)
S["Bitcoin points a year with other look-backs"] = {str(K): m(K) for K in ((21, 63, 126, 252), (20, 60, 120, 240), (22, 66, 132, 264), (30, 91, 182, 365))}
json.dump(S, open(f"{HERE}/out/check_review.json", "w"), indent=1, default=float); print(json.dumps(S, default=lambda v: round(float(v), 4)))
