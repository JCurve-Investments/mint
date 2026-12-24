"""Scheduled releases on 21 futures markets (S6-H2, S6-H3, BACKFILL) and inflation/jobs odds (ANT-*)."""
from lib import *
from c_gold import cotz, G0
from d_rules import rel, tb
W = sys.argv[1:]; H = 5
def grid():
    P = {}
    for m in FUT: c = fut(m)["2000-06-01":]; P[m] = c
    ix = sorted(set().union(*[c.index for c in P.values()])); ix = pd.DatetimeIndex([t for t in ix if t.weekday() < 5]); C = pd.DataFrame({m: c.reindex(ix) for m, c in P.items()}); L = C.ffill(limit=3); R = np.log(L).diff().clip(-.2, .2); V = (R.fillna(0) ** 2).ewm(halflife=20, min_periods=40).mean() ** .5; V = V.where(L.notna()); return ix, R, V.shift(1)
ix, R, V = grid(); REL = rel(); FO = REL["fomc"]; AMS = [d for d in REL["cpi"].union(REL["nfp"]) if d in ix and d not in FO]; FO = [d for d in FO if d in ix]; pos = {t: i for i, t in enumerate(ix)}; Z = R / V
def fwd(h, first): """Sum of returns over h sessions, starting `first` sessions after the row's date, in usual sizes."""; c = R.fillna(0).cumsum(); return ((c.shift(-(first + h - 1)) - c.shift(-(first - 1))) / (V * h ** .5)).clip(-10, 10)
def money(S, first, cost=.0004, k=1.):
    """S: signal on its decision row; held for the returns of rows +first ... +first+H-1. Each market gets the same risk."""
    w = sum(S.shift(first + j) for j in range(H)).fillna(0) * .01 / V.ffill() / len(FUT) ** .5; w = w.where(V.notna(), 0.).clip(-1.5, 1.5); r = (w * (np.exp(R.fillna(0)) - 1)).sum(axis=1) - (w - w.shift(1).fillna(0)).abs().sum(axis=1) * cost * k; return cal(r["2001-01-01":])
def flinks(S, first): y = fwd(H, first); return {m: (S[m].where(S[m] != 0), y[m]) for m in FUT}
def record(code, S, first, extra, nb=None):
    n, r = stream(money(S, first), money(S, first, k=2.), money(S.shift(1), first)); L = panel(flinks(S, first), 91); one = lambda m: panel({m: flinks(S, first)[m]}, names=False)
    ev = S.index[(S != 0).any(axis=1)]; y = fwd(H, first); tr = (np.sign(S) * y * V * H ** .5).where(S != 0).loc[ev].mean(axis=1) - .0008
    o = dict(real=r | {"poker": b.expected_value(tr)}, panel=L, gold=one("GCF"), events=len(ev), pairs=int((S != 0).sum().sum())) | extra | ({"neighbours": {k: stream(money(q, f))[1]["eq_pp"] for k, (q, f) in nb.items()}} if nb else {}); res(code, o); n.to_frame("r").to_parquet(f"/tmp/work/early/res/{code}.parquet")
def reaction():
    """Release-day move in usual sizes on the row where it is complete: the release day, for the Fed the next session (some markets close before 14:00)."""
    X = pd.DataFrame(np.nan, ix, FUT)
    for d in AMS: X.loc[d] = Z.loc[d]
    for d in FO:
        i = pos[d]
        if i + 1 < len(ix): X.iloc[i + 1] = ((R.iloc[i] + R.iloc[i + 1]) / (V.iloc[i] * 2 ** .5)).values
    return X.clip(-6, 6)
def cots(): return pd.DataFrame({m: cotz(m).reindex(ix, method="ffill", tolerance=11 * D) for m in FUT})
def h2():
    X = reaction(); C = cots(); wrong = (np.sign(X) != np.sign(C)) & X.notna() & C.notna(); S = (np.sign(X) * C.abs().clip(upper=2)).where(wrong, 0.); y = fwd(H, 2); a, w_ = {}, {}
    rows = []
    for m in FUT: q = pd.DataFrame(dict(x=X[m], y=y[m], w=wrong[m], c=C[m].abs())).dropna(); q["s"] = (st.rankdata(q.x) - (len(q) + 1) / 2) * (st.rankdata(q.y) - (len(q) + 1) / 2) / len(q) ** 2 * 12; rows.append(q)
    q = pd.concat(rows); g = q.groupby([(q.index - ix[0]).days // 91, "w"]).s.agg(["sum", "count"]).unstack(fill_value=0).values; rg = np.random.default_rng(1).integers(0, len(g), (4000, len(g))); s = g[rg].sum(1); f = lambda s: s[..., 1] / s[..., 3] - s[..., 0] / s[..., 2]; v, e = float(f(g.sum(0))), float(f(s).std()); t = q.index.sort_values()[len(q) // 2]; half = [float(k[k.w].s.mean() - k[~k.w].s.mean()) for k in (q[q.index < t], q[q.index >= t])]
    e2 = lambda k: float(np.std([0]))
    record("S6-H2", S, 2, dict(wrong_way_minus_right_way=dict(link=v, se=e, p=float(st.norm.sf(v / e)), n=len(q), halves=half, wrong=float(q[q.w].s.mean()), right=float(q[~q.w].s.mean()))), {"all moves followed": (np.sign(X).fillna(0), 2), "only crowded beyond 1": (S.where(C.abs() > 1, 0.), 2), "one day later": (S, 3)})
def h3():
    U = (R.rolling(5).sum() / (V * 5 ** .5)).clip(-3, 3); S = pd.DataFrame(0., ix, FUT); days = [d for d in AMS + FO if pos[d] > 10]
    for d in days: S.iloc[pos[d] - 2] = -U.iloc[pos[d] - 2].fillna(0).values
    y = fwd(H, 2); A = {m: (-U[m], y[m]) for m in FUT}; ev = panel({m: (-U[m][[ix[pos[d] - 2] for d in sorted(days)]], y[m]) for m in FUT}, names=False); al = panel(A, names=False)
    record("S6-H3", S, 2, dict(link_on_release_days=ev, link_on_all_days=al, difference=dict(link=ev["link"] - al["link"], se=(ev["se"] ** 2 + al["se"] ** 2) ** .5)), {"follow instead (not the hypothesis)": (-S, 2), "one day later": (S, 3)})
def surprises():
    al = json.load(gzip.open(f"{OLD}/ant/alfred.json.gz")); cf = {}; dt = pd.Timestamp
    for r in json.load(gzip.open(f"{OLD}/ant/cleveland_nowcast.json.gz"))["rows"]:
        if r["date"] < "2025-07-01": cf.setdefault(r["target"], []).append(r)
    def prints(s, diff=False):
        o = {}
        for m, r in al[s].items():
            if r["prev_same_vintage"] is not None and r["vintage"] < "2025-07-01": o.setdefault(dt(r["vintage"]), []).append((dt(m), r["value"] - r["prev_same_vintage"] if diff else 100 * (r["value"] / r["prev_same_vintage"] - 1)))
        return {v: q[0] for v, q in sorted(o.items()) if len(q) == 1}
    def now(m, before, f): v = [r for r in cf.get(m.strftime("%Y-%m"), []) if r["date"] < str(before.date()) and r[f] is not None]; return max(v, key=lambda r: r["date"])[f] if v else None
    cpi, core, nfp = prints("CPIAUCSL"), prints("CPILFESL"), prints("PAYEMS", True); O = {}
    for n, p_, f in (("cpi", cpi, "cpi"), ("core", core, "core")): O[n] = pd.Series({v: x - now(m, v, f) for v, (m, x) in p_.items() if now(m, v, f) is not None})
    q = pd.Series({v: x for v, (m, x) in nfp.items()}); O["nfp"] = (q - q.shift(1).rolling(3).mean()).dropna(); y2 = store("f_dgs2_lh", "value", False).diff(); O["fomc"] = y2.reindex(FO).dropna(); return {k: (s / s.expanding(6).std().shift(1)).dropna().clip(-4, 4) for k, s in O.items()}, cpi, core, cf, now
def backfill():
    Q, *_ = surprises(); X = Z; S0, S1 = pd.DataFrame(0., ix, FUT), pd.DataFrame(0., ix, FUT); same = {}
    for k, s in Q.items():
        s = s[[d in pos for d in s.index]]; fed = k == "fomc"; num, den = np.zeros(21), 0.; n = 0; L = []
        for d, v in s.items():
            i = pos[d]
            if i + 2 >= len(ix): continue
            r = ((R.iloc[i] + R.iloc[i + 1]) / (V.iloc[i] * 2 ** .5) if fed else Z.iloc[i]).clip(-6, 6).values
            if n >= 12: be = np.nan_to_num(num) / den; (S0 if fed else S1).iloc[i if fed else i - 1] += np.where(np.isfinite(r), be * v, 0.)          # filled at the release-day close (Fed: next close)
            num += np.nan_to_num(r) * v; den += v * v; n += 1; L.append((v, r[0]))
        a = np.array(L); same[k] = dict(n=len(a), gold_same_day_link=float(st.spearmanr(a[:, 0], a[:, 1], nan_policy="omit")[0]), first=str(s.index[0].date()))
    S = S0 + S1; sc = S[S != 0].abs().stack().mean(); S = (S / sc).clip(-3, 3); record("BACKFILL", S, 2, dict(same_day_not_tradable=same, next_day_only=panel({m: (S[m].where(S[m] != 0), fwd(1, 2)[m]) for m in FUT}, names=False)), {"one day later": (S, 3)})
    B_ = btc(); sg = S["GCF"]; f = {}
    for k, s in Q.items(): y = ahead(B_, 5); f[k] = lk(-s, y) if len(s[s.index >= "2015"]) > 40 else None
    res("BACKFILL_btc", f)
def ant():
    sys.path.insert(0, "/tmp/work/early/antrun/research/hybrid/anticipation"); import ant1 as A; ev, NC = A.build(); p = btc(); rb = p.pct_change(); GL = b1("GLD").adj; rg = GL.pct_change(); vb, vg = vol(rb).shift(1), vol(rg).shift(1); g = []; T_ = []
    past = {}
    for e in ev:
        if e["type"] == "FOMC" or not e.get("K") or e.get("N") is None: continue
        d = pd.Timestamp(e["rdate"]); gap = e["N"] - e["K"]["med"]; s = e["A"] - e["K"]["med"]; h = past.setdefault(e["type"], []); sd = np.std(h, ddof=1) if len(h) >= 6 else np.nan; h.append(s); q = dict(d=d, type=e["type"], gap=gap, s=s, sd=sd, width=e["K"]["sd"])
        c = []
        for m in e["markets"]:
            if m["floor"] is None or m["type"] not in (None, "greater"): continue
            k = [x for x in m["candles"] if x[0] <= int(e["tau"].timestamp())]
            if not k: continue
            bd, ak = A.px01(k[-1][1]), A.px01(k[-1][2])
            if bd is None or ak is None or not 0 < ak < 1 or ak - bd > .2: continue
            c.append((abs((bd + ak) / 2 - .5), bd, ak, m["result"], m["floor"]))
        if c and gap != 0: _, bd, ak, w, k = min(c); yes = gap > 0; px = ak if yes else 1 - bd; fee = .07 * px * (1 - px); q |= dict(price=px, ret=(1. if (w == "yes") == yes else 0.) / (px + fee) - 1, mid=(1. if (w == "yes") == yes else 0.) / ((bd + ak) / 2 if yes else 1 - (bd + ak) / 2) - 1)
        g.append(q)
    E = pd.DataFrame(g); z = lambda q: (q.rank() - q.rank().mean()) / q.rank().std(); E["zz"] = E.groupby("type").gap.transform(z) * E.groupby("type").s.transform(z); day = E.groupby("d").zz.mean(); k = len(E); v = float(E.zz.mean()); bs = np.random.default_rng(2); D_ = [q.zz.values for _, q in E.groupby("d")]; bb = [np.concatenate([D_[i] for i in bs.integers(0, len(D_), len(D_))]).mean() for _ in range(3000)]; se = float(np.std(bb)); by = {t: dict(n=len(q), link=float(st.spearmanr(q.gap, q.s)[0])) for t, q in E.groupby("type")}; t0 = E.d.sort_values().iloc[k // 2]
    fc = dict(link=v, se=se, p=float(st.norm.sf(v / se)), n=k, release_days=len(D_), by_type=by, halves=[float(E[E.d < t0].zz.mean()), float(E[E.d >= t0].zz.mean())], split=str(t0.date())); tr = E.dropna(subset=["ret"]); s = tr.groupby("d").ret.mean(); zero = pd.Series(0., pd.date_range("2022-01-01", END - D)); s1 = zero.add(s, fill_value=0); n, r = stream(s1, trades=tr.ret); r.pop("late_pp", None); fee2 = tr.assign(x=tr.mid - 2 * (tr.mid - tr.ret)).groupby("d").x.mean(); r["x2cost_pp"] = b.evaluate(b.add_stream(zero.add(fee2, fill_value=0))[0])["eq_pp"]; pt = lambda q: dict(n=len(q), ev_pct=100 * float(q.ret.mean()), se_pct=100 * float(q.ret.std() / max(len(q), 1) ** .5), before_costs_pct=100 * float(q.mid.mean()), won=float((q.ret > 0).mean()))
    res("ANT-GAP", dict(real=r, forecast=fc, trades=pt(tr), by_type={t: pt(q) for t, q in tr.groupby("type")}, halves=[pt(tr[tr.d < t0]), pt(tr[tr.d >= t0])], average_price=float(tr.price.mean()))); n.to_frame("r").to_parquet("/tmp/work/early/res/ANT-GAP.parquet")
    # ANT-TRADE
    q = E.dropna(subset=["sd"]); x = (-(q.gap / q.sd)).clip(-2, 2); x = x.groupby(q.d).mean(); O = {}
    def bk(k=1., cap=2., shift=0): 
        o = {}
        for nm, r_, v_, c in (("btc", rb, vb, .001), ("gold", rg, vg, .0005)): xx = x.clip(-cap, cap); dd = xx.index + shift * D; w = (xx.values * .10 / 365 ** .5 / v_.reindex(dd).values); w = np.clip(np.nan_to_num(w), -1.5, 1.5); o[nm] = pd.Series(w * np.nan_to_num(r_.reindex(dd).values) - 2 * np.abs(w) * c * k, dd)
        return o
    o1 = bk(); f = lambda o: zero.add(sum(o.values()) / 2, fill_value=0); n, r = stream(f(o1), f(bk(2.)), trades=pd.concat(list(o1.values()))); li = {a: lk(x, (rr / vv).reindex(x.index)) if len(x) > 40 else None for a, rr, vv in (("btc", rb, vb), ("gold", rg, vg))}; res("ANT-TRADE", dict(real=r, link_with_release_day=li, each={a: b.expected_value(v) for a, v in o1.items()}, days=len(x), one_day_later_placebo=stream(f(bk(shift=1)))[1]["eq_pp"])); n.to_frame("r").to_parquet("/tmp/work/early/res/ANT-TRADE.parquet")
def width():
    from d_rules import both, IX, flag; iv = pd.read_csv(f"{RAW}/btc_atm_iv_1d.csv", index_col=0, parse_dates=True); iv = iv[iv.index < END]; h = iv.iloc[:, 1]; v = iv.iloc[:, 0].dropna(); rt = (v / v.shift(1).rolling(7, min_periods=4).mean()).dropna(); p = btc(); r = p.pct_change(); z = r.abs() / vol(r).shift(1); a = REL["cpi"].union(REL["nfp"]).union(REL["fomc"]); d = a.intersection(rt.index); x = rt[d]; q = x.expanding(20).quantile(2 / 3).shift(1); cutd = d[(x > q).values]; n, rr = both(flag(cutd, .5), None, start=str(rt.index[0].date()), late=False); g = np.random.default_rng(5); pl = [b.gain(b.mint().best["2019-07":], b.multiply(flag(g.choice(d[20:], len(cutd), replace=False), .5), None)[0]["2019-07":], B=2)["gain"] for _ in range(100)]
    res("ANT-WIDTH", dict(real=rr, link_with_size=lk(x, z.reindex(d)), link_iv_level=lk(v.reindex(d) / (vol(r).shift(1).reindex(d) * 365 ** .5), z.reindex(d)), all_days_link=lk(rt, z.reindex(rt.index)), releases=len(d), cut=len(cutd), random_releases=dict(average_pp=float(np.mean(pl)), sd_pp=float(np.std(pl)), share_as_good=float(np.mean(np.array(pl) >= rr["eq_pp"]))), size_on_cut_days=float(z.reindex(cutd).mean()), size_on_other_releases=float(z.reindex(d.difference(cutd)).mean()), hours_to_expiry_median=float(h.reindex(d).median()))); n.to_frame("r").to_parquet("/tmp/work/early/res/ANT-WIDTH.parquet")
def nowcast():
    _, cpi, core, cf, now = surprises(); O = {}; D_ = []
    for k, P in (("cpi", cpi), ("core", core)):
        rows = []; H_ = []
        for v, (m, x) in P.items():
            H_.append(x)
            if len(H_) < 13: continue
            nw = now(m, v, k); av = np.mean(H_[-13:-1])
            if nw is not None: rows.append((v, x, nw, av))
        q = pd.DataFrame(rows, columns=["d", "a", "n", "m"]).set_index("d"); w = []
        for i in range(len(q)):
            if i < 24: w.append(np.nan); continue
            u, y = (q.m - q.n)[:i], (q.a - q.n)[:i]; w.append(np.clip((u * y).sum() / (u * u).sum(), 0, 1))
        q["w"] = w; q["pool"] = q.n + q.w * (q.m - q.n); q = q.dropna(); g = (q.a - q.n).abs() - (q.a - q.pool).abs(); e = float(g.std() / len(g) ** .5); O[k] = dict(n=len(q), first=str(q.index[0].date()), error_nowcast=float((q.a - q.n).abs().mean()), error_pool=float((q.a - q.pool).abs().mean()), error_average=float((q.a - q.m).abs().mean()), improvement=float(g.mean()), se=e, p=float(st.norm.sf(g.mean() / e)), last_weight=float(q.w.iloc[-1]), halves=[float(g[:len(g) // 2].mean()), float(g[len(g) // 2:].mean())], bias_nowcast=float((q.a - q.n).mean())); D_.append(g / (q.a - q.n).abs().mean())
    t = pd.concat(D_, axis=1).mean(axis=1); res("ANT-NOWCAST", dict(forecast=dict(loss_improvement=float(t.mean()), unit="share of the nowcast's average error", se=float(t.std() / len(t) ** .5), p=float(st.norm.sf(t.mean() / (t.std() / len(t) ** .5))), n=len(t), periods=[dict(name="first half", value=float(t[:len(t) // 2].mean()), se=float(t[:len(t) // 2].std() / (len(t) // 2) ** .5)), dict(name="second half", value=float(t[len(t) // 2:].mean()), se=float(t[len(t) // 2:].std() / (len(t) // 2) ** .5))]), each=O))
if __name__ == "__main__":
    for w in W: globals()[w]()
