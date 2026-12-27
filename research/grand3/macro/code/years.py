"""How much rests on 2008 and 2022?"""
import sys, json
sys.argv = ["c3.py", "final"]; exec(open("c3.py").read().split("O = {}\n")[0])
B = pd.read_parquet(RUN + "books_a.parquet"); x = B[["A1", "A2", "A3"]].mean(axis=1); O = {}
def ex(z): z = z["2008":]; q = z[~z.index.year.isin([2008, 2022])].dropna(); return round(float(z.mean() / z.std() * 252 ** .5), 2), round(float(q.mean() / q.std() * 252 ** .5), 2)
O["MIX3 Sharpe since 2008, and without 2008 and 2022"] = ex(x); A = T[["A1", "A2", "A3"]].astype(float).fillna(0).mean(axis=1); w = norm(book(np.where(A > 0, 1.5, np.where(A < 0, .5, 1.)))); b = norm(book(np.ones(len(T))))
O["agreement rule"] = ex(w); O["take all"] = ex(b); d = (w - b)["2008":]; O["gain by year, points"] = {int(k): round(float(v) * 100, 1) for k, v in d.groupby(d.index.year).sum().items()}
ok = (yr >= 2008) & ~np.isin(yr, [2008, 2022]); q = pd.DataFrame(dict(q=CAL[T.i].to_period("Q").astype(str), n=T.net, s=np.sign(A)))[ok].groupby(["q", "s"]).n.mean().unstack(); g = (q[1.] - q[-1.]).dropna(); O["C3c without 2008 and 2022 (error)"] = [round(float(g.mean()), 3), round(float(g.std() / len(g) ** .5), 3)]
M = pd.read_csv("/home/user/w/r/research/grand2/challenger/out/daily.csv", index_col=0, parse_dates=True).MINT; O["MINT by year, pct"] = {int(k): round(float((1 + v).prod() - 1) * 100, 1) for k, v in M.groupby(M.index.year)}
json.dump(O, open("../out/years.json", "w"), indent=1); print(json.dumps(O))
# beside MINT, 2020 to June 2025, same swing, whole and half effect
from mk import day
Md = np.log1p(M).cumsum().reindex(CAL, method="ffill").diff()["2020-01-02":]; cash = (day("DGS3MO", 10).ffill() / 26100).reindex(Md.index); V = {}
yrs_ = (Md.index[-1] - Md.index[0]).days / 365.25; gr = lambda z: float(np.expm1(z.sum() / yrs_)) * 100; fl = lambda z: float((1 - np.exp(z.cumsum() - z.cumsum().cummax())).max()) * 100; g = np.random.default_rng(6)
for n, s in (("MIX3", x), ("agreement trend, 182 markets", w), ("plain trend, 182 markets", b)):
    s = s.reindex(Md.index).fillna(0); s = s * (Md - cash).std() / s.std(); long = w if n[0] == "a" else x if n[0] == "M" else b; sh_all = ex(long)[0]; V[n] = {"link with MINT": round(float(s.corr(Md)), 2), "Sharpe 2020-25": round(float(s.mean() / s.std() * 261 ** .5), 2)}
    for name, m in (("as in 2020-25", s.mean()), ("half of its Sharpe since 2008", sh_all / 2 * s.std() / 261 ** .5)):
        z = s - s.mean() + m; y = .85 * (Md - cash) + .15 * z; y = y * ((Md - cash).std() / y.std()) + cash; d = (y - Md).values; i = g.integers(0, len(d) - 65, (2000, len(d) // 65 + 1)); se = d[(i[..., None] + np.arange(65)).reshape(2000, -1)].mean(1).std() * 26100; V[n]["15% of risk, " + name] = dict(points=round(gr(y) - gr(Md), 1), error=round(float(se), 1), fall=round(fl(y), 1))
O["beside MINT"] = V; O["MINT alone"] = [round(gr(Md), 1), round(fl(Md), 1)]; json.dump(O, open("../out/years.json", "w"), indent=1); print(json.dumps(V, indent=0), O["MINT alone"])
pd.DataFrame({"MIX3": x, "agreement_trend": w, "plain_trend": b}).loc["1998":].round(7).to_csv("../out/daily_books.csv")
