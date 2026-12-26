"""Gold clues."""
from lib import *
W = sys.argv[1:]; g = gold(); GL = b1("GLD"); G0 = pd.concat([fut("GCF")[:"2004-11-17"] / fut("GCF")["2004-11-18"] * GL.adj.iloc[0], GL.adj])   # GC future before the fund existed
def cotz(m="GCF", mp=52, n=156):
    c = pd.read_parquet(f"{E_}/cot.parquet"); c = c[c.m == m]; c.index = pd.to_datetime(c.report_date_as_yyyy_mm_dd.str[:10]); f = lambda k: pd.to_numeric(c[k], errors="coerce"); x = ((f("noncomm_positions_long_all") - f("noncomm_positions_short_all")) / f("open_interest_all")).sort_index(); x = x[~x.index.duplicated()]; z = (x - x.rolling(n, min_periods=mp).mean()) / x.rolling(n, min_periods=mp).std()
    av = z.index + 3 * D; av = av.where(av.weekday <= 4, av + 0 * D)          # Tuesday's report is out Friday 15:30 New York; used from Monday
    av = av + 3 * D
    for a, e, d in (("2013-10-01", "2013-10-22", "2013-11-04"), ("2018-12-24", "2019-02-26", "2019-03-11"), ("2023-01-31", "2023-03-14", "2023-03-27")): av = av.where(~((z.index >= a) & (z.index <= e)), pd.Timestamp(d))
    s = pd.Series(z.values, av).dropna(); return s[~s.index.duplicated(keep="last")]
def money3(code, m, start=None, extra=None, nb=None, **k):
    """m: multiplier on the date it is decided (known by the end of that day); gold profit follows three days later in MINT's books."""
    f = lambda q: daily(q, 10).shift(3)["2015-07-19":]; n, r = mult(f(m), "gold", start); o = dict(real=r); 
    if nb: o["neighbours"] = {a: mult(f(v), "gold", start)[1]["eq_pp"] for a, v in nb.items()}
    o |= extra or {}; res(code, o); n.to_frame("r").to_parquet(f"/tmp/work/early/res/{code}.parquet"); return o
def cot():
    z = cotz(); st3 = lambda z, k=1.: pd.Series(np.where(z > k, .5, np.where(z < -k, 1.5, 1.)), z.index); P = {}; Q = {}
    for m in FUT: c = fut(m); r = np.log(c).diff().clip(-.2, .2).fillna(0); q = np.exp(r.cumsum()); x = -cotz(m); x = x.reindex(q.index, method="ffill", tolerance=9 * D); w = q.index.weekday == 0; P[m] = (x[w], ahead(q, 20, 1)[w]); Q[m] = (x[w].where(x[w].abs() > 1), ahead(q, 20, 1)[w])
    gx = -z.reindex(G0.index, method="ffill", tolerance=9 * D); w = G0.index.weekday == 0
    money3("GOLD-COT", st3(z), nb={"beyond 0.5": st3(z, .5), "beyond 1.5": st3(z, 1.5), "2-year norm": st3(cotz(n=104)), "5-year norm": st3(cotz(n=260))}, extra=dict(link=lk(gx[w], ahead(G0, 20, 1)[w], "2013-01-01"), panel=panel(P, 182), panel_only_when_crowded=panel(Q, 182), uses=uses(-daily(z, 9), "gold", "size"), size_format=b.apply_clue(-daily(z, 9)["2015-07-19":], "gold", "size")["eq_pp"]))
def ry(): a = pd.read_csv(f"{E_}/DFII10.csv", index_col=0, parse_dates=True, na_values=".").iloc[:, 0].dropna(); return a[a.index < END]
def warn():
    from sklearn.linear_model import LogisticRegression
    x = lambda n=5: std(-(ry() - ry().shift(n)).dropna().pipe(lambda s: s.set_axis(s.index + pd.offsets.BDay(1))), 250, 90); z = x(); half = lambda z, k=-1.: pd.Series(np.where(z < k, .5, 1.), z.index)
    p = G0["2003-06-01":]; l = np.log(p); r = l.diff(); v = vol(r); y = ((l.shift(-10) - l) < -v * 10 ** .5).astype(float).where(l.shift(-10).notna()); base = pd.DataFrame(dict(v=np.log(v), m=(l - l.shift(5)) / (v * 5 ** .5), d=(l - l.rolling(60).max()) / (v * 60 ** .5))); f = base.assign(z=z.reindex(p.index, method="ffill", tolerance=5 * D)); ok = f.notna().all(axis=1) & y.notna(); O = {}
    for n, X in (("base", base), ("new", f)):
        q = pd.Series(np.nan, p.index)
        for yr in range(2008, 2026):
            a = pd.Timestamp(f"{yr}-01-01"); tr, te = ok & (p.index < a - 20 * D), ok & (p.index >= a) & (p.index < a + 365 * D); mu, sg = X[tr].mean(), X[tr].std(); q[te] = LogisticRegression(C=.05, max_iter=2000).fit(((X[tr] - mu) / sg).values, y[tr]).predict_proba(((X[te] - mu) / sg).values)[:, 1]
        O[n] = q
    k = O["new"].notna() & O["base"].notna(); L = lambda q: -(y[k] * np.log(q[k]) + (1 - y[k]) * np.log(1 - q[k])); d = L(O["base"]) - L(O["new"]); s = b._sums([d.values], 91, 4000, 1)[0]; c = d.index[len(d) // 2]; per = [dict(name=n, value=float(q.mean()), se=float(b._sums([q.values], 91, 2000, 1)[0].std())) for n, q in ((f"2008 to {c.date()}", d[:c]), (f"{c.date()} to 2025", d[c:]))]
    fc = dict(loss_improvement=float(d.mean()), se=float(s.std()), p=float(st.norm.sf(d.mean() / s.std())), n=len(d), periods=per, events_share=float(y[k].mean())); wk = z.reindex(p.index, method="ffill", tolerance=5 * D); al = wk < -1
    # replay: the 15 worst gold days while MINT holds gold
    money3("WARNING-GOLD", half(z), nb={"3 days": half(x(3)), "10 days": half(x(10)), "21 days": half(x(21)), "alarm at .5": half(z, -.5), "alarm at 1.5": half(z, -1.5)}, extra=dict(forecast=fc, loss_odds_after_alarm=float(y[al].mean()), loss_odds_otherwise=float(y[~al].mean()), link=lk(wk, ahead(p, 10, 1), "2014-01-01"), uses=uses(daily(z), "gold", "derisk")))
def tbook(c, K=(21, 63, 126, 252)):
    l = np.log(c); r = l.diff(); v = np.sqrt((r ** 2).ewm(halflife=20, min_periods=60).mean()); m = lambda k, h: np.tanh((l - l.shift(k - h)) / (v * k ** .5)); a = sum(m(k, 0) for k in K) / len(K) / v; z = sum(m(k, 5) for k in K) / len(K) / v; q = v.rolling(250, min_periods=120).median(); return a * q, z * q
def tgold():
    x = lambda K=(21, 63, 126, 252): (lambda a, z: (z - a).dropna())(*tbook(GL.adj, K)); h = lambda s: pd.Series(np.where(s < 0, .5, 1.), s.index); fr = lambda s: daily(s, 6)[lambda q: q.index.weekday == 4]; s = x(); n0 = mult(daily(h(s), 6).shift(3)["2015-07-19":], "gold")[1]; f0 = b.multiply(mg=daily(h(s), 6).shift(3).reindex(b.mint().index).fillna(1.), cm=0.)[0]; w = daily(h(s), 6)[lambda q: q.index.weekday == 4]
    # does it foretell what the funds then do? change of managed money's net share of open interest over the next report week
    o = store("c_gold_cot", "open_interest", False); mm = ((store("c_gold_cot", "mm_long", False) - store("c_gold_cot", "mm_short", False)) / o).dropna(); dm = mm.shift(-1) - mm; xs = daily(s, 6).reindex(dm.index); aw, _ = tbook(GL.adj); lev = daily(aw.dropna(), 6).reindex(mm.index)
    money3("TRENDFUND-GOLD", w, nb={"look-backs 30/42/90/180": daily(h(x((30, 42, 90, 180))), 6)[lambda q: q.index.weekday == 4], "5/20/60/120": daily(h(x((10, 20, 60, 120))), 6)[lambda q: q.index.weekday == 4]}, extra=dict(daily_original=n0, daily_costs_off=b.evaluate(f0)["eq_pp"], link=lk(s, ahead(GL.adj, 5, 1), "2015-07-20"), next_week_position_change=lk(xs, dm), holding_level_against_reported_positions=float(lev.corr(mm)), uses=uses(daily(std(s, 250, 90), 6), "gold", "derisk")))
def prem():
    import openpyxl
    wb = openpyxl.load_workbook("/mnt/project-files/flowgold_raw/wgc_gold_premiums_2026-12-18.xlsx", read_only=True, data_only=True); S = {}
    for k, sh in (("china", "Chinese premiums-discounts"), ("india", "Indian premiums-discounts")):
        q = {}
        for r in wb[sh].iter_rows(values_only=True):
            try: d = pd.Timestamp(r[0])
            except Exception: continue
            if r[0] is None or d is pd.NaT or d >= END: continue            # rows from July 2025 on are dropped unread
            if isinstance(r[1], (int, float)): q[d] = float(r[1])
        S[k] = pd.Series(q).sort_index()
    gc = fut("GCF"); fri = pd.date_range("2003-07-04", "2025-06-27", freq="W-FRI")
    def comp(lag, only=None):
        P = {}
        for k, s in S.items():
            q = 1e4 * s / gc.reindex(s.index, method="ffill"); q.index = q.index + lag * D; q = q.reindex(q.index.union(fri)).ffill(limit=10).reindex(fri); sg = 1 if k == "china" else -1; P[k + " level"] = sg * ((q - q.rolling(52, min_periods=26).mean()) / q.rolling(52, min_periods=26).std()); c = q - q.shift(4); P[k + " change"] = sg * c / c.expanding(52).std()
        P = pd.DataFrame(P).clip(-3, 3); P = P if only is None else P[only]; z = P.mean(axis=1); return z / z.expanding(52).std(), P
    z, P = comp(7); y = ahead(G0, 20, 1).reindex(fri, method="ffill", limit=1); d = lambda q: daily(q.dropna(), 8)
    o = full("FG-GOLDPREM", d(z), "gold", "size", 20, "2015-01-01", {"14 days late": d(comp(14)[0]), "1 day late": d(comp(1)[0]), "China only": d(comp(7, ["china level", "china change"])[0]), "India only": d(comp(7, ["india level", "india change"])[0])}, extra=dict(link_weekly=lk(z, y, "2015-01-01"), link_by_lag={l: lk(comp(l)[0], y, "2015-01-01") for l in (1, 7, 14, 21)}, single={c: lk(P[c], y, "2015-01-01") for c in P}, coverage={k: [str(s.index[0].date()), str(s.index[-1].date()), len(s)] for k, s in S.items()}))
    # follow-up chosen AFTER seeing the four parts (not the entry's verdict): India's 4-week change alone
    q = P["india change"]; dq = d(q); res("X-INDIA", dict(money=b.apply_clue(dq["2015-07-19":], "gold", "size"), placebo=placebo(dq["2015-07-19":], "gold"), link_clean=lk(*resid(dq, G0, ahead(G0, 20, 1)), "2018-01-01"), by_lag={l: lk(comp(l)[1]["india change"], y, "2018-01-01") for l in (1, 7, 14, 21)}))
if __name__ == "__main__":
    for w in W: globals()[w]()
