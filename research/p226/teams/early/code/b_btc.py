"""Bitcoin clues that are not network data."""
from lib import *
import zipfile, glob
W = sys.argv[1:]; p = btc(); C = pd.read_parquet(f"{E_}/cm.parquet"); C = C[C.asset == "btc"].set_index("time").PriceUSD.dropna(); CMX = pd.read_parquet(f"{E_}/cm.parquet").pivot(index="time", columns="asset", values="PriceUSD")
def at16(c, ix):
    """Price at about 21:00 UTC on straight lines between daily closes (24:00 UTC)."""
    c = np.log(c.ffill()); return np.exp(.125 * c.shift(1) + .875 * c).reindex(ix)
def prem(f, c, fee, n=5, ch=0, end="2025-07-01"):
    a = Y(f).c[:end]; q = np.log(a / (at16(c, a.index) * np.exp(-fee * (a.index - a.index[0]).days / 365.25))); q = q.rolling(n).mean(); q = q - q.shift(ch) if ch else q; return daily(q.dropna(), 5)[:end]
def gbtc():
    z = lambda **k: -std(prem("GBTC", C, .02, end="2024-01-10", **k)); P, Q = {}, {}
    for f, c, e in (("ETHE", "eth", "2024-07-22"), ("ETCG", "etc", "2025-06-30"), ("LTCN", "ltc", "2025-06-30"), ("BCHG", "bch", "2025-06-30")): x = -std(prem(f, CMX[c], .025, end=e)); q = CMX[c].dropna(); P[f] = (x, ahead(q, 5)); Q[f] = resid(x, q, ahead(q, 5))
    full("GBTC-MOOD", z(), "btc", "size", 5, "2019-01-01", {"1 day": z(n=1), "21 days": z(n=21), "20-day change": z(ch=20)}, panel_=panel(P), extra=dict(panel_clean=panel(Q), panel_21d=panel({k: (v[0], ahead(CMX[dict(ETHE="eth", ETCG="etc", LTCN="ltc", BCHG="bch")[k]].dropna(), 21)) for k, v in P.items()})))
def al(s): a = pd.read_csv(f"{E_}/{s}.csv", index_col=0, parse_dates=True, na_values=".").iloc[:, 0].dropna(); return a[a.index < END]
def liq(w=13): a = al("WALCL"); r = al("RRPONTSYD").reindex(a.index, method="ffill", tolerance=7 * D).fillna(0); n = np.log(a - al("WDTGAL").reindex(a.index) - 1000 * r); x = (n - n.shift(w)).dropna(); x.index = x.index + D; return daily(x, 10)
def liquidity():
    z = lambda w=13: std(liq(w)); P = {}; Q = {}; pb = pd.concat([C[C.index < p.index[0]] / C[p.index[0]] * p.iloc[0], p])
    for m in "ESF NQF GCF SIF HGF CLF HOF NGF 6EF 6JF 6BF 6AF".split():
        c = fut(m)["2003":]; r = np.log(c).diff().clip(-.2, .2).fillna(0); q = np.exp(r.cumsum()); P[m] = (z().reindex(q.index), ahead(q, 63)); Q[m] = (z().reindex(q.index), ahead(q, 21))
    full("LIQUIDITY-BTC", z(), "btc", "size", 5, "2021-01-01", {f"{w} weeks": z(w) for w in (4, 8, 26, 52)}, px=None, panel_=panel(P, 182), extra=dict(link_13w=lk(z()["2012":], ahead(pb, 91), "2019-01-01", 182), panel_1m=panel(Q)))
def usdt():
    u = pd.read_parquet(f"{E_}/usdt.parquet")
    def x(a=5, bb=60, who=("TRY", "BRL")):
        O = {}
        for k in who: t = u[u.s == "USDT" + k].set_index("t").c; t = t[~t.index.duplicated()].asfreq("D"); f = Y(k + "X").c; q = np.log(t / f[f > 0].reindex(t.index, method="ffill", tolerance=5 * D)).clip(-.15, .15); O[k] = q.rolling(a, min_periods=a - 1).mean() - q.shift(a).rolling(bb, min_periods=bb // 2).mean()
        return std(daily(pd.DataFrame(O).mean(axis=1).dropna(), 2))
    full("LIRA-PREMIUM", x(), "btc", "size", 5, "2023-01-01", {"3/30": x(3, 30), "10/120": x(10, 120), "TRY": x(who=("TRY",)), "BRL": x(who=("BRL",)), "six currencies": x(who=("TRY", "BRL", "UAH", "ZAR", "ARS", "RUB"))})
def kl(kind):
    L = []
    for f in sorted(glob.glob(f"{RAW}/{kind}/*.zip")): zz = zipfile.ZipFile(f); a = pd.read_csv(zz.open(zz.namelist()[0]), header=None, dtype=str, usecols=[0, 4, 5, 9]); L.append(a[a[0].str.isdigit()].astype(float))
    a = pd.concat(L).set_axis(["t", "c", "v", "b"], axis=1); a.t = np.where(a.t > 1e14, a.t / 1000, a.t); a.index = pd.to_datetime(a.t, unit="ms") + pd.Timedelta(hours=1); a = a[a.index <= END]; return a[~a.index.duplicated()][["c", "v", "b"]].reindex(pd.date_range(a.index[0], END, freq="h"))
def stocks():
    c = np.log(kl("spot").c.ffill()); O = {}
    for s in ("MARA", "RIOT", "MSTR", "COIN"):
        a = b1(s); r = np.log(a.adj).diff(); u = (a.index + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None); q = pd.Series(c.reindex(u).values, a.index).diff(); r = r.where(r.index >= ("2020-09-01" if s == "MSTR" else "2017-12-01")); cv = r.rolling(250, min_periods=120).cov(q).shift(1) / q.rolling(250, min_periods=120).var().shift(1); e = r - cv * q; O[s] = e / e.rolling(250, min_periods=60).std().shift(1)
    m = pd.DataFrame(O).clip(-4, 4).mean(axis=1); x = lambda n: daily(m.rolling(n, min_periods=max(1, n - 1)).mean()["2018-06-01":].dropna(), 4); full("BTC-STOCKS", x(5) / x(5).expanding(60).std(), "btc", "size", 5, "2021-12-15", {f"{n} days": x(n) / x(n).expanding(60).std() for n in (1, 3, 10, 21)})
def dirh3():
    f = store("b_btc_funding_8h_v", "funding_rate_8h"); f = f[f.index.hour == 16] * 0 + f.rolling(21).mean()[f.index.hour == 16]; f.index = f.index.normalize(); o = store("b_btc_oi_1d", "open_interest_usd", False); o = np.log(o[o > 0]); o = o[~o.index.duplicated()].asfreq("D"); zz = lambda s, n=730: ((s - s.rolling(n, min_periods=250).mean()) / s.rolling(n, min_periods=250).std()).clip(-3, 3)
    x = lambda d=28, n=730: -pd.concat([zz(f.asfreq("D"), n), zz(o - o.shift(d), n)], axis=1).mean(axis=1).dropna(); z = x(); y = ahead(p, 1); l = np.log(p); mn = pd.concat([l.shift(-j) for j in range(1, 11)], axis=1).min(axis=1, skipna=False); crash = ((mn - l) < -1.5 * vol(l.diff()) * 10 ** .5).astype(float).where(mn.notna())
    full("DIR-H3", z, "btc", "size", 1, "2023-01-01", {"OI 14 days": x(14), "OI 56 days": x(56), "1-year norm": x(28, 365)}, extra=dict(crowding_and_crash=lk(-z, crash), link_10d=lk(z, ahead(p, 10)), crash_share=float(crash.reindex(z.index).mean())))
def stable():
    s = pd.read_csv(f"{E_}/stable.csv", index_col=0, parse_dates=True).v.asfreq("D").ffill(); x = lambda n=28: std((np.log(s) - np.log(s.shift(n))).shift(1).dropna()); full("BRK2-STABLE", x(), "btc", "size", 14, "2021-01-01", {f"{n} days": x(n) for n in (7, 14, 56, 91)})
def feats(): f = pd.read_csv(f"{OLD}/fg/out/btc_features.csv.gz", index_col=0, parse_dates=True); assert f.index.max() < END; return f
def disp():
    f = feats(); z = std(f.disp.dropna()); A = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["date", "adj", "m", "kind"]); A = A[A.kind == "share"].pivot(index="date", columns="m", values="adj"); A.index = pd.to_datetime(A.index); A = A[A.index < END]; r = np.log(A).diff(5).clip(-.6, .6); k = r.notna().sum(axis=1) > 40; ds = std(r.std(axis=1)[k], 252, 120); g = Y("GSPC").c; g = g[g.index >= "1985"]
    full("FG-DISP", z, "btc", "size", 7, "2023-01-01", {"not standardised by a year but 180 days": std(f.disp.dropna(), 180)}, extra=dict(shares_dispersion=lk(ds, ahead(g, 5), "2010-01-01"), shares_clean=lk(*resid(ds, g, ahead(g, 5)), "2010-01-01")))
def m4():
    from sklearn.linear_model import Ridge
    F = feats(); FL = ["of_btcusdt", "of_world", "of_local", "of_alt"]; base = ["r1", "r7", "r30", "vol30", "tsmom"]; full_ = base + ["of_world", "of_local", "of_alt", "breadth", "disp", "rs"]; F["of_local"] = F.of_local.fillna(0.)   # local pairs start Dec 2019
    def walk(cols, a=1.):
        O = pd.Series(np.nan, F.index)
        for q0 in pd.date_range("2020-01-01", END, freq="QS"):
            tr = F[(F.index >= "2018-01-01") & (F.index + 8 * D <= q0)][cols + ["y7"]].dropna(); te = F[(F.index >= q0) & (F.index < q0 + pd.DateOffset(months=3))][cols].copy(); X = tr[cols].copy()
            if not len(te): continue
            for f in [c for c in cols if c in FL]: bb = np.polyfit(X.r7, X[f], 1); X[f] -= np.polyval(bb, X.r7); te[f] -= np.polyval(bb, te.r7)
            mu, sd = X.mean(), X.std().replace(0, 1); O[te.index] = Ridge(alpha=a).fit(((X - mu) / sd).values, tr.y7.values).predict(((te - mu) / sd).fillna(0).values) / F.y7[tr.index].std() / .2
        return O.dropna()
    f, f0 = walk(full_), walk(base); y = ahead(p, 7); old = pd.read_csv(f"{OLD}/fg/out/btc_forecasts.csv", index_col=0, parse_dates=True).M4; print("link with the study's stored forecast", f.reindex(old.index).corr(old))
    full("FG-BTCFLOW", f.clip(-3, 3), "btc", "size", 7, "2023-01-01", {"price only": f0.clip(-3, 3), "stronger penalty": walk(full_, 300.).clip(-3, 3)}, extra=dict(price_only_link=lk(f0, y, "2023-01-01"), beyond_price=lk(f - f0, y, "2023-01-01"), link_with_stored=float(f.reindex(old.index).corr(old))))
def byak():
    s = kl("spot"); u = kl("um"); r = lambda x: x.rolling(24, min_periods=20).sum(); z90 = lambda q, n=90: std(q, n, 45); at0 = lambda x: x[x.index.hour == 0].set_axis(x.index[x.index.hour == 0].normalize() - D)
    e = pd.read_csv(f"{RAW}/exflow.csv"); e.index = pd.to_datetime(e.time.str[:10]) + D; e = e.iloc[:, 1:].astype(float); B = {"exchange inflow (-)": -z90(((e.FlowInExNtv - e.FlowOutExNtv).rolling(7).sum() / e.SplyExNtv).dropna())}
    c = pd.read_csv(f"{RAW}/cot_btc.csv"); c.index = pd.to_datetime(c.report_date_as_yyyy_mm_dd.str[:10]) + 3 * D; n = ((c.asset_mgr_positions_long - c.asset_mgr_positions_short) / c.open_interest_all).sort_index(); q = n - n.shift(4); bb = q.shift(1).rolling(13, min_periods=8); B["fund managers buying"] = daily(((q - bb.mean()) / bb.std()).clip(-3, 3).dropna(), 8)
    B["spot buying"] = z90(at0(r(s.b) / r(s.v)).dropna()); k = pd.read_csv(f"{RAW}/kraken.csv"); k = k[k.m == "liquidation-volume"]; L = pd.Series([float(json.loads(x)) if x[0] != '"' else float(x.strip('"')) for x in k.v], pd.to_datetime(k.t, unit="s") + pd.Timedelta(hours=1)).sort_index(); L = L[L.index <= END]; l24 = np.log(L.rolling("24h").sum() + 1); B["liquidations (-)"] = -z90(at0((l24 - l24.rolling("30D").mean()).iloc[720:]))
    fd = f"{RAW}/um_bookDepth.csv"
    if os.path.exists(fd): dp = pd.read_csv(fd, index_col=0, parse_dates=True); B["bid minus ask depth"] = z90(at0(((dp["n-5"] - dp.n5) / (dp["n-5"] + dp.n5))).dropna())
    X = pd.DataFrame(B)["2018-06-01":]; X = X[X.index < END]; z = X.mean(axis=1).where(X.notna().sum(axis=1) >= 2); z = z / z.std()
    # hourly liquidation bursts: after a burst (log volume over its 30-day usual by 2 sd) with a fall of 1.5 usual hourly moves or more, next 24 h
    l = np.log(s.c.ffill()); rh = l.diff(); sd = rh.rolling(720).std().shift(1); lq = np.log(L + 1).reindex(l.index); zq = (lq - lq.shift(1).rolling(720, min_periods=300).mean()) / lq.shift(1).rolling(720, min_periods=300).std(); ev = []; last = pd.Timestamp("2000")
    for t in l.index[(zq > 2) & (rh.abs() > 1.5 * sd)]:
        if t >= last and t + D <= END: ev.append((t, -np.sign(rh[t]) * (l[t + D] - l[t]), zq[t], np.sign(rh[t]))); last = t + D
    E = pd.DataFrame(ev, columns=["t", "y", "zq", "side"]); falls = E[E.side < 0]; T_ = lambda q: dict(n=len(q), mean_pct=100 * q.mean(), se=100 * q.std() / max(len(q), 1) ** .5, after_costs_pct=100 * (q.mean() - .002))
    full("BYAKUGAN", z.dropna(), "btc", "size", 1, "2022-01-01", {"without " + c: (lambda q: q / q.std())(X.drop(columns=c).mean(axis=1).where(X.drop(columns=c).notna().sum(axis=1) >= 1)) for c in X}, extra=dict(single_links={c: lk(X[c], ahead(p, 1)) for c in X}, link_5d=lk(z, ahead(p, 5)), hourly_bursts_reversed=dict(all=T_(E.y), after_falls=T_(falls.y), after_rises=T_(E[E.side > 0].y), poker=b.expected_value(E.y - .002)), depth_used=os.path.exists(fd)))
if __name__ == "__main__":
    for w in W: globals()[w]()
