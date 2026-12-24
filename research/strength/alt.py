"""Nine alternatives against the plain rule. Choice on data to December 2014, one look at January 2015 to June 2025. SHORTABLE countries, base costs, each with its own measured trading."""
from core import *
from turnover import frame
P0, K = frame(); S0 = [m for m in P0]; T0 = json.load(open(f"{OUT}/turnover.json"))["used"]
def turn_of(sig):
    """Median over country groups of units traded a year, same accounting as turnover.py, any signal (months x shares)."""
    o = []; r = P0.pct_change(fill_method=None).fillna(0)
    for g in K.unique():
        c = K.index[K == g]; k = sig[c].rank(axis=1, pct=True); T = 0
        for side in (k > 2 / 3, k <= 1 / 3): w = side.astype(float); w = w.div(w.sum(axis=1).replace(0, np.nan), axis=0).fillna(0); q = w.shift(1) * (1 + r[c]); q = q.div(q.sum(axis=1).replace(0, np.nan), axis=0).fillna(0); T = T + (w - q).abs().sum(axis=1)
        o.append(float(T["2000":].mean() * 12))
    return float(np.median(o))
l = np.log(P0); mom = lambda a, b: l.shift(b) - l.shift(a); hi = P0 / P0.rolling(12, min_periods=12).max()
TV = {"plain": T0, "6-1 months": turn_of(mom(6, 1)), "12-7 months": turn_of(mom(12, 7)), "3-1": turn_of(mom(3, 1)), "9-1": turn_of(mom(9, 1)), "52-week high": turn_of(hi), "value": turn_of(-mom(60, 12))}
F = {"plain": "ret_12_1", "6-1 months": "ret_6_1", "12-7 months": "ret_12_7", "3-1": "ret_3_1", "9-1": "ret_9_1", "52-week high": "prc_highprc_252d", "value": "be_me", "own strength (market, size, value removed)": "resff3_12_1"}
G = {k: jkp(v).reindex(columns=SHORTABLE) for k, v in F.items()}; TV["own strength (market, size, value removed)"] = 1.15 * T0      # assumption: 15% more trading than the plain rule; cannot be measured in our panel
tr = lambda c, lv: COSTS[lv]["tr"][0] + COSTS[lv]["tax"] * TAX.get(c, 0)
def build(lv):
    net = {k: G[k] - pd.Series({c: yearly_cost(c, lv, TV[k]) / 12 for c in SHORTABLE}) for k in G}; V = {"plain": net["plain"]}
    for k in ("6-1 months", "12-7 months", "own strength (market, size, value removed)", "52-week high"): V[k] = net[k]
    four = [G[k] for k in ("3-1", "6-1 months", "9-1", "plain")]; t4 = .75 * np.mean([TV[k] for k in ("3-1", "6-1 months", "9-1", "plain")])      # trades of the four partly cancel: 25% less, assumption
    V["average of 3, 6, 9, 12 months"] = sum(four) / 4 - pd.Series({c: yearly_cost(c, lv, t4) / 12 for c in SHORTABLE})
    d = daily().reindex(columns=SHORTABLE); sd = (d.rolling(126, min_periods=100).std()).resample("ME").last(); sd.index = me(sd.index); tgt = sd.expanding(36).median(); sc = (tgt / sd).clip(upper=2).shift(1)
    m2 = market().reindex(columns=SHORTABLE); bear = ((1 + m2).rolling(24, min_periods=24).apply(np.prod, raw=True) < 1).shift(1); sb = 1 - .5 * bear.astype(float).reindex(net["plain"].index)
    for nm, s in (("size cut when wild", sc.reindex(net["plain"].index)), ("half size after a two-year market fall", sb)): V[nm] = net["plain"] * s - s.diff().abs() * 2 * pd.Series({c: tr(c, lv) for c in SHORTABLE})
    V["half strength, half cheapness"] = .5 * net["plain"] + .5 * net["value"]
    W = {}; mk = market()
    for c in SHORTABLE: L = legs(c); W[c] = L[3.0] - mk[c].reindex(L.index) - (T0 / 2 * tr(c, lv) + COSTS[lv]["wh"] * .025 + .001) / 12
    V["bought side only, hedged with the market"] = pd.DataFrame(W); return V
if __name__ == "__main__":
    O = dict(trading=TV); 
    for lv in ("base", "heavy", "none"):
        V = build(lv); B = {k: book(x)["1990":] for k, x in V.items()}; ix = sorted(set.intersection(*[set(x.index) for x in B.values()])); B = {k: x.reindex(ix) for k, x in B.items()}; r = {}      # same months for all, so that the choice is fair
        for k, x in B.items(): r[k] = dict(to_2014=boot_sr(x[:"2014"]), from_2015=boot_sr(x["2015":]), from_jul_2020=boot_sr(x["2020-07":]), against_plain_to_2014=diff_sr(x[:"2014"], B["plain"][:"2014"]) if k != "plain" else None, against_plain_2015=diff_sr(x["2015":], B["plain"]["2015":]) if k != "plain" else None, against_plain_all=diff_sr(x, B["plain"]) if k != "plain" else None, worst_month=float(x.min() * 100))
        ks = [k for k in r if k != "plain"]; h = holm([r[k]["against_plain_all"]["p"] for k in ks]); [r[k].__setitem__("holm_all", v) for k, v in zip(ks, h)]; best = max(r, key=lambda k: r[k]["to_2014"]["sr"]); O[lv] = dict(rules=r, chosen_to_2014=best)
        print(lv, "chosen", best); [print(f"  {k:45s} to14 {v['to_2014']['sr']:.2f} ({v['to_2014']['se']:.2f}) 2015+ {v['from_2015']['sr']:.2f} ({v['from_2015']['se']:.2f}) Jul20+ {v['from_jul_2020']['sr']:.2f} worst {v['worst_month']:.1f}" + (f" | vs plain to14 {v['against_plain_to_2014']['diff']:+.2f} 2015+ {v['against_plain_2015']['diff']:+.2f} ({v['against_plain_2015']['se']:.2f}) all {v['against_plain_all']['diff']:+.2f} ({v['against_plain_all']['se']:.2f}) holm {v['holm_all']:.2f}" if k != "plain" else "")) for k, v in r.items()]
        if lv == "base": pd.DataFrame(B).to_parquet(f"{RAW}/strength_alts.parquet")
    print(TV); save("alternatives", O)
