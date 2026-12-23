"""Dips on shares no dip study used. usage: dips.py -> out/dips.json"""
import os, sys, json; sys.path.insert(0, "/home/user/wt/res/research/resurrect")
from common import *
from numba import njit
H = os.path.dirname(os.path.abspath(__file__)); ME = f"{RAW}/dips_income"; A_ = 252; COST = .0005
def load(kind):
    y = pd.read_parquet(f"{ME}/yahoo.parquet"); y = y[(y.kind == "share")] if kind == "share" else y[y.m.isin("^FCHI ^STOXX50E ^AEX ^SSMI ^IBEX ^BVSP ^MXX ^KS11 ^TWII ^BSESN ^JKSE ^KLSE ^STI ^NZ50".split())]; assert y.date.max() < END; y = y[y.c > 0]
    y["o2"] = y.o.where(y.o > 0, y.c) * y.adj / y.c; P = lambda k: y.pivot_table(index="date", columns="m", values=k, aggfunc="last"); C, O, V = P("adj"), P("o2"), P("v"); k = C.notna().sum(axis=1) >= (20 if kind == "share" else 3); return C[k], O[k], V[k]
@njit(cache=True)
def hold(sig, m, H_):
    T, n = sig.shape; w = np.zeros((T, n)); 
    for j in range(n):
        left = 0; q = 1.
        for t in range(T):
            if sig[t, j]: left = H_; q = m[t]
            w[t, j] = q if left > 0 else 0.; left -= 1
    return w
class Panel:
    def __init__(s, kind="share", k=5, hold_=5):
        C, O, V = load(kind); C, O = (C, O) if kind == "share" else (C.ffill(limit=8), O.ffill(limit=8)); s.C, s.O, s.V = C, O, V; l = np.log(C); s.r = l.diff().clip(-.5, .5); s.s = s.r.rolling(60, min_periods=40).std(); s.f = (l - l.shift(k)) / (s.s * k ** .5); s.ma = C.rolling(200).mean(); s.up = (C > s.ma) & s.f.notna(); s.sig = s.up & (s.f < -1); s.H = hold_; s.live = s.up.where(s.ma.notna()).notna(); s.n = s.live.sum(axis=1).clip(lower=20 if kind == "share" else 1); s.ro = (O.shift(-1) / O - 1).clip(-.5, .5).fillna(0); s.b = ((s.f < -1) & s.live).sum(axis=1) / s.live.sum(axis=1).clip(lower=1)
    def book(s, mult=None, cost=COST, H_=None, late=0, sig=None):
        """Daily result, equal money 1/n per share, positions set at the next open. Booked on the day the open-to-open period ends."""
        m = np.ones(len(s.C)) if mult is None else np.asarray(mult, float); w = pd.DataFrame(hold((s.sig if sig is None else sig).values, m, H_ or s.H), s.C.index, s.C.columns).shift(1 + late).fillna(0); g = (w * s.ro).sum(axis=1) / s.n; c = w.diff().abs().sum(axis=1).fillna(0) / s.n * cost; return (g - c).shift(1).fillna(0), w
    def rank(s, win=1250): return (2 * s.b.rolling(win, min_periods=250).rank(pct=True)).fillna(1.)
def day_tests(x, b=None): return mean_test(x, A_, L=63) if b is None else gain(b, x, A_, L=63)
def yr(x): return {int(y): round(100 * float(v.sum()), 2) for y, v in x.groupby(x.index.year)}
def main():
    O = {}; P = Panel(); a = "1990-01-01"; x, w = P.book(); x = x[a:]; up = P.up.shift(1, fill_value=False); share = float((w[a:].sum(axis=1) / P.n[a:]).mean() / (up[a:].sum(axis=1) / P.n[a:]).mean()); base = ((up * P.ro).sum(axis=1) / P.n).shift(1).fillna(0)[a:] * share; upc = (up.astype(float).diff().abs().sum(axis=1) / P.n * COST).shift(1).fillna(0)[a:] * share; d = x - (base - upc)
    O["markets"] = dict(shares=P.C.shape[1], first=str(P.C.index[0].date()), dips=int((P.sig & ~P.sig.shift(1, fill_value=False)).values.sum()), money_used=float((w[a:].sum(axis=1) / P.n[a:]).mean()), share_of_uptrend_days=share)
    O["D1"] = day_tests(d) | dict(dip_book_per_year=100 * A_ * x.mean(), dip_book_sharpe=sharpe(x, A_), twin_per_year=100 * A_ * (base - upc).mean(), before_1999=day_tests(d[:"1998"]), since_1999=day_tests(d["1999":]), since_2018=day_tests(d["2018":]), by_year=yr(d)); by = O["D1"]["by_year"]; bst = max(by, key=by.get); O["D1"]["without_best_year"] = {str(bst): day_tests(d[d.index.year != bst])}; O["D1"]["power"] = {t: power(t, O["D1"]["se"]) for t in (.5, 1, 2)}
    f = lambda Q, late=0, cost=COST: (lambda q, v: q[a:] - v)(Q.book(late=late, cost=cost)[0], base_of(Q, a, cost))
    def base_of(Q, a, cost):
        w_ = Q.book()[1]; u = Q.up.shift(1, fill_value=False); s_ = float((w_[a:].sum(axis=1) / Q.n[a:]).mean() / (u[a:].sum(axis=1) / Q.n[a:]).mean()); return (((u * Q.ro).sum(axis=1) - u.astype(float).diff().abs().sum(axis=1) * cost) / Q.n).shift(1).fillna(0)[a:] * s_
    PN = {"fall over 3 days": Panel(k=3), "fall over 10 days": Panel(k=10), "hold 3": Panel(hold_=3), "hold 8": Panel(hold_=8)}
    O["D1 variants"] = {k: (lambda t: [t["mean"], t["se"]])(day_tests(f(Q))) for k, Q in PN.items()} | {"one day late": (lambda t: [t["mean"], t["se"]])(day_tests(f(P, 1))), "costs doubled": (lambda t: [t["mean"], t["se"]])(day_tests(f(P, 0, 2 * COST)))}
    # D2 size by breadth
    m = P.rank(); y, _ = P.book(m); a2 = "1990-01-01"; b = P.book()[0]; O["D2"] = gain(b[a2:], y[a2:], A_, L=63) | dict(risk_of_book=100 * b[a2:].std() * A_ ** .5, sharpe=[sharpe(b[a2:], A_), sharpe(y[a2:], A_)], worst_fall=[drawdown(b[a2:]), drawdown(y[a2:] * b[a2:].std() / y[a2:].std())])
    e = y[a2:] * b[a2:].std() / y[a2:].std() - b[a2:]; O["D2"]["by_year"] = yr(e); bst = max(O["D2"]["by_year"], key=O["D2"]["by_year"].get); k = e.index.year != bst; g = lambda s, z=y: gain(b[a2:][s], z[a2:][s], A_, L=63)["gain"]; O["D2"]["without_best_year"] = {str(bst): g(k)}; O["D2"]["before_1999, 1999 on, 2018 on"] = [g(e.index < "1999"), g(e.index >= "1999"), g(e.index >= "2018")]
    O["D2"]["at_10pct_risk"] = [O["D2"][q] * 10 / O["D2"]["risk_of_book"] for q in ("gain", "se")]; rs = np.random.default_rng(970101); sh = [g(slice(None), P.book(np.roll(m.values, int(j)))[0]) for j in rs.integers(260, len(m) - 260, 40)]; O["D2"]["random twin (multipliers moved in time)"] = [float(np.mean(sh)), float(np.std(sh)), float(np.mean(np.array(sh) >= O["D2"]["gain"]))]
    V = {}
    for n, mm in {"window 625": P.rank(625), "window 2500": P.rank(2500), "only above the middle": (m > 1) * 1.}.items(): V[n] = g(slice(None), P.book(mm)[0])
    for n, Q in PN.items(): bb = Q.book()[0]; V[n] = gain(bb[a2:], Q.book(Q.rank())[0][a2:], A_, L=63)["gain"]
    V["one day late"] = gain(P.book(late=1)[0][a2:], P.book(m, late=1)[0][a2:], A_, L=63)["gain"]; V["costs doubled"] = gain(P.book(cost=2 * COST)[0][a2:], P.book(m, cost=2 * COST)[0][a2:], A_, L=63)["gain"]; O["D2 variants"] = V
    O["D2 opposite, same money every day (after the event, not a test)"] = gain(b[a2:], P.book(1 / P.b.clip(lower=.02))[0][a2:], A_, L=63)
    cc = Panel(); cc.O = cc.C; cc.ro = (cc.C.shift(-2) / cc.C.shift(-1) - 1).clip(-.5, .5).fillna(0); q_ = cc.book()[0][a:] - base_of(cc, a, COST); O["D1 bought at the next close (opens may be false in old data)"] = {"before 1999": day_tests(q_[:"1998"]), "since 1999": day_tests(q_["1999":])}
    # descriptive: causes
    s0 = P.sig & ~P.sig.shift(1, fill_value=False); s0 = s0[a:]; i, j = np.nonzero(s0.values); T = pd.DataFrame(dict(d=s0.index[i], m=s0.columns[j])); op = P.O; fut = {h: (op.shift(-1 - h) / op.shift(-1) - 1) for h in (1, 3, 5, 10, 20)}; pick = lambda F: F.reindex(s0.index).values[i, j]
    base5 = {h: ((fut[h] * P.up).where(P.up)).loc[a:].stack().mean() for h in fut}
    for h in fut: T[f"r{h}"] = pick(fut[h])
    vol = pick(P.s); T["b"] = P.b.reindex(s0.index).values[i]; T["volume"] = pick(np.log(P.V.where(P.V > 0)).rolling(5).mean() - np.log(P.V.where(P.V > 0)).rolling(60).mean()); T["voljump"] = pick(P.r.rolling(10).std() / P.s); T["y"] = T.r5 / vol / 5 ** .5; T["depth"] = pick(P.f); ev = pd.concat([store_days(n) for n in ("e_cpi_release", "e_nfp_release", "e_fomc_release")]); ev = pd.DatetimeIndex(sorted(set(ev))); q = T.d.values.astype("datetime64[D]"); T["macro"] = np.isin(q, ev.values.astype("datetime64[D]")); T["alone"] = pick(P.r.sub(P.r.median(axis=1), axis=0).rolling(5).sum()) / pick(P.r.rolling(5).sum())
    T = T[np.isfinite(T.r5)]; wk = lambda t: weekly(t); C_ = {}
    for c, hi in dict(b="falling together", volume="heavy volume", voljump="volatility jump", depth="shallow rather than deep", alone="own part of the fall large").items():
        t = T[np.isfinite(T[c])]; z = t.groupby(t.d.dt.year)[c].rank(pct=True); C_[hi] = dict(top_half=100 * t.r5[z > .5].mean(), bottom_half=100 * t.r5[z <= .5].mean(), **diff(t, z > .5), year_link=[float(np.nanmean(l)) for l in [t.groupby(t.d.dt.year).apply(lambda q: st.spearmanr(q[c], q.y)[0])]][0])
    t = T[T.d >= ev.min()]; C_["bought after CPI, jobs or Fed day"] = dict(top_half=100 * t.r5[t.macro].mean(), bottom_half=100 * t.r5[~t.macro].mean(), n=int(t.macro.sum()), **diff(t, t.macro)); O["causes (5-day result, % before costs)"] = C_
    O["holding time: dip against any up-trend day, % before costs"] = {h: [100 * T[f"r{h}"].mean(), 100 * float(base5[h])] for h in fut}
    # spreading entries over 3 days
    parts = [P.book(late=k_)[0] for k_ in (0, 1, 2)]; sp = sum(parts) / 3; O["entries spread over 3 days against at once, equal risk"] = gain(b[a2:], sp[a2:], A_, L=63)
    # number of markets
    w1 = P.book()[1]; own = ((w1 * P.ro) - w1.diff().abs().fillna(0) * COST).shift(1)[a:]; hv = P.live.shift(2)[a:]; g_ = np.random.default_rng(970102); N = {}
    for n in (1, 5, 20, 60, 120, P.C.shape[1]): N[n] = float(np.mean([(lambda c: sharpe((own[c].sum(axis=1) / hv[c].sum(axis=1).clip(lower=1)), A_))(list(g_.choice(own.columns, n, replace=False))) for _ in range(30 if n < 200 else 1)]))
    O["Sharpe by number of shares"] = N; c = own["2000":].corr(min_periods=500).values; c = c[np.triu_indices_from(c, 1)]; c = float(np.nanmean(c)); O["average link between two shares' dip results"] = c; O["independent shares at most"] = 1 / c
    I = Panel("index"); xi, wi = I.book(cost=.0003); O["new indexes"] = {f"{p}": dict(markets=int(I.live[p:q].any().sum()), **{k_: v for k_, v in day_tests(xi[p:q]).items()}, over_uptrend_days=day_tests(xi[p:q] - base_of(I, p, .0003)[p:q])) for p, q in (("1988", "2000"), ("2001", "2025"))}
    x.to_frame("dips_new_shares").to_parquet(f"{ME}/dips_new_shares.parquet"); y[a2:].to_frame("dips_new_shares_breadth").to_parquet(f"{ME}/dips_new_shares_breadth.parquet"); save(H, "dips", O); print(json.dumps(O, indent=0, default=float))
def weekly(t): return t.groupby(t.d.dt.to_period("W")).y.mean()
def diff(t, k):
    """Difference in the 5-day result between two kinds, error by quarter."""
    q = t.d.dt.to_period("Q"); D_ = t.r5 - t.r5[k].mean() * k - t.r5[~k].mean() * (~k); e = (D_ * (k / k.sum() - (~k) / (~k).sum())).groupby(q).sum(); return dict(difference=100 * (t.r5[k].mean() - t.r5[~k].mean()), error=100 * float((e ** 2).sum() ** .5))
def store_days(n):
    import gzip, csv; R = []
    with gzip.open(f"{os.environ['ENGINE_ROOT']}/research/timemachine/data/store/{n}.csv.gz", "rt") as f: R = [r["t"][:10] for r in csv.DictReader(f) if r["t"] < "2025-07-01"]
    return pd.Series(pd.to_datetime(R))
if __name__ == "__main__": main()
