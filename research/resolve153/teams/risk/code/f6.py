"""Second round (amendments 2, 3, 5). usage: f6.py poker split gldi bundle"""
from common import *
import f5 as A5
def poker():
    z_ = lambda s, n=90: ((s - s.shift(1).rolling(n, min_periods=60).mean()) / s.shift(1).rolling(n, min_periods=60).std()).clip(-3, 3); K = coins(900); Z, X, Y, R5, RR = {}, {}, {}, {}, {}
    def score(f, ix): q = pd.read_csv(f, index_col=1, parse_dates=True); q = q[q.index < END]; lo = np.log(q.oi.where(q.oi > 0)); return pd.concat([-z_(np.log(q.taker.where(q.taker > 0))).rename("taker"), -z_(lo - lo.shift(5)).rename("oi")], axis=1).reindex(ix)
    for g in sorted(glob.glob(f"{RAW}/early/metrics/*.csv")):
        s = os.path.basename(g)[:-4]
        if s != "BTC" and s + "USDT" not in K: continue
        d = K[s + "USDT"] if s != "BTC" else coin("BTC"); q = score(g, d.index); sd = np.sqrt(ewma(d)); Z[s] = q; X[s] = q.mean(axis=1, skipna=False); Y[s] = d.r.rolling(5).sum().shift(-5) / (sd * 5 ** .5); R5[s] = d.r.rolling(5).sum() / (sd * 5 ** .5); RR[s] = np.expm1(d.r)
    cs = [s for s in X if s != "BTC"]; P = lambda U, V, ks=cs, L=30: (lambda e: [round(e["gain"], 4), round(e["se"], 4), round(e["p"], 4)])(mean_se(pd.DataFrame({m: (lambda a: (a.x.rank(pct=True) - .5) * (a.y.rank(pct=True) - .5) * 12)(pd.DataFrame(dict(x=U[m], y=V[m])).dropna()) for m in ks}).mean(axis=1).dropna(), L)); O = {}
    O["link, coins"] = P(X, Y); O["one day later"] = P({m: X[m].shift(1) for m in X}, Y); O["taker share alone"] = P({m: Z[m].taker for m in Z}, Y); O["open interest alone"] = P({m: Z[m].oi for m in Z}, Y); O["past 5-day return, minus"] = P({m: -R5[m] for m in X}, Y)
    def resid(x, y): a = pd.DataFrame(dict(x=x, r=y)).dropna().rank(pct=True); b1 = a.x.cov(a.r) / a.r.var(); return a.x - b1 * a.r
    O["after removing the past return"] = P({m: resid(X[m], R5[m]) for m in X}, Y); XX, YY = pd.DataFrame({m: X[m] for m in cs}), pd.DataFrame({m: Y[m] for m in cs}); mx, my = XX.mean(axis=1), YY.mean(axis=1).where(YY.notna().sum(axis=1) > 5); O["common part"] = {k: v for k, v in b.link(mx, my, L=30).items()}; O["between coins"] = P({m: X[m] - mx for m in cs}, {m: Y[m] - my for m in cs}); O["Bitcoin itself"] = b.link(X["BTC"], Y["BTC"].reindex(X["BTC"].index), L=30); O["halves"] = [P({m: X[m][a:z] for m in X}, Y) for a, z in (("2021", "2023-06"), ("2023-07", "2025"))]
    bk = lambda ks, c, late=0, U=X: [pd.concat([res.book(U[m].dropna().asfreq("D"), RR[m].reindex(pd.date_range(X[m].first_valid_index() - 60 * D, END - D)), c, 5, late)[i] for m in ks], axis=1).mean(axis=1) for i in range(3)]
    for nm, ks, c in (("coins", cs, .0015), ("Bitcoin", ["BTC"], .001)):
        g, n, n2 = (cal_(s) for s in bk(ks, c)); l = cal_(bk(ks, c, 1)[1]); r = res.judge(g, n, n2, late=l); acc = r.pop("account"); acc.to_frame("r").to_parquet(f"{R_}/acc_POKER_{nm}.parquet"); O["book " + nm] = {k: r[k] for k in ("window", "eq_pp", "se", "lo", "hi", "gross_pp", "x2cost_pp", "late_pp", "link_with_mint", "own", "worst_fall_new", "worst_fall_mint", "by_year", "by_market", "without_best_year_pp", "days", "sharpe_mint", "sharpe_new", "kept_best_months", "chance_of_seeing", "capital_share")}; q = n.abs() > 0; O["book " + nm]["halves_sr"] = [b.sharpe(n[q][:"2023-06"]), b.sharpe(n[q]["2023-07":])]
    # breakout book: long only for 5 days after a 10-day high, size = 1 + score/1 clipped 0..2, against the same book at size 1
    N, B1 = [], []
    for m in cs + ["BTC"]:
        r = RR[m]; l = np.log1p(r).cumsum(); hi = l > l.shift(1).rolling(10).max(); on = hi.rolling(5, min_periods=1).max(); s = X[m].where(hi).ffill(limit=4); v = np.sqrt((r ** 2).ewm(halflife=20, min_periods=20).mean()); c = .0015 if m != "BTC" else .001; f = lambda w: (lambda h: h * r - h.diff().abs().fillna(0) * c)(((.1 / 365 ** .5 / v).clip(upper=1.5) * w * on).where(X[m].notna(), 0).shift(1).fillna(0)); a = f((1 + s).clip(0, 2).fillna(1)); e = f(s * 0 + 1); (N, B1)[0].append(a.rename(m)); B1.append(e.rename(m))
    for nm, k in (("coins", slice(0, -1)), ("Bitcoin", slice(-1, None))):
        a, e = (pd.concat(q[k], axis=1).mean(axis=1)["2022-03":] for q in (N, B1)); e2 = e * a.std() / e.std(); w = mean_se(a - e2, 60); O["breakouts, sized by score against size 1, " + nm] = dict(sr_new=b.sharpe(a), sr_old=b.sharpe(e), gain_sr=365 ** .5 * w["gain"] / a.std(), se=365 ** .5 * w["se"] / a.std(), p=w["p"]); 
        if nm == "coins": x = cal_(a - e2); r = res.judge(x, x, x); acc = r.pop("account"); acc.to_frame("r").to_parquet(f"{R_}/acc_POKER-TRUE.parquet"); O["breakout tilt beside MINT"] = {k_: r[k_] for k_ in ("eq_pp", "se", "lo", "hi", "own", "window")}
    sv("poker2", O)
def cal_(s): s = s[s.abs().cumsum() > 0]; return s.reindex(pd.date_range(s.index[0], "2025-06-30")).fillna(0)
def split():
    K = coins(1000); g = {m: k for k, v in A5.G_.items() for m in v.split()}; S = {m: A5.sleeve(K[m] if m in K else mkt(m), .0015 if m in K else .0004) for m in g}; ks = list(S); N, T, T1, X = {}, {}, {}, {}
    for i, x in enumerate(ks):
        for y in ks[i + 1:]:
            if g[x] == g[y]: continue
            j = S[x].index.intersection(S[y].index); a, c = S[x].r.reindex(j), S[y].r.reindex(j)
            if len(j) < 1000: continue
            w = A5.weights("RISK-SPLIT", a, c, None); k = w.notna(); a, c, w = a[k], c[k], w[k]; n = f"{x}|{y}"; N[n] = w * a + (1 - w) * c - w.diff().abs().fillna(0) * .001; T[n] = w.mean() * a + (1 - w.mean()) * c; h = .5 * a + .5 * c; T1[n] = h * N[n].std() / h.std(); X[n] = N[n] / N[n].std() - T[n] / T[n].std()
    e = mean_se(pd.DataFrame(X).mean(axis=1).dropna(), 60); M = b.mint(); m0 = pd.DataFrame(dict(b=M.btc, g=M.gold)); sv("split2", dict(against_same_average_weights=tails(N, T) | dict(sharpe_gain=e["gain"] * 252 ** .5, se=e["se"] * 252 ** .5), against_half_and_half_at_equal_risk=tails(N, T1)))
def gldi():
    """Formula result of selling the 21-session call 3% above the price at the gold index, hedged with the same past beta as the note, no costs; the gap to the note is the leak."""
    from opt import bs
    from f4 import hedge, desc, yjr
    G = gold(); x = pd.DataFrame(dict(c=G.c, iv=implied("GLD").reindex(G.index).ffill(limit=3))).dropna()["2013":]; S, v = x.c.values, x.iv.values; n = len(x); H = 21; I = np.arange(n - H); P = np.zeros(n); Kk = S[I] * 1.03; V = np.zeros(len(I)); p0, _, vg = bs(S[I], Kk, H / 252, v[I], "C"); prev = -p0 * 0
    for a in range(1, H + 1): s = S[I + a]; y = bs(s, Kk, max((H - a) / 252, 1e-9), v[I + a], "C")[0] if a < H else np.maximum(s - Kk, 0); val = -(y - p0); np.add.at(P, I + a, (val - prev) / S[I] / H); prev = val
    f = np.expm1(G.r).reindex(x.index) + pd.Series(P, x.index); one = pd.DataFrame(dict(r=np.log1p(f))); fo = hedge(one["2013-01":], G); no = hedge(yjr("GLDI"), G); j = fo.index.intersection(no.index); a, c = fo[j], no[j]; e = mean_se(a - c, 60); vp = 12 * 100 * float((vg / S[I]).mean()); r = dict(formula=desc(a), note=desc(c), leak_pct_a_year=[25200 * e["gain"], 25200 * e["se"]], note_fee_pct_a_year=.65, vega_pct_a_year_per_vol_point=vp, leak_after_fee_in_vol_points=[(25200 * e["gain"] - .65) / vp, 25200 * e["se"] / vp], link=float(a.corr(c))); x_ = c.reindex(pd.date_range(c.index[0], "2025-06-30")).fillna(0); q = res.judge(x_ + .0065 / 365, x_, x_ - .0065 / 365, late=x_.shift(1).fillna(0)); q.pop("account").to_frame("r").to_parquet(f"{R_}/acc_MI1-D4.parquet"); r["account"] = q; sv("gldi", r)
def bundle():
    """D6 with real-cost gold part (GLDI) and measured-cost Bitcoin part, trend part from Project 226's rule idea on 20 futures of the store (1, 3, 12-month sign, weekly)."""
    import opt as OP
    from f4 import desc
    F = [m for m in names(("other",)) if m.endswith("=F")] + ["SI=F"]; T = []
    for m in F: d = mkt(m); r = np.expm1(d.r); l = d.r.cumsum(); s = sum(np.sign(l - l.shift(k)) for k in (21, 63, 252)) / 3; v = r.ewm(halflife=40, min_periods=60).std(); h = (s / v * .1 / 252 ** .5).clip(-3, 3).where(d.index.dayofweek == 4).ffill(limit=6).shift(1).fillna(0); T.append((h * r - h.diff().abs().fillna(0) * .0004).rename(m))
    c1 = lambda s: s.reindex(pd.date_range(s.index[0], "2025-06-30")).fillna(0); fu = pd.read_parquet(f"{R_}/funds.parquet"); tr = c1(pd.concat(T, axis=1).mean(axis=1)["2008":]); go, bt = c1(fu.GLDI.dropna()), OP.pick("BTC")[0]; b2, b0 = OP.pick("BTC", cm=2.)[0], OP.pick("BTC", cm=0.)[0]; O = {}
    def mix(L, ref): A = pd.concat([(p * (.1 / 365 ** .5 / q.rolling(365, min_periods=90).std().shift(2)).clip(upper=20)).rename(i) for i, (p, q) in enumerate(zip(L, ref))], axis=1)["2015-07":]; return A.mean(axis=1).fillna(0)
    ref = [tr, go, bt]; s, s2, s0 = mix(ref, ref), mix([tr, go - .0065 / 365, b2], ref), mix([tr, go + .0065 / 365, b0], ref); r = res.judge(s0, s, s2, late=s.shift(1).fillna(0)); r.pop("account").to_frame("r").to_parquet(f"{R_}/acc_MI1-D6.parquet"); O["account"] = r; O["parts"] = dict(trend=desc(tr, 365), gold=desc(go, 365), bitcoin=desc(bt, 365)); t = mix([tr], [tr]); O["bundle"] = desc(s, 365); O["trend alone"] = desc(t, 365); k = s.std() / t.std(); e = mean_se(s - t * k, 60); O["bundle minus trend, equal risk, sr"] = [365 ** .5 * e["gain"] / s.std(), 365 ** .5 * e["se"] / s.std(), e["p"]]
    X = fu.drop(columns="PUT"); w = X * (.1 / 252 ** .5 / X.rolling(250, min_periods=60).std().shift(2)); O["all listed option-selling funds, equal risk"] = desc(w.mean(axis=1).dropna()); sv("bundle", O)
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
