"""THREE-1 checks and the count. usage: sums.py d3 | d4 | holm"""
from base3 import *
from sklearn.metrics import roc_auc_score as auc
def d3():
    """Does the chance of a big win only predict a wide spread of results? Same score against big losses and against size."""
    te = pd.read_parquet(f"{T3}/oos.parquet"); O = {}
    for k, g in te.groupby("kind"):
        t = np.where(g.p < g.lo, 0, np.where(g.p > g.hi, 2, 1)); f = lambda z: float(np.average([auc(h[z.name] if z.name in h else z[h.index], h.p) for _, h in g.groupby(g.t0.dt.year)], weights=g.groupby(g.t0.dt.year).size()))
        g = g.reset_index(drop=True); bl = (g.y <= g.y.quantile(.1)).astype(int).rename("bl"); O[k] = dict(auc_big_loss=float(np.average([auc(bl[h.index], h.p) for _, h in g.groupby(g.t0.dt.year)], weights=g.groupby(g.t0.dt.year).size())), spread_of_results_by_third=[g.y[t == i].std() for i in range(3)], median_by_third=[g.y[t == i].median() for i in range(3)], average_trade_days=[(g.t1 - g.t0).dt.days[t == i].mean() for i in range(3)], single_clue_auc={c: float(np.average([auc(h.big, h[c].fillna(h[c].median())) for _, h in g.groupby(g.t0.dt.year)], weights=g.groupby(g.t0.dt.year).size())) for c in ("vol", "vol_ratio", "r7", "r30", "r90", "above200", "from_high")})
    save("d3_spread", O)
def d4():
    """What MINT would hold if the Bitcoin funding book were replaced by the many-coin one, and with the leads added on spare risk at real size (no borrowing)."""
    B = pd.read_parquet(f"{T3}/best.parquet").fillna(0)["2020-06-01":]; X = {n: pd.read_parquet(f"{T3}/st_{n}.parquet").r.reindex(B.index).fillna(0) for n in ("o2", "o4", "o5", "o6")}; tb = TBx.reindex(B.index).fillna(0); b = B.best; O = {}
    O["best system alone"] = dict(per_year=100 * 365 * b.mean(), sharpe=b.mean() / b.std() * ann)
    many = X["o5"] + tb * 0; O["many-coin funding instead of Bitcoin funding"] = eqgain(b, .5 * B.btc + .5 * B.gold + .5 * (many + (B.carry - (B.carry - tb * 0)) * 0 + tb)); O["2022 on"] = eqgain(b["2022-01-01":], (.5 * B.btc + .5 * B.gold + .5 * (many + tb))["2022-01-01":])
    for n, w in (("o2", .1), ("o4", .3), ("o6", .1)): O[f"plus {w:.0%} of money in {n}"] = eqgain(b, b + w * X[n])
    save("d4_real_size", O)
TBx = tbill()
def holm():
    L = lambda n: json.load(open(f"{HERE}/out/{n}.json")); s2, s3, w1, w4, w5, en = L("s2_every_hour"), L("s3_jumps"), L("w1_chance"), L("w4_money"), L("w5_price_only"), L("engine"); A = "adding to the best system at 20% of risk"
    P = {"S2 react every hour": s2["check every hour, 720 h"]["p"], "S3 trade sudden moves": s3["threshold 5, 5 min late"]["p"], "W1 chance of a big win": w1["all"]["p"], "W2 Bitcoin and gold trades (worse of two)": max(w4["btc trades"]["rank_p_one_sided"], w4["gold trades"]["rank_p_one_sided"]), "W3 predicted top end": w1["W3 predicted top end vs result"]["p"], "W4 Bitcoin": w4["W4 Bitcoin"]["p"], "W4 gold": w4["W4 gold"]["p"], "W4 coins": w4["W4 other coins, change in reward per risk"]["p"], "W5 price-only model": w5["p"], **{f"O{i}": L(f"o{i}")["p"] for i in range(1, 9)}, "E1 engine": en["engine"]["p"], "Combined": en[A]["engine"]["p"], "C1 park in T-bills": L("c12_funding")["C1 parked against always"]["p"], "C2 many coins": L("c12_funding")["C2 many against parked Bitcoin"]["p"]}
    def h(d): m = 0; r = {}; n = len(d); [r.__setitem__(k, (p, m := max(m, min(1, p * (n - i))))) for i, (k, p) in enumerate(sorted(d.items(), key=lambda x: x[1]))]; return r
    save("holm", dict(all_21=h(P), streams_8=h({k: v for k, v in P.items() if k[0] == "O"})))
if __name__ == "__main__": globals()[sys.argv[1]]()
