"""FG-1 BTC track (PREREG_FG1.md sections 2-3). Historical only; holdout never loaded.
Usage: python -I study_btc.py RAWDIR OUTDIR
RAWDIR = output of fetch_flow.py (Binance Vision 1d klines + Kraken futures analytics).
"""
import sys, os, glob, json, re
import numpy as np, pandas as pd
from scipy import stats
from sklearn.linear_model import Ridge
from sklearn.ensemble import GradientBoostingRegressor

RAW, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
END = pd.Timestamp("2025-06-30")
FIT0, EVAL0 = pd.Timestamp("2020-01-01"), pd.Timestamp("2023-01-01")
H = 7
STABLE = set("USDC BUSD TUSD USDP PAX DAI FDUSD EUR GBP AUD AEUR EURI USDS USDSB SUSD UST USTC FRAX PYUSD XUSD USD1 BKRW TRY BRL RUB".split())
FIAT_Q = "EUR GBP TRY BRL RUB AUD UAH ZAR NGN PLN JPY ARS MXN RON BIDR IDRT BKRW".split()
STAB_Q = "USDT BUSD USDC TUSD FDUSD DAI PAX USDP".split()
rng_seed = 7
NBOOT = 5000


def load(path):
    d = pd.read_csv(path)
    d["date"] = pd.to_datetime(d["open_ms"], unit="ms").dt.normalize()
    d = d.drop_duplicates("date").set_index("date").sort_index()
    assert d.index.max() <= END, path
    d = d[(d["volume"] > 0) & (d["close"] > 0)]
    d["buy_b"] = d["taker_buy_base"]; d["sell_b"] = (d["volume"] - d["taker_buy_base"]).clip(lower=0)
    d["buy_q"] = d["taker_buy_quote"]; d["sell_q"] = (d["quote_vol"] - d["taker_buy_quote"]).clip(lower=0)
    return d


def panel():
    files = sorted(glob.glob(os.path.join(RAW, "spot__*.csv")))
    btc_pairs, alts = {}, {}
    for f in files:
        s = os.path.basename(f)[6:-4]
        if s.startswith("BTC") and (s[3:] in FIAT_Q or s[3:] in STAB_Q):
            btc_pairs[s] = load(f)
        elif s.endswith("USDT") and s[:-4] not in STABLE and s != "BTCSTUSDT" and not re.search(r"(UP|DOWN|BULL|BEAR)USDT$", s):
            alts[s] = load(f)
    perp = load(os.path.join(RAW, "futures_um__BTCUSDT.csv"))
    return btc_pairs, alts, perp


def of_std(buy, sell, win=H, sd=90):
    """log(buy/sell) over a rolling `win`-day window, divided by its trailing `sd`-day std (paper eq. 2 style)."""
    b, s = buy.rolling(win).sum(), sell.rolling(win).sum()
    x = np.log(b / s)
    return x / x.rolling(sd, min_periods=60).std()


def features(btc_pairs, alts, perp):
    btc = btc_pairs["BTCUSDT"]
    idx = pd.date_range(btc.index.min(), END, freq="D")
    c = btc["close"].reindex(idx).ffill()
    F = pd.DataFrame(index=idx)
    lr = np.log(c)
    F["r1"], F["r7"], F["r30"] = lr.diff(1), lr.diff(7), lr.diff(30)
    F["vol30"] = lr.diff().rolling(30).std()
    F["tsmom"] = (F["r30"] > 0).astype(float)
    # single-market (M1)
    F["of_btcusdt"] = of_std(btc["buy_b"].reindex(idx).fillna(0), btc["sell_b"].reindex(idx).fillna(0))
    # world = all BTC pairs + perp; local = fiat pairs only
    def agg(names, extra=None):
        B = sum(btc_pairs[n]["buy_b"].reindex(idx).fillna(0) for n in names)
        S = sum(btc_pairs[n]["sell_b"].reindex(idx).fillna(0) for n in names)
        if extra is not None:
            B = B + extra["buy_b"].reindex(idx).fillna(0); S = S + extra["sell_b"].reindex(idx).fillna(0)
        return B, S
    F["of_world"] = of_std(*agg(list(btc_pairs), perp))
    loc = [n for n in btc_pairs if n[3:] in FIAT_Q]
    Bl, Sl = agg(loc)
    F["of_local"] = of_std(Bl.where(Bl > 0), Sl.where(Sl > 0))
    # market-wide, point-in-time top-50 universe by trailing 30-day quote volume, >= 60 days history
    qv = pd.DataFrame({s: d["quote_vol"] for s, d in alts.items()}).reindex(idx)
    cl = pd.DataFrame({s: d["close"] for s, d in alts.items()}).reindex(idx)
    bq = pd.DataFrame({s: d["buy_q"] for s, d in alts.items()}).reindex(idx)
    sq = pd.DataFrame({s: d["sell_q"] for s, d in alts.items()}).reindex(idx)
    hist = cl.notna().cumsum()
    qv30 = qv.rolling(30, min_periods=20).sum()
    elig = (hist >= 60) & cl.notna() & qv30.notna()
    rank = qv30.where(elig).rank(axis=1, ascending=False)
    uni = rank <= 50
    alive7 = cl.notna().rolling(7).sum() == 7
    b7, s7 = bq.fillna(0).rolling(7).sum(), sq.fillna(0).rolling(7).sum()
    u7 = uni & alive7
    of_alt_raw = np.log(b7.where(u7).sum(axis=1) / s7.where(u7).sum(axis=1))
    F["of_alt"] = of_alt_raw / of_alt_raw.rolling(90, min_periods=60).std()
    lcl = np.log(cl)
    r7a = lcl.diff(7).where(uni & alive7)
    F["breadth"] = (cl > cl.rolling(20).mean()).astype(float).where(uni).sum(axis=1) / uni.sum(axis=1).astype(float).replace(0, np.nan)
    F["disp"] = r7a.std(axis=1)
    F["rs"] = F["r7"] - r7a.median(axis=1)
    F["n_uni"] = uni.sum(axis=1)
    F["y7"] = lr.shift(-H) - lr
    F["y1"] = lr.shift(-1) - lr
    F["ret_next"] = c.shift(-1) / c - 1
    return F, dict(cl=cl, bq=bq, sq=sq, qv30=qv30, uni=uni)


BASE = ["r1", "r7", "r30", "vol30", "tsmom"]
FLOWS = ["of_btcusdt", "of_world", "of_local", "of_alt"]
MODELS = {
    "M0": BASE,
    "M1": BASE + ["of_btcusdt"],
    "M2": BASE + ["of_world", "of_local"],
    "M3": BASE + ["of_alt", "breadth", "disp", "rs"],
    "M4": BASE + ["of_world", "of_local", "of_alt", "breadth", "disp", "rs"],
    "M4G": BASE + ["of_world", "of_local", "of_alt", "breadth", "disp", "rs"],
}


def walk(F, cols, target="y7", h=H, gbm=False):
    """Quarterly expanding refit; flow features orthogonalised to r7 on the fit window; returns eval forecasts."""
    ev = F.index[(F.index >= EVAL0) & (F.index <= END - pd.Timedelta(days=h))]
    fc = pd.Series(np.nan, index=ev)
    for q0 in pd.date_range(EVAL0, END, freq="QS"):
        q1 = q0 + pd.DateOffset(months=3)
        tr = F[(F.index >= FIT0) & (F.index + pd.Timedelta(days=h + 1) <= q0)][cols + [target]].dropna()
        te_idx = ev[(ev >= q0) & (ev < q1)]
        if len(te_idx) == 0:
            continue
        te = F.loc[te_idx, cols].copy()
        X = tr[cols].copy()
        for f in [c for c in cols if c in FLOWS]:
            b = np.polyfit(X["r7"], X[f], 1)
            X[f] = X[f] - np.polyval(b, X["r7"]); te[f] = te[f] - np.polyval(b, te["r7"])
        mu, sd = X.mean(), X.std().replace(0, 1)
        Xs, Ts = (X - mu) / sd, ((te - mu) / sd).fillna(0)
        y = tr[target].values
        m = (GradientBoostingRegressor(n_estimators=200, max_depth=2, learning_rate=0.05, subsample=0.7, random_state=0)
             if gbm else Ridge(alpha=1.0))
        m.fit(Xs.values, y)
        fc[te_idx] = m.predict(Ts.values)
    return fc


def block_idx(n, rng, block=21):
    k = int(np.ceil(n / block))
    starts = rng.integers(0, n - block + 1, size=k)
    return np.concatenate([np.arange(s, s + block) for s in starts])[:n]


def boot(fn, n, block=21, nb=NBOOT, seed=rng_seed):
    rng = np.random.default_rng(seed)
    return np.array([fn(block_idx(n, rng, block)) for _ in range(nb)])


def corr(a, b):
    return float(np.corrcoef(a, b)[0, 1])


def sim(F, expo, cost_side=0.0009, delay=0):
    e = expo.shift(delay).fillna(0)
    r = F.loc[e.index, "ret_next"]
    net = e * r - cost_side * e.diff().abs().fillna(e.iloc[0])
    return net


def perf(net):
    w = (1 + net).cumprod()
    return dict(ann=float(net.mean() * 365 * 100), vol=float(net.std() * np.sqrt(365) * 100),
                sharpe=float(net.mean() / net.std() * np.sqrt(365)) if net.std() > 0 else 0.0,
                mdd=float((w / w.cummax() - 1).min() * 100), total=float((w.iloc[-1] - 1) * 100))


def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.zeros(m); run = 0
    for i, j in enumerate(o):
        run = max(run, min(1, (m - i) * ps[j])); adj[j] = run
    return adj.tolist()


def t1_cross_section(P, btc):
    """Paper reproduction: weekly cross-sectional IC of orthogonalised own order flow with next-week return."""
    cl, bq, sq, uni = P["cl"].copy(), P["bq"].copy(), P["sq"].copy(), P["uni"].copy()
    cl["BTCUSDT"], bq["BTCUSDT"], sq["BTCUSDT"] = btc["close"], btc["buy_q"], btc["sell_q"]
    uni["BTCUSDT"] = True
    # weeks Sat..Fri: label = Friday
    wk_close = cl.resample("W-FRI").last()
    full = cl.notna().resample("W-FRI").sum() == 7
    B, S = bq.resample("W-FRI").sum(min_count=7), sq.resample("W-FRI").sum(min_count=7)
    of = np.log(B / S).where(full)
    ofz = of / of.rolling(26, min_periods=13).std()
    ret = np.log(wk_close).diff().where(full)
    nxt = ret.shift(-1)
    U = uni.resample("W-FRI").last().reindex(ofz.index).fillna(False)
    rows = []
    for w in ofz.index:
        m = U.loc[w] & ofz.loc[w].notna() & ret.loc[w].notna() & nxt.loc[w].notna()
        if m.sum() < 20 or w + pd.Timedelta(days=7) > END:
            continue
        x, r0, y = ofz.loc[w][m], ret.loc[w][m], nxt.loc[w][m]
        b = np.polyfit(r0, x, 1); res = x - np.polyval(b, r0)
        ic = stats.spearmanr(res, y).statistic
        q = pd.qcut(res.rank(method="first"), 5, labels=False)
        top, bot = y[q == 4], y[q == 0]
        rows.append(dict(week=w, n=int(m.sum()), ic=ic, ls=float(np.expm1(top).mean() - np.expm1(bot).mean()),
                         lo=float(np.expm1(top).mean()), ew=float(np.expm1(y).mean()), top=set(top.index), bot=set(bot.index)))
    D = pd.DataFrame(rows).set_index("week")
    # turnover of quintile legs
    tt = [np.nan] + [1 - len(D["top"].iloc[i] & D["top"].iloc[i - 1]) / max(1, len(D["top"].iloc[i])) for i in range(1, len(D))]
    tb = [np.nan] + [1 - len(D["bot"].iloc[i] & D["bot"].iloc[i - 1]) / max(1, len(D["bot"].iloc[i])) for i in range(1, len(D))]
    D["to_top"], D["to_bot"] = tt, tb
    D = D.drop(columns=["top", "bot"])

    def summ(d):
        t = stats.ttest_1samp(d["ic"], 0, alternative="greater")
        c = 0.002 * 2  # per side, buy + sell of replaced names
        ls_net = d["ls"] - c * (d["to_top"].fillna(1) + d["to_bot"].fillna(1))
        lo_net = d["lo"] - c * d["to_top"].fillna(1)
        sh = lambda x: float(x.mean() / x.std() * np.sqrt(52))
        return dict(weeks=len(d), mean_ic=float(d["ic"].mean()), t=float(t.statistic), p=float(t.pvalue),
                    n_coins_median=float(d["n"].median()),
                    ls_gross_wk=float(d["ls"].mean() * 100), ls_net_wk=float(ls_net.mean() * 100), ls_sharpe_gross=sh(d["ls"]),
                    ls_sharpe_net=sh(ls_net), long_top_gross_wk=float(d["lo"].mean() * 100), long_top_net_wk=float(lo_net.mean() * 100),
                    eq_weight_wk=float(d["ew"].mean() * 100), turnover_top=float(d["to_top"].mean()))
    return dict(eval=summ(D[D.index >= EVAL0]), discovery_2020_22=summ(D[(D.index >= FIT0) & (D.index < EVAL0)]),
                paper_window_2018_22H1=summ(D[(D.index >= "2018-01-01") & (D.index <= "2022-06-30")]))


def main():
    btc_pairs, alts, perp = panel()
    F, P = features(btc_pairs, alts, perp)
    F.to_csv(os.path.join(OUT, "btc_features.csv.gz"))
    res = {"coverage": {"btc_pairs": {k: str(v.index.min().date()) for k, v in btc_pairs.items()},
                        "n_alt_symbols": len(alts), "uni_size_eval_median": float(F.loc[EVAL0:, "n_uni"].median())}}
    # T1
    res["T1"] = t1_cross_section(P, btc_pairs["BTCUSDT"])
    # T2-T5
    fc = {k: walk(F, cols, gbm=(k == "M4G")) for k, cols in MODELS.items()}
    ev = fc["M0"].dropna().index
    for k in fc: ev = ev.intersection(fc[k].dropna().index)
    y = F.loc[ev, "y7"].values
    fcv = {k: fc[k][ev].values for k in fc}
    res["n_eval_days"] = len(ev)
    res["corr"] = {k: corr(fcv[k], y) for k in fcv}
    res["hit"] = {k: float(np.mean(np.sign(fcv[k]) == np.sign(y))) for k in fcv}
    res["up_share"] = float(np.mean(y > 0))
    tests = {}
    for k in ["M1", "M2", "M3", "M4", "M4G"]:
        obs = res["corr"][k] - res["corr"]["M0"]
        bd = boot(lambda i: corr(fcv[k][i], y[i]) - corr(fcv["M0"][i], y[i]), len(y))
        tests[k] = dict(corr_gain=obs, p=float(np.mean(bd <= 0)), ci90=[float(np.percentile(bd, 5)), float(np.percentile(bd, 95))])
    prim = ["T1", "M2", "M3", "M4", "M4G"]
    ps = [res["T1"]["eval"]["p"]] + [tests[k]["p"] for k in prim[1:]]
    for k, a in zip(prim, holm(ps)):
        if k == "T1": res["T1"]["holm"] = a
        else: tests[k]["holm"] = a
    res["tests"] = tests
    # trading gate
    base = F.loc[ev, "tsmom"]
    nets = {"TSMOM": sim(F, base), "BH": sim(F, pd.Series(1.0, index=ev))}
    for k in fcv:
        nets["OV_" + k] = sim(F, 0.5 * base + 0.5 * (pd.Series(fcv[k], index=ev) > 0).astype(float))
    res["perf"] = {k: perf(v) for k, v in nets.items()}
    gate = {}
    for k in ["M1", "M2", "M3", "M4", "M4G"]:
        d = (nets["OV_" + k] - nets["OV_M0"]).values
        bd = boot(lambda i: d[i].mean(), len(d))
        d2 = (nets["OV_" + k] - nets["TSMOM"]).values
        bd2 = boot(lambda i: d2[i].mean(), len(d2))
        X = np.column_stack([np.ones(len(ev)), nets["TSMOM"].values, F.loc[ev, "ret_next"].values])
        beta = np.linalg.lstsq(X, nets["OV_" + k].values, rcond=None)[0]
        resid_alpha = beta[0] * 365 * 100
        dl = sim(F, 0.5 * base + 0.5 * (pd.Series(fcv[k], index=ev) > 0).astype(float), delay=1)
        on = base.values > 0
        gate[k] = dict(vs_OV_M0_ann=float(d.mean() * 365 * 100), p_vs_OV_M0=float(np.mean(bd <= 0)),
                       vs_TSMOM_ann=float(d2.mean() * 365 * 100), p_vs_TSMOM=float(np.mean(bd2 <= 0)),
                       mdd_diff_vs_OV_M0=res["perf"]["OV_" + k]["mdd"] - res["perf"]["OV_M0"]["mdd"],
                       alpha_on_tsmom_and_btc_ann=float(resid_alpha),
                       hit_on_tsmom_long_days=float(np.mean((fcv[k][on] > 0) == (y[on] > 0))),
                       delay1_ann=perf(dl)["ann"],
                       passes=bool(d.mean() > 0 and np.mean(bd <= 0) < 0.10 and
                                   res["perf"]["OV_" + k]["mdd"] - res["perf"]["OV_M0"]["mdd"] > -5))
    res["gate"] = gate
    for k in ["M2", "M3", "M4", "M4G"]:
        tests[k]["PASS"] = bool(tests[k]["holm"] < 0.05 and gate[k]["passes"])
    res["T1"]["PASS"] = bool(res["T1"]["holm"] < 0.05)
    # report-only: 1-day horizon (Makarov-Schoar), single features' partial IC, Kraken
    fc1 = {k: walk(F, MODELS[k], target="y1", h=1) for k in ["M0", "M1", "M2", "M4"]}
    e1 = fc1["M0"].dropna().index
    y1 = F.loc[e1, "y1"].values
    res["h1_report"] = {k: corr(fc1[k][e1].values, y1) for k in fc1}
    E = F.loc[ev]
    rM0 = y - np.polyval(np.polyfit(fcv["M0"], y, 1), fcv["M0"])
    res["single_feature_partial_ic"] = {}
    for f in ["of_btcusdt", "of_world", "of_local", "of_alt", "breadth", "disp", "rs"]:
        x = E[f].values; ok = ~np.isnan(x)
        xr = x[ok] - np.polyval(np.polyfit(fcv["M0"][ok], x[ok], 1), fcv["M0"][ok])
        res["single_feature_partial_ic"][f] = float(stats.spearmanr(xr, rM0[ok]).statistic)
    try:
        kj = json.load(open(os.path.join(RAW, "kraken__PF_XBTUSD__aggressor-differential.json")))["result"]
        kv = json.load(open(os.path.join(RAW, "kraken__PF_XBTUSD__trade-volume.json")))["result"]
        ks = pd.Series([float(v[0]) if isinstance(v, list) else float(v) for v in kj["data"]],
                       index=pd.to_datetime(kj["timestamp"], unit="s").normalize())
        vs = pd.Series([float(v[0]) if isinstance(v, list) else float(v) for v in kv["data"]],
                       index=pd.to_datetime(kv["timestamp"], unit="s").normalize())
        kf = (ks.rolling(7).sum() / vs.rolling(7).sum()).reindex(ev)
        kz = (kf - kf.rolling(90, min_periods=30).mean()) / kf.rolling(90, min_periods=30).std()
        ok = kz.notna().values
        xr = kz.values[ok] - np.polyval(np.polyfit(fcv["M0"][ok], kz.values[ok], 1), fcv["M0"][ok])
        res["kraken_report"] = dict(n=int(ok.sum()), partial_ic=float(stats.spearmanr(xr, rM0[ok]).statistic),
                                    corr_with_of_world=float(pd.Series(kz.values[ok]).corr(pd.Series(E["of_world"].values[ok]))))
    except Exception as e:
        res["kraken_report"] = {"error": str(e)}
    pd.DataFrame({k: fc[k] for k in fc}).to_csv(os.path.join(OUT, "btc_forecasts.csv"))
    json.dump(res, open(os.path.join(OUT, "fg1_btc_results.json"), "w"), indent=1, default=str)
    print(json.dumps({k: res[k] for k in ["n_eval_days", "corr", "tests", "gate", "T1", "h1_report",
                                          "single_feature_partial_ic", "kraken_report", "up_share"]}, indent=1, default=str))
    print(json.dumps(res["perf"], indent=0))


if __name__ == "__main__":
    main()
