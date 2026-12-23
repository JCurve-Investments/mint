"""Review: B4 without rolled futures, with a later fill, by half of exam, and per-market breadth."""
import os, sys; sys.path.insert(0, "/home/user/mint/research/tech1/patterns"); os.chdir("/tmp/rev")
from context import *
D = pd.read_parquet("/tmp/rev/pic.parquet"); D["s"] = (D.s0 + D.s1) / 2; P = pd.read_parquet(f"{R}/panel.parquet", columns=["m", "seg", "i", "y10latex", "c", "date"]); P["rawlate"] = P.groupby(["m", "seg"]).c.shift(-11) - P.groupby(["m", "seg"]).c.shift(-1); D = D.merge(P[["m", "seg", "i", "y10latex", "rawlate"]], on=["m", "seg", "i"], how="left"); mo = D.date.dt.strftime("%Y%m").values
f = lambda k, y="ya": (lambda r: f"n {r['n']} {r['link']:+.4f} se {r['se']:.4f} p {r['p']:.4f}")(link(D.s.values[k], D[y].values[k], mo[k], 2000)); al = np.ones(len(D), bool); fut = D.m.str.endswith("=F").values
print("fill one day later (next close):", f(al, "y10latex")); print("without futures:", f(~fut)); print("without futures, other group:", f(~fut & (D.kind == "other").values))
D["cost"] = 100 * D.kind.map(COST)
def tenth(q, col="raw10", mult=1):
    k = q.s.groupby([q.date, q.kind]).rank(pct=True); u = q[(k > .9) | (k <= .1)]; sg = np.where(k[u.index] > .9, 1, -1); n = pd.Series(sg * 100 * u[col] - 2 * mult * u.cost, u.index); g = pd.Series(sg, u.index); out = {}
    for kd in ("share", "other"):
        j = u.kind == kd; x = n[j].groupby(u.date[j]).mean().dropna(); b = boot(x.values, pd.Series(x.index).dt.strftime("%Y%m").values, 3000); L = [round(float((100 * u[col] * sg)[j & (g == s)].mean()), 3) for s in (1, -1)]; out[kd] = f"net {b['mean']:+.3f} se {b['se']:.3f} p {b['p']:.3f} yearly Sharpe {x.mean() / x.std() * 52 ** .5 / 2 ** .5:.2f} (long leg, short leg gross {L})"
    return out
print("tenths, all", tenth(D)); print("tenths, fill at next close", tenth(D, "rawlate")); print("tenths, double cost", tenth(D, "raw10", 2)); print("tenths, no futures", tenth(D[~fut])); print("tenths, no futures, next close", tenth(D[~fut], "rawlate")); print("tenths 2015-19", tenth(D[D.date < "2020-01-01"]), "\n 2020-25", tenth(D[D.date >= "2020-01-01"]))
q = D[D.kind == "other"]; z = q.groupby("m").apply(lambda g: spearmanr(g.s, g.ya, nan_policy="omit")[0]); print("futures by market", z[z.index.str.endswith("=F")].round(3).to_dict()); print("share of markets with a positive link", D.groupby("m").apply(lambda g: spearmanr(g.s, g.ya, nan_policy="omit")[0] > 0).mean())
