"""New information or price repeated? Rules: PLAN_REDUNDANCY.md. usage: python3 redundancy.py <history folder> <out.json>. No future return is used."""
import json, sys
import numpy as np, pandas as pd
from scipy.stats import norm, rankdata
H, OUT = sys.argv[1:3]; E8 = "/tmp/e8/raw/"; RNG = np.random.default_rng(960101); LAST = pd.Timestamp("2025-06-24")
rd = lambda n: pd.read_parquet(f"{H}/{n}.parquet")


def S(f, s):
    d = rd(f) if isinstance(f, str) else f; x = d[d.series_id == s].drop_duplicates("event_time", keep="last").set_index("event_time").value.sort_index(); x.index = x.index.tz_localize(None); return x


W = lambda x, how: getattr(x[x.index < LAST + pd.Timedelta(days=1)].resample("W-TUE"), how)()      # week = Wednesday to Tuesday, UTC
avg, last, tot = (lambda x: W(x, "mean")), (lambda x: W(x, "last")), (lambda x: W(x, "sum")); lg = np.log
m = rd("metrics"); b = "binance.btcusdt."; c = rd("chain"); cm = "coinmetrics.btc."; g = rd("gld"); cb, cg = rd("cot_btc"), rd("cot_gold"); k = "kraken.pf_xbtusd."; kb = rd("k_orderbook")
C = lambda d, p, a, z: (S(d, p + a) - S(d, p + z)) / S(d, p + "open_interest_all")
fr = lambda i: pd.read_csv(E8 + i).pipe(lambda d: pd.Series(d.close.values, pd.to_datetime(d.t))); at = lambda s: last(s.resample("D").last().ffill())
X = {"funding Binance": avg(S("funding_binance", b + "funding")), "funding KuCoin": avg(S("funding_kucoin", "kucoin.xbtusdtm.funding")), "funding Deribit": avg(S("funding_deribit", "deribit.btc.funding")),
     "open interest change": lg(last(S(m, b + "oi"))).diff(), "taker buy/sell ratio": lg(avg(S(m, b + "taker_ratio"))), "all accounts long/short": lg(avg(S(m, b + "all_accounts_ls"))),
     "Deribit volatility index": lg(avg(S("dvol", "deribit.dvol_btc"))), "VIX": lg(avg(fr("y_VIX.csv"))), "gold volatility GVZ": lg(avg(fr("y_GVZ.csv"))),
     "exchange net flow": tot(S(c, cm + "FlowInExNtv") - S(c, cm + "FlowOutExNtv")), "exchange gross flow": lg(avg(S(c, cm + "FlowInExNtv"))), "active addresses": lg(avg(S(c, cm + "AdrActCnt"))), "hash rate": lg(avg(S(c, cm + "HashRate"))),
     "stablecoin supply change": lg(last(S("stable", "defillama.stablecoins_usd"))).diff(),
     "CFTC BTC hedge funds net": last(C(cb, "cftc.btc.", "lev_money_positions_long", "lev_money_positions_short")), "CFTC BTC asset managers net": last(C(cb, "cftc.btc.", "asset_mgr_positions_long", "asset_mgr_positions_short")),
     "CFTC gold funds net": last(C(cg, "cftc.gold.", "m_money_positions_long_all", "m_money_positions_short_all")), "GLD ounces change": lg(at(S(g, "spdr.gld.ounces"))).diff()}
Y = {"liquidations Kraken": lg(1 + tot(S("k_liquidation-volume", k + "liquidations"))), "buy minus sell Kraken": (lambda p, q: (p - q) / (p + q))(tot(S("k_cvd", k + "taker_buy")), tot(S("k_cvd", k + "taker_sell"))),
     "accounts long Kraken": avg(S("k_long-short-info", k + "accounts_long_pct")), "book depth 1% Kraken": lg(avg(S(kb, k + "bid_1pct_btc") + S(kb, k + "ask_1pct_btc"))),
     "book tilt 1% Kraken": lg(avg(S(kb, k + "bid_1pct_btc")) / avg(S(kb, k + "ask_1pct_btc"))), "funding Hyperliquid": avg(S("funding_hyper", "hyperliquid.btc.funding")),
     "top traders long/short": lg(avg(S(m, b + "top_positions_ls")))}
p = pd.read_parquet(E8 + "t3/btc1m.parquet"); p = pd.Series(p.c.values, pd.to_datetime(p.t * 60, unit="s")); p = p[p.index < LAST + pd.Timedelta(days=1)]; h = p.resample("h").last().ffill(); gp = fr("y_GLD.csv")


def price_cols(lp, daily):
    r = W(lp.diff(), "sum"); v = lg(W(daily.diff(), "std")); d = pd.DataFrame({"r": r, "a": r.abs(), "v": v}); return pd.concat([d.shift(i).add_suffix(str(i)) for i in range(3)], axis=1)


PB, PG = price_cols(lg(h), lg(h)), price_cols(lg(gp), lg(gp))


def ns(x): o = pd.Series(np.nan, x.index); q = x.notna(); o[q] = norm.ppf((rankdata(x[q]) - .5) / q.sum()); return o


def surprise(x):
    d = pd.concat([x, x.shift(1), x.shift(2)], axis=1).dropna(); A = np.c_[np.ones(len(d)), d.iloc[:, 1:]]; return ns(d.iloc[:, 0] - A @ np.linalg.lstsq(A, d.iloc[:, 0], rcond=None)[0])


def r2(y, Z):
    A = np.c_[np.ones(len(y)), Z]; e = y - A @ np.linalg.lstsq(A, y, rcond=None)[0]; return 1 - (e @ e / (len(y) - A.shape[1])) / y.var(ddof=1)


def level_share(x, a):
    """Added after the first run, for information only: adjusted R2 of the LEVEL on Bitcoin's return over the past 4, 13 and 26 weeks and
    4-week volatility. Slow series agree by luck, so the luck line comes from sliding the series in time (95th percentile)."""
    w = lg(W(h, "last")); Z = pd.concat([w.diff(4), w.diff(13), w.diff(26), PB["v0"].rolling(4).mean()], axis=1); j = pd.concat([ns(x.loc[a:]), Z.loc[a:].apply(ns)], axis=1).dropna(); y, z = j.iloc[:, 0].values, j.iloc[:, 1:].values; n = len(y)
    return dict(level_share_past_btc=r2(y, z), level_luck_95=float(np.percentile([r2(np.roll(y, i), z) for i in range(13, n - 13)], 95)))


def study(series, a):
    D = pd.DataFrame({n: surprise(x[(x.index >= a) & (x.index <= LAST)].replace([np.inf, -np.inf], np.nan)) for n, x in series.items()}); full = D.dropna(); n, q = full.shape; M = np.corrcoef(full.values.T); out = {}
    for s in D:
        o = {}
        for lab, P in (("btc", PB), ("gold", PG)):
            j = pd.concat([D[s], P.apply(lambda c: ns(c.loc[a:]))], axis=1).dropna(); y, Z = j.iloc[:, 0].values, j.iloc[:, 1:].values; o[f"price_share_{lab}"] = r2(y, Z)
            if lab == "btc": o["luck_95"] = float(np.percentile([r2(RNG.permutation(y), Z) for _ in range(200)], 95)); o["n_weeks"] = len(j)
        o.update(level_share(series[s].replace([np.inf, -np.inf], np.nan).loc[:LAST], a))
        i = list(full).index(s); o["overlap_others"] = r2(full[s].values, full.drop(columns=s).values); z = np.abs(M[i]); z[i] = 0; o["closest"] = list(full)[int(z.argmax())]; o["closest_corr"] = float(M[i][z.argmax()])
        ps = max(o["price_share_btc"], o["price_share_gold"] if s in ("GLD ounces change", "CFTC gold funds net", "gold volatility GVZ") else -1); o["label"] = "price repeated" if ps >= .5 else "partly new" if ps >= .25 or o["overlap_others"] >= .5 else "mostly new"
        out[s] = {u: round(v, 3) if isinstance(v, float) else v for u, v in o.items()}
    ev = np.sort(np.linalg.eigvalsh(M))[::-1]; nul = np.array([np.sort(np.linalg.eigvalsh(np.corrcoef(np.array([RNG.permutation(c) for c in full.values.T]))))[::-1] for _ in range(500)]); cu = ev.cumsum() / q; above = ev > np.percentile(nul, 95, axis=0)
    # the same count after Bitcoin's own return and volatility are taken out
    j = pd.concat([full, PB.apply(lambda c: ns(c.loc[a:]))], axis=1).dropna(); A = np.c_[np.ones(len(j)), j.iloc[:, q:]]; E = j.iloc[:, :q].values; E = E - A @ np.linalg.lstsq(A, E, rcond=None)[0]; e2 = np.sort(np.linalg.eigvalsh(np.corrcoef(E.T)))[::-1]
    dim = dict(series=q, weeks=n, first=str(full.index[0].date()), last=str(full.index[-1].date()), shared_factors_above_luck=int(np.argmin(above)) if not above.all() else q, first_factor_share=ev[0] / q, needed_80pct=int((cu < .8).sum() + 1), needed_90pct=int((cu < .9).sum() + 1),
               effective_number=ev.sum() ** 2 / (ev ** 2).sum(), effective_number_if_unrelated=float(np.mean([x.sum() ** 2 / (x ** 2).sum() for x in nul])), effective_number_after_removing_btc=e2.sum() ** 2 / (e2 ** 2).sum(), eigenvalues=[round(float(x), 2) for x in ev])
    cp = pd.DataFrame(M, list(full), list(full)); L = [(x, y, round(float(cp.loc[x, y]), 2)) for i, x in enumerate(full) for y in list(full)[i + 1:]]; L.sort(key=lambda t: -abs(t[2]))
    return dict(dimensions={u: round(v, 3) if isinstance(v, float) else v for u, v in dim.items()}, series=out, strongest_pairs=L[:12])


# planted check: a pure copy of price must be called price, unrelated noise must be called new
r = PB["r0"]; T = {**{n: X[n] for n in list(X)[:6]}, "PLANT price copy": r + .02 * pd.Series(RNG.normal(size=len(r)), r.index), "PLANT noise": pd.Series(RNG.normal(size=len(r)), r.index)}
q = study(T, "2021-03-24")["series"]; plant = {n: q[n]["label"] for n in T if n.startswith("PLANT")}; assert plant == {"PLANT price copy": "price repeated", "PLANT noise": "mostly new"}, (plant, q)
R = dict(note="weekly surprises; no future return used; data to 24 June 2025", planted_check=plant, main_from_march_2021=study(X, "2021-03-24"), wide_from_june_2023=study({**X, **Y}, "2023-06-07"))
json.dump(R, open(OUT, "w"), indent=1)
for w in ("main_from_march_2021", "wide_from_june_2023"):
    print(w, {a: b for a, b in R[w]["dimensions"].items() if a != "eigenvalues"}); print(pd.DataFrame(R[w]["series"]).T.to_string()); print(R[w]["strongest_pairs"][:8])
