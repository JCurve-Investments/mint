"""Frozen finalist on real clues. usage: real.py exam | plant | eras"""
from tour import *
from worlds3 import _ew
sys.path.append(os.path.join(HERE, "..", "..", "edge1", "inv3")); sys.path.append(os.path.join(HERE, ".."))
import data3 as d3, common as CM
D = pd.Timedelta(days=1); OLD = d3.POOL + ["GC", "BTC"]; GRID_ = pd.bdate_range("2000-01-03", "2025-06-27")
def rets(ms):
    b = real()["BTC"]; o = {}
    for m in ms: r = b if m == "BTC" else d3.daily(m).dropna(); s = np.exp(r.cumsum()); s = s.reindex(GRID_.union(s.index)).ffill(limit=6).reindex(GRID_); o[m] = np.log(s).diff()
    return pd.DataFrame(o)
def panel(ms):
    R = rets(ms); ok = R.notna(); T = len(GRID_) // 5 * 5; W_ = T // 5; r = np.clip(R.fillna(0.).values[:T].T, -.6, .6); fi = GRID_[4:T:5]; assert (fi.dayofweek == 4).all(); n = len(ms)
    first = [int(np.argmax(ok[m].values[:T])) for m in ms]; l = np.zeros((n, T)); s0 = np.array([(r[i, a:a + 60] ** 2).mean() for i, a in enumerate(first)]); v = _ew(r, .97, s0)
    for i, a in enumerate(first): v[i, :a + 60] = np.maximum(v[i, :a + 60], s0[i] ** .5)
    L = np.c_[np.zeros((n, 1)), np.cumsum(r, 1)]; e = 5 * np.arange(1, W_ + 1); f = lambda k: (L[:, e] - L[:, np.maximum(e - k, 0)]) / (v[:, e - 1] * k ** .5); vw = v[:, e - 1] * 5 ** .5; y = np.clip(np.c_[L[:, e[1:]] - L[:, e[:-1]], np.zeros((n, 1))] / vw, -5, 5); live = np.array([[e[w] > first[i] + 265 for w in range(W_)] for i in range(n)]); live &= np.array([ok[m].values[:T].reshape(W_, 5).any(1) for m in ms]); y = np.where(live, y, np.nan)
    G = {}; yh = lambda s: pd.read_csv(f"{RAW}/b1/{s}.csv", index_col=0, parse_dates=True).close.dropna()[:"2025-06-30"]; on = lambda s, lag=0: (lambda q: q.reindex(GRID_.union(q.index)).ffill(limit=8).reindex(GRID_))(s.set_axis(s.index + lag * D) if lag else s)
    ten = pd.read_csv(f"{RAW}/e1/inv1/DGS10.csv", index_col=0, parse_dates=True).iloc[:, 0]; ten = pd.to_numeric(ten, errors="coerce").dropna()[:"2025-06-30"]; pool = rets(["HG", "CL", "ES"]).fillna(0.).cumsum(); g = dict(vix=np.log(on(yh("VIX"))), yields=on(ten, 1) / 10, dollar=np.log(on(yh("DX-Y.NYB"))), copper=pool.HG, oil=pool.CL, shares=pool.ES); X = {}; own = dict(copper="HG", oil="CL", shares="ES")
    Rd = pd.DataFrame(r.T, GRID_[:T], ms)
    def beta(q): x = q.diff()[:T]; x5, r5 = x.rolling(5).sum(), Rd.rolling(5).sum(); return r5.rolling(252, min_periods=150).corr(x5)
    for k, q in g.items():
        dq = q.diff(); mo = (q.diff(21) / (dq.ewm(halflife=60, min_periods=60).std() * 21 ** .5)); B_ = beta(q); x = B_.mul(mo[:T], axis=0) * 2
        if k in own and own[k] in ms: x[own[k]] = 0.
        X[k] = x
    z = lambda x, a=156, b=52: (x - x.rolling(a, min_periods=b).mean()) / x.rolling(a, min_periods=b).std(); lv = (g["vix"] - g["vix"].rolling(252, min_periods=200).mean()) / g["vix"].rolling(252, min_periods=200).std(); X["vix_level"] = beta(g["vix"]).mul(lv[:T], axis=0) * 2; X = {k: x.iloc[4::5].values.T for k, x in X.items()}; X["last_week"] = f(5)
    c = pd.read_parquet(f"{RAW}/e1/inv3/cot3.parquet"); num = lambda q: pd.to_numeric(q, errors="coerce"); c["t"] = pd.to_datetime(c.report_date_as_yyyy_mm_dd); c = c[c.t < END]; c["oi"] = np.log(num(c.open_interest_all).where(lambda x: x > 0)); c["tr"] = np.log(num(c.traders_tot_all).where(lambda x: x > 0)); c["cn"] = num(c.conc_net_le_4_tdr_short_all) - num(c.conc_net_le_4_tdr_long_all)
    h = pd.read_parquet(f"{RAW}/e1/inv1/cot.parquet"); h["t"] = pd.to_datetime(h.report_date_as_yyyy_mm_dd); h = h[h.t < END]; h["m"] = h.m.str.replace("F$", "", regex=True); h["net"] = (num(h.noncomm_positions_long_all) - num(h.noncomm_positions_short_all)) / num(h.open_interest_all)
    pv = lambda a, k: a.pivot_table(index="t", columns="m", values=k).reindex(columns=ms).resample("W-TUE").last().ffill(limit=2); pub = lambda x: x.set_axis(x.index + 6 * D).reindex(fi, method="ffill", tolerance=9 * D).values.T
    oi = pv(c, "oi").rolling(4, min_periods=2).mean(); tr = pv(c, "tr").rolling(4, min_periods=2).mean(); X["open_interest"] = pub(z(oi - oi.shift(52))); X["traders"] = pub(z(tr - tr.shift(52))); X["sellers"] = pub(z(pv(c, "cn"))); X["speculators"] = pub(z(pv(h, "net")))
    N = {k: np.zeros((n, W_)) for k in ("funding", "addresses", "mvrv")}
    if "BTC" in ms:
        i = ms.index("BTC")
        fu = pd.read_parquet(f"{RAW}/t3/funding.parquet"); fu = fu[fu.s == "BTCUSDT"]; fu = pd.Series(fu.f.values, pd.to_datetime(fu.t.values, unit="s")).sort_index(); fu = fu[fu.index < END]; assert len(fu) > 3000; fu = fu.rolling("7D").mean(); wk = lambda s: s.reindex(fi + pd.Timedelta(hours=21), method="ffill", tolerance=5 * D).set_axis(fi); N["funding"][i] = z(wk(fu), 104, 40).fillna(0).values
        a = pd.read_csv(f"{RAW}/e1/inv1/cm.csv"); a = a[a.asset == "btc"].set_index(pd.to_datetime(a[a.asset == "btc"].time.str[:10])); a.index += 1.5 * D; ad = np.log(a.AdrActCnt.rolling(28).mean()); N["addresses"][i] = z(wk(ad - ad.shift(182))).fillna(0).values; N["mvrv"][i] = z(wk(np.log(a.CapMVRVCur)), 208, 104).fillna(0).values
    X |= N; names = list(X); X = np.stack([np.clip(np.nan_to_num(np.asarray(X[k], float)), -3, 3) for k in names]); rx = np.c_[r[:, 1:], np.zeros((n, 1))]                      # fills one day later
    cost = np.array([.001 if m == "BTC" else .0005 if m == "GC" else .0004 for m in ms]); return dict(X=X, clues=names, C=np.nan_to_num(np.stack([f(21), f(63), f(252)])), y=y, live=live, yv=np.zeros_like(y), v=v[:, e - 1], r=rx, r0=r, norm=np.nanmean(v, 1), cost=cost, U=np.random.default_rng(3900001).random((4, n, T)), weeks=fi, ms=ms)
def account(d, f, K_, i=None, late=0, mult=1., bet=None):
    """Weekly results of trend rule and trend rule + clone, markets i."""
    lv = d["live"]; c = core(d["C"]) * lv; o = positions(np.where(lv, f, 0.), d["v"], d["cost"], K_) if bet is None else bet * lv; r = np.expm1(d["r"]); s = np.repeat(d["v"], 5, 1); s = np.c_[s[:, :1], s[:, :-1]]; u = unit(d); sh = lambda x: np.c_[np.zeros((len(x), 1 + late)), x[:, :-1 - late]]; ex = lambda w: K.execute(sh(w * u), r, s, d["norm"], d["cost"] * mult, *d["U"], True)[0]; return ex(c), ex(c + o), o
from clones3 import core, positions, unit
import clones3 as K
def summary(d, f, K_, i, a, tag):
    k = d["weeks"] >= a; lv = d["live"][i].any(0); k &= np.r_[lv[1:], False] | lv; base, tot, o = account(d, f, K_); S = lambda x: x[i][:, k].sum(0); mean = np.array([o[j][k & d["live"][j]].mean() if (k & d["live"][j]).any() else 0. for j in range(len(o))])[:, None] * np.ones_like(o); tw = account(d, f, K_, bet=mean)[1]; b, t = S(base), S(tot); G = CM.gain(b, t, 52, 13); out = dict(test=tag, weeks=int(k.sum()), gain=G["gain"], se=G["se"], p=G["p"], range90=G["range90"], against_twin=CM.gain(S(tw), t, 52, 13)["gain"], twin_se=CM.gain(S(tw), t, 52, 13)["se"], sharpe=[CM.sharpe(b, 52), CM.sharpe(t, 52)], risk_pct=100 * b.std() * 52 ** .5, bet_size=float(np.abs(o[i][:, k]).mean()), fall=[CM.drawdown(b), CM.drawdown(t)], power={str(x): CM.power(x, G["se"]) for x in (.5, 1, 2, 3, 5, 10)}, years_for_1pt=CM.years_needed(1, G["se"], k.sum() / 52)); yr = d["weeks"][k].year; g = {int(q): float((t * b.std() / t.std() - b)[yr == q].sum()) for q in np.unique(yr)}; w = max(g, key=g.get); out["without_best_year"] = [w, CM.gain(b[yr != w], t[yr != w], 52, 13, B=500)["gain"]]
    for nm, kw in dict(week_late=dict(late=1), double_cost=dict(mult=2.)).items(): x = account(d, f, K_, **kw); out[nm] = CM.gain(S(x[0]), S(x[1]), 52, 13, B=500)["gain"]
    return out
if __name__ == "__main__":
    F = json.load(open(f"{HERE}/out/frozen1.json"))["bayes"]; START_ = 60
    if sys.argv[1] == "exam":
        d = panel(OLD); B, f, _ = K.run("bayes", d, F["setting"], START_); n = panel(d3.NEW); nf = np.einsum("jw,jiw->iw", B, n["X"]); al = np.arange(len(OLD)); R = [summary(d, f, F["K"], al, "2013", "H1 21 markets"), summary(n, nf, F["K"], np.arange(len(d3.NEW)), "2013", "H2 22 new markets"), summary(d, f, F["K"], [OLD.index("GC")], "2013", "H3 gold"), summary(d, f, F["K"], [OLD.index("BTC")], "2016", "H4 Bitcoin")]; h = CM.holm({r["test"]: r["p"] for r in R}); k = d["weeks"] >= "2013"
        nb = K.run("naive", d, [2.], START_); xn = {}; 
        for nm, dd, ff, i, a in (("H1", d, nb[1], al, "2013"), ("H2", n, np.einsum("jw,jiw->iw", nb[0], n["X"]), np.arange(22), "2013")): xn[nm] = {q: v for q, v in summary(dd, ff, 5., i, a, nm).items() if q in ("gain", "se")}
        w = lambda x, y: float(np.nanmean((x * np.nan_to_num(y))[:, k])); lk = {c: [float(np.corrcoef(d["X"][j][:, k][d["live"][:, k]], d["y"][:, k][d["live"][:, k]])[0, 1]) if c not in ("funding", "addresses", "mvrv") else float(np.corrcoef(d["X"][j][-1, k], np.nan_to_num(d["y"][-1, k]))[0, 1]), float((np.abs(B[j][k]) > .01).mean()), float(B[j][k].mean())] for j, c in enumerate(d["clues"])}
        q = np.nansum(d["y"][:, k] * np.where(d["live"][:, k], 1, 0), 0); Y = np.where(d["live"], d["y"], np.nan)[:, k][:-1]; co = np.corrcoef(np.nan_to_num(Y)); neff = len(co) ** 2 / (co ** 2).sum(); CM.save(HERE, "real", dict(tests=R, holm=h, naive_not_counted=xn, clue_link_usedshare_meanweight=lk, independent_markets=neff))
