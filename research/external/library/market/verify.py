"""Second-source checks. usage: python3 verify.py <history folder> <out.json>. Prints counts and gaps only, no prices."""
import glob, io, json, os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loaders as L, numpy as np, pandas as pd
H_, OUT = sys.argv[1:3]; E8 = "/tmp/e8/raw/"; R = {}; T = pd.Timedelta
rd = lambda n: pd.read_parquet(f"{H_}/{n}.parquet")
S = lambda d, s: d[d.series_id == s].set_index("event_time").value.sort_index()


def cmp(name, a, b, tol, rel=True, how="", nmax=None):
    j = pd.concat([a.rename("a"), b.rename("b")], axis=1, join="inner").dropna()
    if nmax and len(j) > nmax: j = j.iloc[np.linspace(0, len(j) - 1, nmax).astype(int)]
    e = (j.a / j.b - 1).abs() if rel else (j.a - j.b).abs(); R[name] = dict(n=len(j), mismatch=int((e > tol).sum()), tol=tol, worst=float(e.max()) if len(j) else None, corr=float(j.a.corr(j.b)), how=how)
    print(name, R[name], flush=True)


def part(n, f):
    try: f()
    except Exception as e: R[n] = {"failed": repr(e)[:200]}; print(n, "FAILED", repr(e)[:200], flush=True)


def fund():
    # Rebuild Binance funding from the premium index archive: time-weighted 8-hour premium plus the fixed clamp.
    p = []
    for m in ("2023-03", "2024-03", "2025-02"):
        t, _ = L.bzip(f"data/futures/um/monthly/premiumIndexKlines/BTCUSDT/1m/BTCUSDT-1m-{m}.zip"); t.columns = ["t", "o", "h", "l", "c"] + list(t.columns[5:]); t["t"] = L.ms(t.t); g = t.t.dt.floor("8h")
        w = ((t.t - g).dt.total_seconds() / 60 + 1); pr = (t.c.astype(float) * w).groupby(g).sum() / w.groupby(g).sum(); p.append(pr + (1e-4 - pr).clip(-5e-4, 5e-4))
    b = rd("funding_binance"); cmp("funding_binance_vs_premium_index", S(b, "binance.btcusdt.funding"), pd.concat(p), 2e-5, False, "rate rebuilt from Binance 1-minute premium index")
    m = pd.read_parquet(E8 + "mind/funding.parquet"); m = m[(m.s == "BTCUSDT") & (m.t < 1751328000)]; m = pd.Series(m.f.values, pd.to_datetime(m.t, unit="s", utc=True).dt.round("s") - T("8h")); m = m[~m.index.duplicated()]
    cmp("funding_binance_vs_mint_copy", S(b, "binance.btcusdt.funding"), m, 1e-9, False, "MINT's own earlier download of the same archive")
    d = rd("funding_deribit"); one = S(d, "deribit.btc.funding"); s8 = one.rolling(8).sum(); e8 = S(d, "deribit.btc8h.funding"); e8.index = e8.index + T("7h")
    cmp("funding_deribit_8h_vs_sum_1h", e8, s8, 2e-5, False, "8-hour figure against the sum of eight 1-hour figures")
    k, bi, hy = S(rd("funding_kucoin"), "kucoin.xbtusdtm.funding"), S(b, "binance.btcusdt.funding"), S(rd("funding_hyper"), "hyperliquid.btc.funding")
    x = json.loads(L.get("https://api.hyperliquid.xyz/info", dict(type="fundingHistory", coin="BTC", startTime=1710000000000, endTime=1711728000000))); x = pd.DataFrame(x); pr = x.premium.astype(float)
    cmp("funding_hyperliquid_vs_premium", x.fundingRate.astype(float), (pr + (1e-4 - pr).clip(-5e-4, 5e-4)) / 8, 1e-8, False, "rate rebuilt from its own premium")
    k8 = k.copy(); k8.index = k8.index.floor("8h") if hasattr(k8.index, "floor") else k8.index; cmp("funding_kucoin_vs_binance", S(rd("funding_kucoin"), "kucoin.xbtusdtm.funding").resample("D").mean(), bi.resample("D").mean(), 1e-4, False, "different exchanges, so only closeness of daily averages")
    cmp("funding_hyperliquid_vs_binance", hy["2023-08":].resample("D").sum() / 3, bi.resample("D").mean(), 1e-4, False, "different exchanges, daily averages")


def mets():
    m = rd("metrics"); oi = S(m, "binance.btcusdt.oi"); tk = S(m, "binance.btcusdt.taker_ratio"); K = []; bad = []; dup = uns = n = 0
    for d in pd.date_range("2020-10-05", "2025-06-20", periods=30).normalize():
        t, _ = L.bzip(f"data/futures/um/daily/klines/BTCUSDT/5m/BTCUSDT-5m-{d:%Y-%m-%d}.zip"); t = t.iloc[:, :12]; t.columns = list("tohlcv") + ["ct", "qv", "n", "tb", "tq", "x"]; t = t.astype(float); K.append(pd.DataFrame(dict(r=(t.tb / (t.v - t.tb)).values, c=t.c.values), L.ms(t.t)))
        a, _ = L.bzip(f"data/futures/um/daily/metrics/BTCUSDT/BTCUSDT-metrics-{d:%Y-%m-%d}.zip"); n += 1; dup += a.duplicated().any(); uns += not a.create_time.is_monotonic_increasing
    K = pd.concat(K); cmp("metrics_taker_vs_5m_bars", tk, K.r, .02, True, "taker ratio rebuilt from Binance 5-minute bars, 30 days")
    ls = L.listing("data/futures/um/daily/metrics/BTCUSDT/"); R["metrics_30_files"] = dict(files=n, with_repeated_rows=int(dup), out_of_time_order=int(uns)); print(R["metrics_30_files"])
    o = pd.read_csv(E8 + "um_metrics.csv"); mint = pd.Series(o.oi.values, pd.to_datetime(o.t, utc=True) - T("5min")); mint = mint[~mint.index.duplicated()]; mint = mint[mint.index.hour != 23]; oi = oi[oi > 0]   # MINT's label is the end of a 6-hour block
    cmp("metrics_oi_vs_mint_copy", oi, mint, 1e-6, True, "MINT's 6-hour open interest (the 24:00 block left out), which takes the last row in file order")
    j = pd.concat([oi.rename("a"), mint.rename("b")], axis=1, join="inner").dropna(); z = (j.a / j.b - 1).abs() > 1e-6; R["metrics_oi_vs_mint_copy"]["mismatch_by_year"] = z.groupby(z.index.year).sum().astype(int).to_dict(); print(R["metrics_oi_vs_mint_copy"]["mismatch_by_year"], j[z].pipe(lambda q: (q.a / q.b - 1).abs().median()))
    tot = m.drop_duplicates(["series_id", "event_time"]).query("series_id=='binance.btcusdt.oi'").groupby(lambda i: 0).size().iloc[0]; e = pd.date_range("2020-09-01", "2025-06-28 23:50", freq="5min", tz="UTC"); R["metrics_holes"] = dict(expected=len(e), missing=int((~e.isin(oi.index)).sum())); print(R["metrics_holes"])


def cots():
    c = rd("cot_btc"); a = S(c, "cftc.btc.open_interest_all"); q = L.cot("133741", "6dca-aqww", ["open_interest_all"], "leg"); cmp("cot_btc_two_reports", a, S(q, "cftc.leg.open_interest_all"), 1e-9, True, "financial report against the separate legacy report")
    g = rd("cot_gold"); q = L.cot("088691", "6dca-aqww", ["open_interest_all"], "leg"); cmp("cot_gold_two_reports", S(g, "cftc.gold.open_interest_all"), S(q, "cftc.leg.open_interest_all"), 1e-9, True, "disaggregated against legacy")
    m = pd.read_csv(E8 + "cot_btc.csv"); cmp("cot_btc_vs_mint_copy", a, pd.Series(m.open_interest_all.astype(float).values, pd.to_datetime(m.report_date_as_yyyy_mm_dd, utc=True)), 1e-9, True, "MINT's earlier download")
    x = c[(c.series_id == "cftc.btc.open_interest_all") & (c.stamp_quality == "exact")]; rule = pd.to_datetime([L.cot_rule(e) for e in x.event_time], utc=True); lag = (x.release_time_utc.values - rule.tz_localize(None).values) / np.timedelta64(1, "h")
    late = [f"{e:%Y-%m-%d}" for e, l in zip(x.event_time, lag) if abs(l) > 1]; R["cot_release_rule"] = dict(n=len(x), off_by_more_than_1h=len(late), which=late, published_before_rule=int((lag < -1).sum())); print(R["cot_release_rule"])


def gold():
    import openpyxl
    u = "https://api.spdrgoldshares.com/api/v1/historical-archive?product=gld&exchange=NYSE&lang=en"; w = openpyxl.load_workbook(io.BytesIO(L.get(u)), read_only=True); r = list(next(s for s in w if "Archive" in s.title).iter_rows(values_only=True)); d = pd.DataFrame(r[1:], columns=r[0]); d = d[d.Date.notna()]
    d.index = pd.to_datetime(d.Date, format="%d-%b-%Y", utc=True); d = d[d.index < "2025-07-01"]; y = pd.read_csv(E8 + "y_GLD.csv"); y = y[y.t < "2025-07-01"]; y = pd.Series(y.close.values, pd.to_datetime(y.t, utc=True)); f = lambda c: pd.to_numeric(d[c], errors="coerce")
    cmp("gld_close_vs_yahoo", f("Closing Price"), y, .002, True, "issuer closing price against Yahoo")
    cmp("gld_ounces_vs_price", f("Total Net Asset Value in the Trust") / f("Total Ounces of Gold in the Trust") * f("Ounces of Gold per Share"), y, .03, True, "value per share implied by ounces against Yahoo close (different time of day)")
    R["gld_non_numeric_days"] = int(f("Total Ounces of Gold in the Trust").isna().sum()); print(R["gld_non_numeric_days"])


def vols():
    v = S(rd("dvol"), "deribit.dvol_btc"); o = []; ds = pd.date_range("2023-07-01", "2025-06-20", periods=30).normalize()
    for d in ds:
        t, _ = L.bzip(f"data/option/daily/BVOLIndex/BTCBVOLUSDT/BTCBVOLUSDT-BVOLIndex-{d:%Y-%m-%d}.zip")
        if t is not None: t["t"] = L.ms(t.calc_time); o.append(t.groupby(t.t.dt.floor("h")).index_value.last())
    cmp("dvol_vs_binance_bvol", v, pd.concat(o).astype(float), .10, True, "Deribit against Binance volatility index, 30 days hourly: two exchanges, same idea")
    a = pd.read_csv(E8 + "btc_atm_iv_1d.csv"); d0 = v.resample("D").first(); cmp("dvol_vs_mint_1day_iv", d0, pd.Series(a.atm_iv_1d_ann.values * 100, pd.to_datetime(a.date, utc=True)), .25, True, "30-day index against MINT's 1-day option volatility: different maturity")
    for s, f in (("VIXCLS", "y_VIX"), ("GVZCLS", "y_GVZ")):
        q = pd.read_csv(io.BytesIO(L.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&coed=2025-06-30", headers={"User-Agent": "curl/8"})), na_values="."); y = pd.read_csv(E8 + f + ".csv")
        cmp(f"{s}_vs_yahoo", pd.Series(q[s].values, pd.to_datetime(q.observation_date, utc=True)), pd.Series(y.close.values, pd.to_datetime(y.t, utc=True)), .005, True, "FRED against Yahoo")


def kr():
    q = L.kraken("orderbook", "2024-03-01", "2024-03-02", 60); b = S(q, "kraken.pf_xbtusd.bid_1pct_btc"); R["kraken_minute_rows"] = dict(expected=1440, got=int((b.index < "2024-03-02").sum())); print(R["kraken_minute_rows"])
    k, z = rd("k_orderbook"), rd("depth_sample"); bi = S(z, "binance.btcusdt.depth_bid_1pct"); K = pd.concat([S(L.kraken("orderbook", d, d + T("1D"), 3600), "kraken.pf_xbtusd.bid_1pct_btc") for d in sorted(set(bi.index.floor("D")))]); K = K[~K.index.duplicated()]
    cmp("kraken_book_vs_binance_book", np.log(K), np.log(bi), 10, False, "two exchanges, only co-movement of the hourly 1% bid depth")
    l = S(rd("k_liquidation-volume"), "kraken.pf_xbtusd.liquidations"); a = pd.read_csv(E8 + "kraken.csv"); a = a[a.m == "liquidation-volume"]; a["v"] = pd.to_numeric(a.v.astype(str).str.strip('"'), errors="coerce"); a = a.dropna().assign(t=lambda q: pd.to_datetime(q.t, unit="s", utc=True)).groupby(lambda i: 0).apply(lambda q: q.set_index("t").v.resample("D").sum()).iloc[0]
    cmp("kraken_liquidations_vs_mint_copy", l, a, .001 + 1e-6, True, "daily total against the sum of MINT's hourly copy")
    r = json.loads(L.get("https://futures.kraken.com/api/charts/v1/trade/PF_XBTUSD/1h?from=1709251200&to=1709596800"))["candles"]; c = pd.Series({pd.Timestamp(x["time"], unit="ms", tz="UTC"): float(x["volume"]) for x in r}); q = L.kraken("cvd", "2024-03-01", "2024-03-05", 3600)
    cmp("kraken_buy_plus_sell_vs_candles", S(q, "kraken.pf_xbtusd.taker_buy") + S(q, "kraken.pf_xbtusd.taker_sell"), c, .02, True, "buyers plus sellers against total volume in Kraken's candles")
    n = 0; r0 = 0
    for d in ("2023-08-01", "2024-03-12", "2024-08-05"):
        t, _ = L.bzip(f"data/futures/cm/daily/liquidationSnapshot/BTCUSD_PERP/BTCUSD_PERP-liquidationSnapshot-{d}.zip"); n += len(t); r0 += int(t.duplicated().sum())
    R["binance_liquidation_files"] = dict(rows=n, exact_copies=r0); print(R["binance_liquidation_files"])


def onchain():
    c = rd("chain"); x = pd.read_csv(E8 + "exflow.csv"); t = pd.to_datetime(x.time.str[:10], utc=True)
    for m in ("FlowInExNtv", "FlowOutExNtv", "SplyExNtv"): cmp(f"{m}_vs_mint_copy", S(c, f"coinmetrics.btc.{m}"), pd.Series(x[m].values, t), 1e-6, True, "same source, MINT's download one or two days earlier: any gap is a revision")
    f = S(c, "coinmetrics.btc.SplyExNtv").diff(); g = S(c, "coinmetrics.btc.FlowInExNtv") - S(c, "coinmetrics.btc.FlowOutExNtv"); cmp("exchange_supply_change_vs_net_flow", f, g, 100, False, "inside the source: change in coins held against in minus out")
    v = c.assign(v=c.vintage)[c.series_id == "coinmetrics.btc.FlowInExNtv"]; R["flow_vintages_by_event_year"] = {str(k): sorted(q.v.unique())[:2] + sorted(q.v.unique())[-1:] for k, q in v.groupby(v.event_time.dt.year)}; print(R["flow_vintages_by_event_year"])
    e = c[c.series_id == "coinmetrics.btc.AdrActCnt"]; h = (e.release_time_utc - e.event_time).dt.total_seconds() / 3600 - 24; ok = e.stamp_quality == "exact"; R["chain_lag_hours"] = dict(n=int(ok.sum()), median=float(h[ok].median()), p95=float(h[ok].quantile(.95)), without_stamp=int((~ok).sum())); print(R["chain_lag_hours"])
    u = "https://stablecoins.llama.fi/stablecoincharts/all?stablecoin=1"; d = pd.DataFrame([(x["date"], x["totalCirculating"].get("peggedUSD")) for x in L.js(u)], columns=["t", "v"]); d = pd.Series(d.v.astype(float).values, pd.to_datetime(d.t.astype(int), unit="s", utc=True)); d = d[(d.index >= "2020-01-01") & (d.index < "2025-07-01")]
    q = L.chain("2020-01-01", "2025-06-29", ("SplyCur",), "usdt"); cmp("usdt_defillama_vs_coinmetrics", d, S(q, "coinmetrics.usdt.SplyCur"), .03, True, "largest coin, two sources")


def mins():
    ev = ["2024-03-12T12:30Z", "2024-09-18T18:00Z", "2025-01-15T13:30Z", "2025-06-11T12:30Z"]; a = L.minutes(ev, "spot", "BTCUSDT", 30, 60); c = {}
    for e in map(L.pit.ts, ev):
        r = json.loads(L.get(f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=60&start={(e - T('30min')).isoformat()}&end={(e + T('60min')).isoformat()}".replace("+00:00", "Z"))); c.update({pd.Timestamp(x[0], unit="s", tz="UTC"): x[4] for x in r})
    cmp("btc_minutes_vs_coinbase", S(a, "binance.spot.btcusdt.close_1m"), pd.Series(c), .002, True, "Binance spot against Coinbase, four release times")
    j = pd.concat([S(a, "binance.spot.btcusdt.close_1m").rename("a"), pd.Series(c).rename("b")], axis=1).sort_index(); j = j[j.a.notna()]; g = np.log(j).diff(); g = g[g.index.to_series().diff() == T("1min")]; k = {i: float(g.a.corr(g.b.shift(i))) for i in (-1, 0, 1)}; R["btc_minutes_vs_coinbase"]["corr_of_1min_moves_by_shift"] = k; print(k)
    ev = ["2025-06-11T12:30Z", "2025-06-18T18:00Z", "2025-06-06T12:30Z"]; p = L.minutes(ev, "spot", "PAXGUSDT", 30, 60); q = {}
    for e in map(L.pit.ts, ev):
        r = json.loads(L.get(f"https://api.exchange.coinbase.com/products/PAXG-USD/candles?granularity=60&start={(e - T('30min')).isoformat()}&end={(e + T('60min')).isoformat()}".replace("+00:00", "Z"))); q.update({pd.Timestamp(x[0], unit="s", tz="UTC"): x[4] for x in r})
    cmp("gold_token_minutes_vs_coinbase", S(p, "binance.spot.paxgusdt.close_1m"), pd.Series(q), .003, True, "Binance PAXG against Coinbase PAXG, minutes with trades")
    r = json.loads(L.get("https://history.deribit.com/api/v2/public/get_last_trades_by_currency_and_time?currency=BTC&kind=option&start_timestamp=1741773600000&end_timestamp=1741777200000&count=50&sorting=asc&include_old=true"))["result"]["trades"]
    i = pd.Series({x["trade_id"]: x["index_price"] for x in r}); f = L.minutes(["2025-03-12T10:30Z"], "um", "BTCUSDT", 30, 60); f = S(f, "binance.um.btcusdt.close_1m"); w = pd.Series({x["trade_id"]: f.get(pd.Timestamp(x["timestamp"], unit="ms", tz="UTC").floor("min")) for x in r})
    cmp("deribit_option_trades_index_vs_binance", i, w, .005, True, "index price printed on option trades against Binance futures minute")


for n, f in dict(fund=fund, mets=mets, cots=cots, gold=gold, vols=vols, kr=kr, onchain=onchain, mins=mins).items():
    if len(sys.argv) < 4 or n in sys.argv[3:]: part(n, f)
if len(sys.argv) > 3 and os.path.exists(OUT): R = {**json.load(open(OUT)), **R}
json.dump(R, open(OUT, "w"), indent=1, default=str)
