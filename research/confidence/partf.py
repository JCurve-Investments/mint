"""CONF-1 part F: robustness of the one stream that met its mark, and the combined candidate. usage: partf.py robust | combine"""
from base4 import *
import partd, partb
T = partd.T
def fd(cost=.0003, entry="open", **k):
    L = {}
    for n in partd.FUNDS:
        a = partd.yj(n)["2001-01-01":]; o = a.open * a.adj / a.close if entry == "open" else a.adj; L[n] = T.dip(o, a.adj, cost, **k)[0]
    return pd.DataFrame(L).mean(axis=1)["2002-01-01":END - D]
def robust():
    f = lambda x: dict(per_year=100 * 365 * x.mean(), sharpe=x.mean() / x.std() * ann, p=meanboot(x)["p"]); O = {"as tested": f(fd()), "costs 0.10% a side": f(fd(.001)), "bought at the next close instead of the open": f(fd(entry="close")), "100-day trend": f(fd(ma=100)), "300-day trend": f(fd(ma=300)), "fall of 1.5 normal moves": f(fd(z=1.5)), "fall of 0.5 normal moves": f(fd(z=.5)), "since 2013": f(fd()["2013-01-01":]), "since 2018": f(fd()["2018-01-01":])}
    x = fd(); y = fd(ma=1); O["dips without the trend condition"] = f(y); O["most money in use at once"] = 1.; save("f_robust", O)
def combine():
    b = pd.read_parquet(f"{T3}/best.parquet").fillna(0); X = b.best["2014-10-01":END - D]; dips = fd().reindex(X.index).fillna(0); dips2 = fd(.0006).reindex(X.index).fillna(0); late = fd(entry="close").reindex(X.index).fillna(0); O = {}
    sh = lambda x: dict(per_year=100 * 365 * x.mean(), growth=100 * (np.prod(1 + x.values) ** (365 / len(x)) - 1), sharpe=x.mean() / x.std() * ann, worst_fall=100 * float(F.maxdd(x.values[None])[0]), by_year={int(y): round(100 * (np.prod(1 + v) - 1), 1) for y, v in x.groupby(x.index.year)})
    for s in ("2014-10-01", "2020-01-01"):
        a = X[s:]; O[s] = dict(best=sh(a)); 
        for w in (.3, .5, 1.): O[s][f"plus fund dips at {w:.0%}"] = dict(**cmp_(X, X + w * dips, s), **{"record": sh((X + w * dips)[s:])}, late_entry_gain=cmp_(X, X + w * late, s)["gain"], double_cost_gain=cmp_(X, X + w * dips2, s)["gain"])
    # not validated: everything that looked good, together
    p = px6()
    def full(h, q): return partb.model(*partb.feats_btc(q))[0]
    m5, base = btc_books(p, full)[0].reindex(X.index).fillna(0), btc_books(p)[0].reindex(X.index).fillna(0); o2 = pd.read_parquet(f"{T3}/st_o2.parquet").r.reindex(X.index).fillna(0); H = X + .5 * (m5 - base); s = "2018-01-01"; O["hopeful, not validated"] = {"best with the full confidence model on Bitcoin": cmp_(X, H, s), "and Bitcoin dips 10%": cmp_(X, H + .1 * o2, s), "and fund dips 50%": cmp_(X, H + .1 * o2 + .5 * dips, s)}
    M = pd.DataFrame(dict(b=X, x=dips)).resample("MS").sum(); O["fund dips in months the best system loses"] = [100 * M.x[M.b < 0].mean(), 100 * M.x[M.b >= 0].mean()]; O["daily link"] = float(X.corr(dips)); save("f_combined", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
