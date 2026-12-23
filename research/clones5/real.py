"""CLONE-5 exam on real markets. usage: real.py news|combined|vol|dips|speed. Prices end 30 June 2025."""
import sys, os, json, re, numpy as np, pandas as pd
HERE_ = HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "confidence")]
import clones as K
from base4 import *
import partb, partd
HERE_OUT = os.path.join(HERE_, "out"); K5 = f"{RAW}/k5"
def out(n, o): json.dump(o, open(f"{HERE_OUT}/real_{n}.json", "w"), indent=1, default=lambda v: round(float(v), 5)); print(n, json.dumps(o, default=lambda v: round(float(v), 3)))
def y5(s):
    r = json.load(open(f"{K5}/y_{s}.json"))["chart"]["result"][0]; q = r["indicators"]["quote"][0]; ix = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize(); a = pd.DataFrame(dict(open=q["open"], close=q["close"], adj=r["indicators"].get("adjclose", [{}])[0].get("adjclose") or q["close"], volume=q["volume"]), ix); a = a[(a.close > 0)].dropna(subset=["close"]); a = a[~a.index.duplicated()]; assert a.index.max() < END; return a
COINS = dict(ETH=r"\b(ethereum|eth|ether)\b", XRP=r"\b(xrp|ripple)\b", SOL=r"\b(solana|sol)\b", BNB=r"\b(bnb|binance coin)\b", ADA=r"\b(cardano|ada)\b", DOGE=r"\b(dogecoin|doge)\b", LTC=r"\b(litecoin|ltc)\b", LINK=r"\b(chainlink|link)\b")
def coin(s): a = pd.read_parquet(f"{RAW}/allcoins/coins.parquet"); a = a[a.s == s + "USDT"].set_index("date").sort_index(); a = a[~a.index.duplicated()]; assert a.index.max() < END; return a.rename(columns=dict(c="close", qv="volume"))
def tones():
    f = f"{K5}/tone_coins.parquet"
    if os.path.exists(f): return pd.read_parquet(f)
    H = heads()[0]; H = H[(H.t < "2024-01-01")]; d = (H.t + pd.Timedelta(hours=2)).dt.normalize(); good, bad = H.title.str.contains(GOOD), H.title.str.contains(BAD); b = np.where(good & ~bad, 1., np.where(bad, -1., 0.)); O = {}; n = {}
    for c, p in COINS.items(): m = H.title.str.contains(p, flags=re.I); g = pd.DataFrame(dict(d=d[m], b=b[m])).groupby("d").b.agg(["sum", "count"]).asfreq("D").fillna(0); O[c] = (g["sum"].ewm(halflife=2).mean() / (g["count"].ewm(halflife=2).mean() + .5)); n[c] = int(m.sum())
    o = pd.DataFrame(O)["2019-11-03":"2023-12-31"]; o.to_parquet(f); print("titles", n); return o
def regimes(c, volume=None, on=None):
    """Descriptions of each day, some known only afterwards: for reading results, not for trading."""
    r = c.pct_change().fillna(0); v = r.rolling(60).std(); m = np.log(c).diff(60) / (v * 60 ** .5); q = v.rank(pct=True); b = (r < -3.5 * v.shift(1)); R = {"rising": m > .7, "falling": m < -.7, "sideways": m.abs() <= .7, "crash (10 days from a big fall)": b.rolling(10, min_periods=1).max() > 0, "calm": q < 1 / 3, "wild": q > 2 / 3}
    e = set(partb.releases().normalize()); R["US announcement days"] = pd.Series([x in e for x in c.index], c.index)
    if volume is not None: R["thin trading"] = volume < volume.rolling(90, min_periods=30).quantile(.2)
    if on is not None: s = (on != on.shift()).cumsum(); L = on.groupby(s).transform("size"); R["false breakouts (trend lasting under 10 days)"] = (on > 0) & (L < 10)
    return pd.DataFrame(R).fillna(False)
def judge(M, name, info=None):
    """M: {market: (benchmark, clone, regimes)} daily series. Clone scaled to the benchmark's risk in each market, then averaged."""
    D_, B, Cc, g, reg = {}, {}, {}, {}, {}
    for m, (b, c, R) in M.items():
        k = b.std() / c.std() if c.std() > 0 else 1.; ppy = len(b) / ((b.index[-1] - b.index[0]).days / 365.25); D_[m] = c * k - b; B[m] = b; Cc[m] = c * k; g[m] = [100 * ppy * D_[m].mean(), b.mean() / b.std() * ppy ** .5, c.mean() / c.std() * ppy ** .5]
        for q in R: x = D_[m][R[q].reindex(b.index).fillna(False).astype(bool)]; reg.setdefault(q, []).append((x.sum(), len(x), ppy))
    d = pd.DataFrame(D_); d = d.reindex(pd.date_range(d.index[0], d.index[-1])); d = (d.mean(axis=1) * d.notna().sum(axis=1) / d.notna().sum(axis=1).rolling(7, min_periods=1).max()).fillna(0); h = len(d) // 2; b = pd.DataFrame(B).mean(axis=1).fillna(0); c = pd.DataFrame(Cc).mean(axis=1).fillna(0); f = lambda x: 100 * float(F.maxdd(x.values[None])[0])
    out(name, dict(start=str(d.index[0])[:10], end=str(d.index[-1])[:10], gain_per_year=36525 * d.mean(), **{k: v for k, v in meanboot(d).items() if k in ("se", "p")}, halves=[36525 * d[:h].mean(), 36525 * d[h:].mean()], worst_fall=[f(b), f(c)], markets_better=f"{sum(v[0] > 0 for v in g.values())}/{len(g)}", by_market={k: [round(float(x), 2) for x in v] for k, v in g.items()}, gain_per_year_by_regime={q: [round(100 * sum(a for a, _, _ in v) / max(sum(n for _, n, _ in v), 1) * np.mean([p for *_, p in v]), 2), int(sum(n for _, n, _ in v))] for q, v in reg.items()}, **(info or {}))); return d
def setup(c, crypto):
    r = np.nan_to_num(c.pct_change().values)[None]; A_ = 365 if crypto else 252
    if crypto: on = K.trend(r)
    else: on = (c.rolling(50).mean() > c.rolling(200).mean()).values.astype(float)[None]
    size = np.nan_to_num(np.minimum((.4 if crypto else .15) / (K.vol(r) * A_ ** .5 + 1e-9), 1.)); return r, on, size, (.001 if crypto else .0005), .03 / A_
def twin(r, on, size, m, cost, carry): return K.twin(r, on, np.nan_to_num(size), m.astype(float), .85, cost, carry)[0]
def run(r, on, size, m, cost, carry): return K.book(r, on, np.nan_to_num(size), m.astype(float), .85, cost, carry)[0][0]
def news():
    T = tones(); M, Mo, Tw = {}, {}, {}
    for s in COINS:
        a = coin(s); c = a.close; r, on, size, k, ca = setup(c, True); x = T[s].reindex(c.index).ffill(limit=3); ok = x.notna().values; X = np.nan_to_num(x.values)[None, None]; W = slice("2020-11-03", "2023-12-31"); b = pd.Series(run(r, on, size, np.ones_like(r), k, ca), c.index); reg = regimes(c, a.volume, pd.Series(on[0], c.index)); i = np.flatnonzero(ok)[0]
        for nm, S in (("N0", Mo), ("N9", M)): m = np.ones_like(r); m[:, i:] = K.news(nm, r[:, i:], X[:, :, i:], on[:, i:], size[:, i:]); y = pd.Series(run(r, on, size, m, k, ca), c.index); S[s] = (b[W], y[W], reg[W]); Tw[s] = (pd.Series(twin(r, on, size, m, k, ca), c.index)[W], y[W], reg[W])
    judge(Mo, "news_original"); judge(M, "news"); judge(Tw, "news_against_twin")
MK = dict(OIL="CLF", SILVER="SIF", COPPER="HGF", GAS="NGF", PLATINUM="PLF", CORN="ZCF")
def fut(s): a = y5(s); return a[a.close > 1]
def news2():
    """The news exam as first registered: broad news tone, other markets."""
    M, Tw = {}, {}
    for s, p in dict(OIL="CLF", SILVER="SIF", COPPER="HGF", NATGAS="NGF", STOCKS="IWM", EURO="EURUSDX").items():
        if not os.path.exists(f"{K5}/g_{s}.json"): print("no tone yet", s); continue
        q = json.load(open(f"{K5}/g_{s}.json"))["rows"]; x = pd.Series({pd.Timestamp(a): float(b) for a, b in q}).asfreq("D").ffill(limit=3).rolling(3).mean(); a = y5(p); c = (a.adj if p == "IWM" else a.close); r, on, size, k, ca = setup(c, False); X = np.nan_to_num(x.shift(1).reindex(c.index).values)[None, None]; i = c.index.searchsorted(pd.Timestamp("2017-01-10")); m = np.ones_like(r); m[:, i:] = K.news("N9", r[:, i:], X[:, :, i:], on[:, i:], size[:, i:]); W = slice("2018-01-01", "2025-06-14"); reg = regimes(c, None, pd.Series(on[0], c.index)); y = pd.Series(run(r, on, size, m, k, ca), c.index)
        M[s] = (pd.Series(run(r, on, size, np.ones_like(r), k, ca), c.index)[W], y[W], reg[W]); Tw[s] = (pd.Series(twin(r, on, size, m, k, ca), c.index)[W], y[W], reg[W])
    R = {}
    for s, c, cr in (("BITCOIN", partd.T.btcdays()["2016-01-01":], True), ("GOLD", yh("GLD").adj, False)):
        q = json.load(open(f"{RAW}/c1/g_{'btc' if cr else 'gold'}_timelinetone.json"))["rows"]; x = pd.Series({pd.Timestamp(a): float(b) for a, b in q}).asfreq("D").ffill(limit=3).rolling(3).mean(); r, on, size, k, ca = setup(c, cr); X = np.nan_to_num(x.shift(1).reindex(c.index).values)[None, None]; i = c.index.searchsorted(pd.Timestamp("2017-01-10")); m = np.ones_like(r); m[:, i:] = K.news("N9", r[:, i:], X[:, :, i:], on[:, i:], size[:, i:]); W = slice("2018-01-01", "2025-06-14"); R[s] = (pd.Series(run(r, on, size, np.ones_like(r), k, ca), c.index)[W], pd.Series(run(r, on, size, m, k, ca), c.index)[W], regimes(c, None, pd.Series(on[0], c.index)))
    judge(R, "news_reused_btc_gold"); 
    if not M: return
    judge(M, "news_other_markets"); judge(Tw, "news_other_markets_against_twin")
def combined():
    T = tones(); vix = np.log(yh("VIX").close).diff(5); usd = np.log(yh("DX-Y.NYB").close).diff(20); M, Mo, Tw = {}, {}, {}
    for s in list(COINS) + list(MK):
        cr = s in COINS; a = coin(s) if cr else fut(MK[s]); c = a.close; r, on, size, k, ca = setup(c, cr); v = K.vol(r); L = lambda q: q.reindex(c.index, method="ffill", tolerance=7 * D).shift(1 if cr else 0).values; X = [K.past_ret(r, 7)[0] / (v[0] + 1e-9), K.past_ret(r, 90)[0] / (v[0] + 1e-9), np.log(v[0] + 1e-9) - pd.Series(np.log(v[0] + 1e-9)).rolling(60, min_periods=20).mean().values, L(vix), L(usd)] + ([T[s].reindex(c.index).values] if cr else []); X = np.nan_to_num(np.stack(X))[None]; W = slice("2019-08-01" if cr else "2004-01-01", None); b = pd.Series(run(r, on, size, np.ones_like(r), k, ca), c.index); reg = regimes(c, a.volume, pd.Series(on[0], c.index))
        for nm, S in (("C0", Mo), ("C5", M)): mm = K.combined(nm, r, X, on, size); y = pd.Series(run(r, on, size, mm, k, ca), c.index); W2 = slice(max(c.index[0] + 500 * D, pd.Timestamp(W.start)), None); S[s] = (b[W2], y[W2], reg[W2]); Tw[s] = (pd.Series(twin(r, on, size, mm, k, ca), c.index)[W2], y[W2], reg[W2])
    judge(Mo, "combined_original"); judge(M, "combined"); judge(Tw, "combined_against_twin"); judge({k: v for k, v in M.items() if k in COINS}, "combined_coins"); judge({k: v for k, v in M.items() if k in MK}, "combined_commodities")
def volatility():
    M, S = {}, {}
    for s, p, i in (("OIL", "CLF", "OVX"), ("NASDAQ", "QQQ", "VXN"), ("GOLD (reused)", "GLD", "GVZ")):
        c = yh("GLD").adj if p == "GLD" else fut(p).adj; r, on, size, k, ca = setup(c, False); iv = (y5(i).close / 100 / 252 ** .5).reindex(c.index).ffill(limit=5).values[None]; g = np.sqrt(365 / 252)
        f = lambda n: run(r, on, np.nan_to_num(K.volsize(n, r * 1., iv, on, .15 * K.A / 252 ** .5)), np.ones_like(r), k, ca); W = slice(c.index[np.flatnonzero(np.isfinite(iv[0]))[0]], None); w = max(W.start, c.index[0] + 300 * D); b = pd.Series(f("V0"), c.index)[w:]; reg = regimes(c, None, pd.Series(on[0], c.index))
        for nm in ("V5", "V1", "V8"): S.setdefault(nm, {})[s] = (b, pd.Series(f(nm), c.index)[w:], reg)
    for nm in ("V1", "V8", "V5"): judge({k: v for k, v in S[nm].items() if "reused" not in k}, "vol" if nm == "V5" else f"vol_{nm}")
    judge({k: v for k, v in S["V5"].items() if "reused" in k}, "vol_gold_reused"); Q = {}
    for s, p, cr in [(s, None, True) for s in COINS] + [(s, p, False) for s, p in (("SILVER", "SIF"), ("COPPER", "HGF"), ("GAS", "NGF"), ("PLATINUM", "PLF"), ("CORN", "ZCF"), ("SMALL SHARES", "IWM"), ("EMERGING", "EEM"))]:
        a = coin(s) if cr else fut(p); c = a.close if cr else a.adj; r, on, size, k, ca = setup(c, cr); nan = np.full_like(r, np.nan); f = lambda n: run(r, on, np.nan_to_num(K.volsize(n, r, nan, on, .4 if cr else .15 * K.A / 252 ** .5)), np.ones_like(r), k, ca); w = c.index[0] + 300 * D; Q[s] = (pd.Series(f("V0"), c.index)[w:], pd.Series(f("V8"), c.index)[w:], regimes(c, None, pd.Series(on[0], c.index)))
    judge(Q, "vol_V8_other_markets")
FUNDS = "EWZ EWC EWP EWQ EWL EWD EWS EWM EWY EWT EWW EWI EWN EWO EWK XLE XLU XLV XLP XLY XLI XLB IYR SMH IBB".split()
def dips():
    O = {}; G = {}
    for nm in (0, 9, 6, 3, 1, 5, 7, 8):
        L, reg = {}, {}
        for s in FUNDS:
            a = y5(s).dropna(); a = a[a.open > 0]["1999-01-01":]; c = a.adj; o = a.open * c / a.close; r = np.nan_to_num(c.pct_change().values)[None]; on_ = np.nan_to_num((o / c.shift(1) - 1).values)[None]; se = (c / o - 1).values[None]; tb = float(partd.T.TB.mean()) * 365 / 252; L[s] = pd.Series(K.dipbook(r, on_, se, nm, .0003, tb)[0][0], c.index)
            if nm == 9: reg[s] = regimes(c, a.volume)
        x = pd.DataFrame(L)["2001-01-01":].reindex(pd.date_range("2001-01-01", END - D)); m = x.mean(axis=1).fillna(0); h = len(m) // 2; sp = yh("SPY").adj.pct_change().reindex(m.index).fillna(0); f = lambda y: y.mean() / y.std() * ann; al = partd.alpha(m, sp)
        O[f"D{nm}"] = dict(per_year=36525 * m.mean(), sharpe=f(m), p=meanboot(m)["p"], halves=[f(m[:h]), f(m[h:])], since_2018=f(m["2018-01-01":]), funds_positive=f"{int((x.mean() > 0).sum())}/25", worst_fall=100 * float(F.maxdd(m.values[None])[0]), beyond_shares={k: al[k] for k in ("share_beta", "per_year", "p")})
        if nm == 9: O["D9"]["per_year_by_regime"] = {q: round(25200 * float(np.nanmean(np.concatenate([L[s][reg[s][q].reindex(L[s].index).fillna(False)]["2001-01-01":].values for s in FUNDS]))), 2) for q in next(iter(reg.values()))}
    out("dips", O)
def speed():
    d = pd.read_parquet(f"{T3}/btc1m.parquet"); t = d.t.values; ix = np.arange(t[0], t[-1] + 1); l = np.log(pd.Series(d.c.values, t).reindex(ix).ffill()).values; r15 = np.full(len(l), np.nan); r15[15:] = l[15:] - l[:-15]; q = pd.Series(r15[::15] ** 2); sd = np.repeat(np.sqrt(q.rolling(672, min_periods=300).mean().shift(1)).values, 15)[:len(l)]; sd = np.r_[sd, np.full(len(l) - len(sd), np.nan)]; H, C_, _ = heads(); H = H[(H.t < "2024-01-01") & H.title.str.contains(BT)]; hm = np.sort((H.t.values.astype("datetime64[s]").astype(np.int64) // 60)); strong = H[H.title.str.contains(GOOD) | H.title.str.contains(BAD)]; hs = np.sort((strong.t.values.astype("datetime64[s]").astype(np.int64) // 60)); a0 = int(pd.Timestamp("2019-11-03").value // 60e9); a1 = int(pd.Timestamp("2023-12-31").value // 60e9); Ev = []; last = -10 ** 9
    cs = [(int(pd.Timestamp(a).value // 60e9), int(pd.Timestamp(b).value // 60e9)) for a, b in C_]
    for i in np.flatnonzero((np.abs(r15) > np.maximum(5 * sd, .003))):
        if ix[i] - last < 240 or not a0 <= ix[i] < a1 - 300 or not any(a + 60 <= ix[i] <= b for a, b in cs): continue
        last = ix[i]; u = lambda h: np.searchsorted(h, ix[i] + 5, "right") - np.searchsorted(h, ix[i] - 30); Ev.append((i, np.sign(r15[i]), u(hm), u(hs), np.searchsorted(hm, ix[i] - 30) - np.searchsorted(hm, ix[i] - 1470)))
    E = pd.DataFrame(Ev, columns=["i", "side", "n", "strong", "day"]); E["news"] = E.strong > 0; E["busy"] = E.n > 1.5 * (E.day / 48 * 35 / 30 + .5); O = dict(jumps=len(E), with_news=int(E.news.sum()), more_headlines_than_usual=int(E.busy.sum())); yr = pd.to_datetime(ix[E.i.values], unit="m").year
    def res(x): x = np.asarray(x); return dict(n=len(x), mean_pct=x.mean(), se=x.std() / max(len(x), 1) ** .5, p=float(st.norm.sf(x.mean() / (x.std() / len(x) ** .5 + 1e-12))))
    for late in (0, 1, 5, 15, 30, 60, 137):
        i = E.i.values + late; mv = 100 * (l[i + 240] - l[i]) * E.side.values; O[f"late {late} min"] = {"follow all (S0)": res(mv - .1), "follow with news (S1)": res(mv[E.news] - .1), "fade without news (S2)": res(-mv[~E.news] - .1), "fade, no more headlines than usual": res(-mv[~E.busy] - .1), "halve after a jump down (S3)": res((.5 * mv - .05)[E.side < 0])}
    i = E.i.values + 5; mv = -100 * (l[i + 240] - l[i]) * E.side.values - .1; use = ~E.news.values; got = []; seen = []
    for k in np.flatnonzero(use): s = np.array(seen); got.append(mv[k] if len(s) >= 20 and s.mean() / (s.std() / len(s) ** .5) > 1.64 else np.nan); seen.append(mv[k])
    g = np.array(got); O["S6 (fade only once its record is good), 5 min late"] = dict(trades=int(np.isfinite(g).sum()), **(res(g[np.isfinite(g)]) if np.isfinite(g).sum() > 2 else {})); out("speed", O)
if __name__ == "__main__": dict(news=news, news2=news2, combined=combined, vol=volatility, dips=dips, speed=speed)[sys.argv[1]]()
