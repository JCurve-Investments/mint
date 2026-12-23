import sys, os
B_ = "/home/user/wt/e8/research/edge1"; sys.path[:0] = [f"{B_}/inv1"]
import importlib.util, json, numpy as np, pandas as pd
import run as R1
from clues import *
X = pd.read_parquet("/tmp/e8/raw/t3/best.parquet").fillna(0)["2021-01-01":"2025-05-31"]; ix = X.index; w = np.linalg.lstsq(X[["btc", "carry", "gold"]].values, X.best.values, rcond=None)[0]; print("weights", w.round(3)); btc, gold = w[0] * X.btc, w[2] * X.gold
P = json.load(open(f"{B_}/inv1/finalists.json"))["combination"]; clue = sum(R1.scale(R1.get(k), CLUE[k][1], str(pd.Timestamp(CLUE[k][2]) - D)[:10]) for k in P) / len(P); m1 = (1 + .5 * clue.reindex(ix, method="ffill").shift(1).fillna(0)).clip(0, 2)
def mult(f, a):
    T = pd.read_parquet(f"/tmp/e8/raw/e1/inv2/{f}.parquet"); m = pd.Series(1., ix)
    for r in T.itertuples(): m[(ix > r.t0) & (ix <= r.t1)] = np.clip(1 + .5 * r.s, 0, 2)
    return m
on = lambda s: (s != 0) * 1.; cost = lambda m, s, c: c * (m.diff().abs().fillna(0) * on(s)) * .5 * .5
better = btc * (m1 - 1) - cost(m1, btc, .001); mb, mg = mult("own_btc", 0), mult("own_gold", 0); win = btc * (mb - 1) + gold * (mg - 1) - cost(mb, btc, .001) - cost(mg, gold, .0005)
for k in ("run", "clues"): sys.modules.pop(k, None)
os.chdir(f"{B_}/inv3"); sys.path.insert(0, f"{B_}/inv3"); import exam3 as E3
d = E3.load(); s = E3.frozen("D2", d); tr = pd.Series(0., ix)
for a, c in (("GC", .0005), ("BTC", .001)):
    m = E3.ix([a]); w_ = np.arange(len(d.yr)); q = s(w_, m)[:, 0]; r, g, _ = E3.book(s(w_, m), d.y[np.ix_(w_, m)], d.V[np.ix_(w_, m)], cost=c); z = pd.Series(r, d.W[:len(r)]); z = z[z.index >= "2020-12-28"]; z = z / z.std(); z.index = z.index + pd.Timedelta(days=7); tr = tr.add(z.groupby(z.index).sum().reindex(ix).fillna(0), fill_value=0)
b5 = pd.read_parquet("/tmp/e8/raw/e1/follow_f5.parquet").r; b5.index = pd.to_datetime(b5.index); M = lambda x: (1 + x).resample("MS").prod() - 1; cur = M(X.best); bond = b5.reindex(cur.index).fillna(0); trm = tr.resample("MS").sum(); sd = cur.std(); ex = X.btc * 0; ex[:] = 21.4 * w[0] * .0001 / 365
S = {"current MINT": cur, "better information": M(X.best + better), "big-winner sizing": M(X.best + win), "transfer from other markets": cur + .25 * sd * trm / trm.std(), "cheaper orders": M(X.best + ex), "bonds after shares": cur + .25 * sd * bond / b5["2002":].std()}
S["all together"] = M(X.best + better + win + ex) + (S["transfer from other markets"] - cur) + (S["bonds after shares"] - cur); O = {}; bm = M(X.btc); topm = bm.nlargest(6).index; gg = np.random.default_rng(980001)
for n, x in S.items():
    y = x * sd / x.std(); e = y - cur; i = gg.integers(0, len(e) - 2, (4000, len(e) // 3)); boot = (e.values[i] + e.values[i + 1] + e.values[i + 2]).sum(1) / (3 * (len(e) // 3)); eq = (1 + y).cumprod(); O[n] = dict(per_year=100 * (np.prod(1 + x) ** (12 / len(x)) - 1), sharpe=float(x.mean() / x.std() * 12 ** .5), gain_equal_risk=1200 * e.mean(), se=1200 * boot.std(), worst_fall_monthly=100 * float((eq / eq.cummax().clip(lower=1) - 1).min()), best_bitcoin_months_kept=float(x[topm].sum() / cur[topm].sum()))
json.dump(O, open(f"{B_}/integ/out/integration.json", "w"), indent=1, default=float)
for n, v in O.items(): print(n, {a: round(b, 2) for a, b in v.items()})
