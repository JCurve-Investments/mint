"""The exam: trained MINT against old MINT. usage: exam.py futures | real   (each run once on the nominee; see PREREG_CLONE1.md)"""
import json, os, sys
import numpy as np, pandas as pd
import worlds as Wd, policy as Po, fetch_real as Fr
F, W0 = Wd.F, Wd.W0; T = json.load(open(f"{Wd.HERE}/out/trained.json")); RD = Fr.OUT


def trade(Q, who):
    """Holdings and daily net returns of old MINT, M1 (average of the four specialists) or M2 (all at once)."""
    if who == "old": return Po.run(Q, Po.OLD, full=True)[1:]
    S = lambda nm: list(T[Q["a"]][nm]["settings"].values())
    if who == "M2": return Po.run(Q, S("all at once"), full=True)[1:]
    return Po.run_held(Q, np.mean([Po.run(Q, S(f"only {k}"), full=True)[1] for k in Wd.KINDS], 0))


def stats(x):
    g = np.prod(1 + x, 1) - 1; d = -F.maxdd(x); r = lambda v: round(100 * float(v), 2)
    return dict(mean=r(g.mean()), median=r(np.median(g)), p5=r(np.percentile(g, 5)), profit_pct=r((g > 0).mean()), fall=r(d.mean()), fall_worst5=r(np.percentile(d, 95)), within20=r((d < .2).mean()), within10=r((d < .1).mean()))


def futures():
    SRC = Wd.source(1); R = {}
    for tag, kinds, seed in (("four futures", Wd.KINDS, 777001), ("SIDEWAYS", ("SIDEWAYS",), 777002), ("AS-HISTORY", ("AS-HISTORY",), 777003)):
        P = Wd.futures(SRC, 4000, seed, kinds); Q = {a: Po.prep(a, *Wd.asset(P, a)) for a in ("btc", "gold")}; D = {"btc": P["db"], "gold": P["dg"]}; R[tag] = {}; net, H = {}, {}
        for who in ("old", "M1", "M2"):
            for a in Q: H[who, a], x = trade(Q[a], who); net[who, a] = F.realised(a, x, D[a])[:, W0:]
            acc = .5 * net[who, "btc"] + .5 * net[who, "gold"]; o = R[tag][who] = dict(account=stats(acc))
            net[who, "acc"] = acc
            for a in Q:
                o[a] = dict(all=stats(net[who, a]), invested=round(100 * float((H[who, a][:, W0:] > 1e-9).mean())))
                if len(kinds) == 4:
                    for j, k in enumerate(kinds): o[a][k] = stats(net[who, a][P["kind"][a] == j])
                    lag = {}
                    for k, down in (("RISE-DROP", True), ("DROP-RISE", False)):
                        i = np.flatnonzero(P["kind"][a] == kinds.index(k)); t = P["turn"][a][i]; h = H[who, a]
                        at = np.array([h[n, s] for n, s in zip(i, t)]); use = at > .05 if down else at < .05; w = []
                        for n, s, hs in zip(i[use], t[use], at[use]):
                            z = h[n, s:] < .5 * hs if down else h[n, s:] > .05; w.append(int(z.argmax()) if z.any() else 999)
                        lag["days to halve after top" if down else "days to return after bottom"] = float(np.median(w))
                    o[a]["reaction"] = lag
        if len(kinds) == 1: continue
        for who in ("M1", "M2"):
            g = lambda w: np.prod(1 + net[w, "acc"], 1) - 1; df = g(who) - g("old"); o, b = R[tag][who], R[tag]["old"]
            br = {a: {k: round(o[a][k]["mean"] - b[a][k]["mean"], 2) for k in kinds} for a in Q}
            o["E1"] = dict(gain=round(100 * df.mean(), 2), se=round(100 * df.std() / 4000 ** .5, 2), fall_change=round(o["account"]["fall"] - b["account"]["fall"], 2))
            o["E1"]["pass"] = bool(o["E1"]["gain"] >= 1 and o["E1"]["fall_change"] <= 0)
            o["E2"] = dict(gain=br, **{"pass": all(sum(v > 0 for v in br[a].values()) >= 3 and min(br[a].values()) >= -2 for a in Q)})
    return R


def panel(nm, a, end="2025-06-30"):
    d = pd.read_csv(f"{RD}/{nm}.csv", parse_dates=["date"]); d = d[d.date <= end]
    if nm in ("EURUSD", "GBPUSD", "USDJPY"):       # bad ticks: single closes more than 5% away from both neighbours
        c = d.c.values; bad = np.r_[False, (np.abs(c[1:-1] / c[:-2] - 1) > .05) & (np.abs(c[1:-1] / c[2:] - 1) > .05), False]; d = d[~bad]
    s = d.set_index("date").c; ix = pd.date_range(s.index[0], s.index[-1]); dec = ix.isin(s.index); s = s.reindex(ix).ffill()
    f = np.full(len(ix), (.08 if a == "btc" else .05) / 365); return ix, Po.prep(a, s.values[None], dec[None], f[None])


def real():
    R = {}; rng = np.random.default_rng(5)
    def market(nm, a, end="2025-06-30", start=None):
        ix, Q = panel(nm, a, end); out = {}; i0 = W0 if start is None else max(W0, ix.searchsorted(pd.Timestamp(start)))
        for who in ("old", "M1", "M2"):
            H, x = trade(Q, who); x = x[:, i0:]; e = float(np.prod(1 + x)); y = x.shape[1] / 365
            out[who] = pd.Series(x[0], ix[i0:]); R.setdefault(nm + (" 2020-25" if start else ""), {})[who] = dict(yearly=round(100 * (e ** (1 / y) - 1), 2), sharpe=round(float(x.mean() / x.std() * 365 ** .5), 2), fall=round(-100 * float(F.maxdd(x)[0]), 1), invested=round(100 * float((H[0, i0:] > 1e-9).mean())))
        return out
    G = {"crypto": [("BTC", "btc", "2019-12-31")] + [(m, "btc", "2025-06-30") for m in list(Fr.G1)[1:]], "other": [("Gold", "gold", "2019-12-31")] + [(m, "gold", "2025-06-30") for m in list(Fr.G2)[1:]]}
    S = {g: {m: market(m, a, e) for m, a, e in L} for g, L in G.items()}; E = {}
    for who in ("M1", "M2"):
        mo = {}; o = {}
        for g in S:
            d = pd.concat([s[who] - s["old"] for s in S[g].values()], axis=1).mean(axis=1); o[g] = round(36500 * d.mean(), 2)
            mo[g] = pd.DataFrame(dict(s=d.groupby(d.index.to_period("M")).sum(), n=d.groupby(d.index.to_period("M")).size()))
        al = mo["crypto"].join(mo["other"], how="outer", lsuffix="c", rsuffix="o").fillna(0).values; B = al[rng.integers(0, len(al), (20000, len(al)))].sum(1)
        bs = 36500 * .5 * (B[:, 0] / np.maximum(B[:, 1], 1) + B[:, 2] / B[:, 3]); pt = .5 * (o["crypto"] + o["other"])
        fall = {g: round(float(np.mean([R[m][who]["fall"] - R[m]["old"]["fall"] for m in S[g]])), 2) for g in S}; fa = .5 * sum(fall.values())
        p = float((bs - bs.mean() >= pt).mean())       # chance of a gain this large if the true gain were zero
        better = {g: f"{sum(R[m][who]['sharpe'] > R[m]['old']['sharpe'] for m in S[g])}/{len(S[g])}" for g in S}
        E[who] = dict(gain_per_year=round(pt, 2), by_group=o, ci90=[round(float(v), 2) for v in np.percentile(bs, [5, 95])], p=round(p, 4), fall_change=round(fa, 2), fall_by_group=fall, better_risk_adjusted=better, **{"pass": bool(pt > 0 and p < .05 and fa <= 1)})
    for m, a in (("BTC", "btc"), ("Gold", "gold")): market(m, a, start="2020-01-01")
    return dict(E3=E, markets=R)


if __name__ == "__main__":
    m = sys.argv[1]; r = dict(nominee=T["nominee"], **{"futures": futures, "real": real}[m]()); json.dump(r, open(f"{Wd.HERE}/out/exam_{m}.json", "w"), indent=1)
