"""Option books on traded Deribit prices (Bitcoin, Ethereum): one-day and one-month, sold covered or bought; costs measured on side-marked trades. All results are ESTIMATES (no quotes). usage: opt.py <names>"""
from vl import *
from scipy.stats import norm
YR = 365.
def bs(F, K, T, v, cp): s = np.maximum(v, 1e-4) * np.sqrt(np.maximum(T, 1e-9)); d = np.log(F / K) / s + s / 2; w = np.where(np.asarray(cp) == "C", 1., -1.); return w * (F * norm.cdf(w * d) - K * norm.cdf(w * (d - s))), w * norm.cdf(w * d), F * norm.pdf(d) * np.sqrt(np.maximum(T, 1e-9)) / 100
def biv(p, F, K, T, cp):
    lo, hi = np.full(len(p), .02), np.full(len(p), 6.); bad = ~((p > bs(F, K, T, lo, cp)[0]) & (p < bs(F, K, T, hi, cp)[0]))
    for _ in range(45): m = (lo + hi) / 2; u = bs(F, K, T, m, cp)[0] < p; lo, hi = np.where(u, m, lo), np.where(u, hi, m)
    return np.where(bad, np.nan, (lo + hi) / 2)
# half-spread in volatility points: the larger of the all-trades mean and the mean of the side we need (spread.json), by leg
VP = {"BTC": dict(d_sell=.92, d_buy=.53, d_wing=.95, m_atm=.12, m_wing=.25), "ETH": dict(d_sell=1.44, d_buy=.97, d_wing=.73, m_atm=.28, m_wing=.30)}
FEE = lambda p: np.minimum(.0003, .125 * p)            # share of the coin; p = option price as a share of the coin
def settle(A): x = pd.read_csv(f"{VR}/mi1/{A}_delivery.csv"); return pd.Series(x.delivery_price.values, pd.to_datetime(x.date))
# ------------------------------------------------------------------ one-day options
def day_table(A):
    f = f"{VR}/daytab_{A}.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    h = hourly(A).c; Z = settle(A); R = []
    for g in sorted(glob.glob(f"{VR}/day/opt_{A}_*.json")):
        for n, t, tr in json.load(open(g)):
            q = [x for x in (tr or []) if tr != "failed" and x[0] <= t - 3600000]
            if q: _, e, k, cp = n.split("-"); x = q[-1]; R.append((pd.Timestamp(t, unit="ms"), cp, float(k), pd.Timestamp(x[0], unit="ms") + pd.Timedelta(hours=1), x[1], sum(a[2] for a in q)))
    d = pd.DataFrame(R, columns="d cp k u px vol".split()).drop_duplicates(["d", "cp", "k"]); d["S"], d["Sx"], d["Z"] = h.reindex(d.d).values, h.reindex(d.u).values, Z.reindex(d.d + D).values; d["T0"] = (32 + (d.d - d.u) / pd.Timedelta(hours=1)) / 8760; d = d.dropna(); d["v"] = biv((d.px * d.Sx).values, d.Sx.values, d.k.values, d["T0"].values, d.cp.values); d = d.dropna().reset_index(drop=True); p, _, vg = bs(d.S.values, d.k.values, 32 / 8760, d.v.values, d.cp.values); d["p"], d["vega"] = p / d.S, vg / d.S; d.to_pickle(f); return d
_B = {}
def day_book(A, wing=.10, side=-1, cm=1., old=False):
    """As _day_book; costs are a straight multiple, so each book is priced once."""
    k = (A, wing, side, old)
    if k not in _B: _B[k] = _day_book(A, wing, side, 1., old)
    x = _B[k].copy(); x["r"] = x.r + x.fee * (1 - cm); x["fee"] = x.fee * cm; return x
def _day_book(A, wing, side, cm, old):
    """side -1: sell the pair nearest the price (and buy wings `wing` away if wing > 0). +1: buy the pair. Result a day as a share of the coin's price, dated the day of expiry."""
    O = []; c = VP[A]
    for d, g in day_table(A).groupby("d"):
        S, Z = g.S.iloc[0], g.Z.iloc[0]; C, P = (g[g.cp == x].set_index("k") for x in "CP"); ks = C.index.intersection(P.index)
        if not len(ks): continue
        k = min(ks, key=lambda q: abs(q / S - 1))
        if abs(k / S - 1) > .025: continue
        pay = lambda q, w: max((Z - q) if w == "C" else (q - Z), 0) / S; hs = c["d_sell"] if side < 0 else c["d_buy"]; leg = (lambda x, h: np.maximum(.00025, .045 * x.p) + FEE(x.p)) if old else (lambda x, h: h * x.vega + FEE(x.p)); L = [(C.loc[k], "C", k, side, hs), (P.loc[k], "P", k, side, hs)]
        if wing:
            cu, pl = [q for q in C.index if q > k * (1 + wing / 2)], [q for q in P.index if q < k * (1 - wing / 2)]
            if not cu or not pl: continue
            u, l = min(cu, key=lambda q: abs(q / S - 1 - wing)), min(pl, key=lambda q: abs(1 - q / S - wing)); L += [(C.loc[u], "C", u, -side, c["d_wing"]), (P.loc[l], "P", l, -side, c["d_wing"])]
        fee = cm * sum(leg(x, h) for x, _, _, _, h in L); gross = sum(s * (pay(q, w) - x.p) for x, w, q, s, _ in L); O.append((d + D, gross - fee, fee, C.p[k] + P.p[k], (C.v[k] + P.v[k]) / 2, k))
    return pd.DataFrame(O, columns="d r fee prem iv K".split()).set_index("d")
def fore(A, H=32):
    """Price-based forecast of the next H hours' yearly volatility: hourly squares over 6, 24, 120, 480 hours; refitted each January (first June 2020 Bitcoin, Jan 2020 not used)."""
    v = np.log(hourly(A).c).diff() ** 2; X = pd.DataFrame({n: v.rolling(n).mean() for n in (6, 24, 120, 480)}); X["y"] = v.rolling(H).mean().shift(-H); X = np.log(X[X.index.hour == 0] + 1e-9); o = pd.Series(np.nan, X.index)
    for y in range(2020, 2026): cut = pd.Timestamp(f"{y}-01-01"); tr = X[X.index < cut - (H // 24 + 1) * D].dropna(); te = X[X.index.year == y].iloc[:, :4].dropna(); Z = np.c_[np.ones(len(tr)), tr.iloc[:, :4]]; q = np.linalg.lstsq(Z, tr.y, rcond=None)[0]; e2 = (tr.y - Z @ q).var(); o[te.index] = np.exp(np.c_[np.ones(len(te)), te] @ q / 2 + e2 / 8)
    return o * 8760 ** .5
def daily(x, take, a="2020-01-02", z="2025-06-30"): return (x.r * take).reindex(pd.date_range(max(pd.Timestamp(a), x.index[0]), z)).fillna(0)
def describe(s, tr=None, trades=None): m = mean_se(s, 60); return dict(first=str(s.index[0])[:10], per_year_pct=36500 * m["gain"], se=36500 * m["se"], p=m["p"], sharpe=b.sharpe(s), worst_day_pct=100 * float(s.min()), worst_fall_pct=100 * float((s.cumsum() - s.cumsum().cummax()).min()), by_year={int(y): round(100 * float(g.sum()), 1) for y, g in s.groupby(s.index.year)}, link_with_mint=float(b.mint().best.reindex(s.index).corr(s))) | (dict(poker=b.expected_value(trades)) if trades is not None else {})
def gate(A, x, f=None): q = (fore(A) if f is None else f); q = q.reindex(x.index - D); q.index = x.index; return q
def run_day(code, build, second, ref):
    """build(cm, late, old) -> daily series of the primary; second: dict of other series."""
    s = build(1., 0, False); r, n = stream(s, build(2., 0, False), build(1., 1, False), ref=ref); r["poker"] = None; o = dict(real=r, alone=describe(s), half_cost=describe(build(.5, 0, False)), old_cost_guess=describe(build(1., 0, True)), no_cost=describe(build(0., 0, False)), others={k: describe(v) for k, v in second.items()}); n.to_frame("r").to_parquet(f"{OUT}/{code}.parquet"); return o
def pr(code, o): save(code, o); print("##", code); show(o["real"], "eq_pp", "se", "lo", "hi", "raw_pp", "x2cost_pp", "late_pp", "without_best_year_pp", "worst_fall_mint", "worst_fall_new", "capital_share", "window"); [print("  ", k, {a: (round(v[a], 3) if isinstance(v[a], float) else v[a]) for a in v if a not in ("first",)}) for k, v in [(q, o[q]) for q in ("alone", "half_cost", "old_cost_guess", "no_cost") if q in o] + list(o.get("others", {}).items())]; print({k: v for k, v in b.clean(o).items() if k not in ("real", "alone", "half_cost", "old_cost_guess", "no_cost", "others")}, flush=True)
def dear():
    F = {A: fore(A) for A in VP}
    def one(A, cm=1., late=0, old=False, always=False): x = day_book(A, .10, -1, cm, old); return daily(x, 1. if always else (x.iv.shift(late) / gate(A, x, F[A]).shift(late) > 1).astype(float))
    def both(cm=1., late=0, old=False): return pd.concat([one("BTC", cm, late, old), one("ETH", cm, late, old)], axis=1).mean(axis=1)
    o = run_day("DEAR-OPTIONS", both, {"Bitcoin": one("BTC"), "Ethereum": one("ETH"), "Bitcoin every day": one("BTC", always=True), "Ethereum every day": one("ETH", always=True), "Bitcoin from 2023": one("BTC")["2023":], "exam part of the old study: both from 2023": both()["2023":]}, pd.concat([one(A, always=True) for A in VP], axis=1).mean(axis=1)); T = [(lambda x: x.r[(x.iv / gate(A, x, F[A]) > 1)])(day_book(A)) for A in VP]; o["real"]["poker"] = b.expected_value(np.concatenate(T)); o["cost_a_trade_pct"] = {A: [100 * float(day_book(A).fee.mean()), 100 * float(day_book(A, old=True).fee.mean())] for A in VP}; pr("DEAR-OPTIONS", o)
def buy():
    F = {A: fore(A) for A in VP}
    def one(A, cm=1., late=0, old=False, always=False): x = day_book(A, 0, 1, cm, old); g = gate(A, x, F[A]).shift(late); return daily(x, 1. if always else (g > x.iv.shift(late) + 2 * VP[A]["d_buy"] / 100).astype(float))
    x = day_book("BTC", 0, 1); g = gate("BTC", x, F["BTC"]) > x.iv + 2 * VP["BTC"]["d_buy"] / 100; o = run_day("VO-BUY", lambda c, l, q: one("BTC", c, l, q), {"Ethereum": one("ETH"), "Bitcoin every day": one("BTC", always=True), "Ethereum every day": one("ETH", always=True), "Bitcoin hedged hourly": hedged("BTC", F["BTC"]), "Ethereum hedged hourly": hedged("ETH", F["ETH"])}, one("BTC", always=True)); o["real"]["poker"] = b.expected_value(x.r[g]); o["result_as_pct_of_premium"] = mean_se((x.r / x.prem)[g], 10); o["share_of_days_bought"] = float(g.mean()); pr("VO-BUY", o)
def hedged(A, f, cost=.0005):
    x = day_book(A, 0, 1); g = gate(A, x, f) > x.iv + 2 * VP[A]["d_buy"] / 100; h = hourly(A).c; Z = settle(A); O = {}
    for d in x.index[g]:
        t0 = d - D; px = h.reindex(pd.date_range(t0, t0 + pd.Timedelta(hours=31), freq="h")).ffill().values; px = np.r_[px, Z[d]]; T = np.arange(32, 0, -1) / 8760; K, v = x.K[d], x.iv[d]; dl = -(bs(px[:-1], K, T, v, "C")[1] + bs(px[:-1], K, T, v, "P")[1]); O[d] = x.r[d] + (dl * np.diff(px)).sum() / px[0] - cost * np.abs(np.diff(np.r_[0, dl, 0])).sum()
    return pd.Series(O).reindex(pd.date_range("2020-01-02", "2025-06-30")).fillna(0)
def fcst():
    F = {A: fore(A) for A in VP}; R, S_ = {}, {}
    for A in VP:
        v = np.log(hourly(A).c).diff() ** 2; y = (v.rolling(32).mean().shift(-32) * 8760); y = y[y.index.hour == 0]; x = day_book(A, 0, 1); iv = pd.Series(x.iv.values, x.index - D); k = iv.index.intersection(F[A].dropna().index); k = k[y.reindex(k).notna()]; f, q, y = F[A][k] ** 2, iv[k] ** 2, y[k]; qc = level(q, y, 2); fc = level(f, y, 2); r, _ = cmpf(y, qc, fc, cuts=("2022-01-01", "2024-01-01")); R[A] = r; j = pd.DataFrame(dict(y=np.log(y), f=np.log(f), q=np.log(q))).dropna(); B_ = np.linalg.lstsq(np.c_[np.ones(len(j)), j[["f", "q"]]], j.y, rcond=None)[0]; S_[A] = dict(rank_link_forecast=float(j.y.corr(j.f, method="spearman")), rank_link_option=float(j.y.corr(j.q, method="spearman")), weight_forecast=B_[1], weight_option=B_[2], raw_option_gain_over_forecast=float((ql(y, f) - ql(y, q)).mean()))
    def both(A, cm=1., late=0, old=False): a, c = day_book(A, 0, 1, cm, old), day_book(A, .10, -1, cm, old); ga, gc = gate(A, a, F[A]).shift(late), gate(A, c, F[A]).shift(late); return (daily(a, (ga > a.iv.shift(late)).astype(float)) + daily(c, (gc < c.iv.shift(late)).astype(float)))
    o = run_day("VO-FCST", lambda c, l, q: both("BTC", c, l, q), {"Ethereum": both("ETH")}, daily(day_book("BTC", .10, -1), 1.)); o["rec"] = R["BTC"]; o["rec_eth"] = R["ETH"]; o["compare"] = S_; pr("VO-FCST", o)
# ------------------------------------------------------------------ one-month options
def month_load(A):
    m = pd.read_parquet(f"{VR}/mi1/{A}_monthly.parquet"); n = m.name.str.split("-", expand=True); m["K"], m["cp"] = n[2].astype(float), n[3]; m["ex"] = pd.to_datetime(n[1], format="%d%b%y") + pd.Timedelta(hours=8); m["u"] = pd.to_datetime(m.t, unit="ms") + pd.Timedelta(hours=1); h = hourly(A).c; m["S"] = h.reindex(m.u).values; m["T"] = (m.ex - m.u) / (365 * D); m = m[m["T"] > 0]; m["v0"] = biv((m.c * m.S).values, m.S.values, m.K.values, m["T"].values, m.cp.values); return m.dropna(subset=["v0"]), h
def wmed(q): q = q.sort_values("v0"); w = q.v.cumsum().values; return q.v0.values[np.searchsorted(w, w[-1] / 2)]
def atm_series(A):
    f = f"{VR}/skew_{A}.csv"; return pd.read_csv(f, index_col=0, parse_dates=True).atm.dropna() if os.path.exists(f) else pd.Series(dtype=float)
_C = {}
def month_book(A, side=-1, wing=2., hedge=True, cm=1., old=False):
    """As _month_book; costs are a straight multiple, so each book is priced twice (free and at 1x) and scaled."""
    if cm in (0., 1.): return _month_book(A, side, wing, hedge, cm, old)
    a, c = _month_book(A, side, wing, hedge, 0., old), _month_book(A, side, wing, hedge, 1., old); R = c[0].copy(); R["pnl"] = a[0].pnl + cm * (c[0].pnl - a[0].pnl); R["cost"] = cm * c[0].cost; return R, a[1] + cm * (c[1] - a[1]), c[2]
def _month_book(A, side, wing, hedge, cm, old):
    """Entered at the midnight after each monthly expiry at volatility traded that day (09:00 to 16:00), held to the next one. Returns cycles and the daily results, share of the coin's price at entry."""
    key = (A, side, wing, hedge, cm, old)
    if key in _C: return _C[key]
    if A not in _C: _C[A] = month_load(A) + (settle(A), atm_series(A))
    m, h, Z, atm = _C[A]; R, Dd = [], {}
    for e, g in m.groupby("key"):
        if e < "2018-03-30": continue
        t0 = pd.Timestamp(e) + D; ex = g.ex.iloc[0]; s0 = h.get(t0); T = (ex - t0) / (365 * D); E = ex.normalize()
        if s0 is None or E not in Z.index: continue
        q = g.groupby(["K", "cp"])[["v0", "v"]].apply(wmed).unstack("cp").reindex(columns=["C", "P"]); a = q.dropna(); a = a[np.abs(np.log(a.index.values / s0)) < .05]
        if not len(a): R.append(dict(entry=e, skipped="no pair")); continue
        K = a.index[np.argmin(np.abs(np.log(a.index.values / s0)))]; c, p = bs(s0, K, T, a.C[K], "C")[0], bs(s0, K, T, a.P[K], "P")[0]; F = K + float(c - p); st_ = float(c + p); va = float(biv(np.array([st_ / 2 + max(F - K, 0) / 2 - max(K - F, 0) / 2]), np.array([F]), np.array([K]), np.array([T]), np.array(["C"]))[0]); va = (a.C[K] + a.P[K]) / 2 if va != va else va; ks, cps, qty, vm, hs = [K, K], ["C", "P"], [side, side], [va, va], [VP[A]["m_atm"]] * 2
        if wing:
            ok = True
            for cp, sg in (("C", 1), ("P", -1)):
                x = q[cp].dropna(); d = (x.index.values - s0) * sg; k = d >= .6 * st_
                if not k.any(): ok = False; break
                j = np.flatnonzero(k)[np.argmin(np.abs(d[k] - wing * st_))]; ks.append(x.index[j]); cps.append(cp); qty.append(-side); vm.append(float(x.iloc[j])); hs.append(VP[A]["m_wing"])
            if not ok: R.append(dict(entry=e, skipped="no wing")); continue
        ks, cps, qty, vm = np.array(ks), np.array(cps), np.array(qty, float), np.array(vm); hs = np.array(hs) if not old else np.array([.5, .5, 1., 1.][:len(ks)]) * (1 if e >= "2022" else 2); px, dl, vg = bs(F, ks, T, vm, cps); cost = cm * float((hs * vg).sum() + s0 * FEE(px / s0).sum()); w = np.where(cps == "C", 1, -1); ST = float(Z[E]); pay = np.maximum(w * (ST - ks), 0); dfee = cm * float(np.minimum(.00015 * ST, .125 * pay).sum())
        ts = pd.date_range(t0, ex, freq="D"); pos = hp = hc = 0.; prev = s0; V = []
        for t in ts:
            s = float(h[t]); tau = max((ex - t) / (365 * D), 1e-6); f = s * (1 + (F / s0 - 1) * tau / T); hp += pos * (s - prev); v = atm.get(t, np.nan); vt = np.clip(vm * (v / va if v == v and tau > 5 / 365 else 1.), .05, 5); y = bs(f, ks, tau, vt, cps)[0]; dl = bs(f, ks, tau, vm, cps)[1]; V.append(float((qty * (y - px)).sum()) - cost + hp - hc); new = -float((qty * dl).sum()) if hedge else 0.; hc += cm * .0005 * abs(new - pos) * s; pos, prev = new, s
        hp += pos * (ST - prev); hc += cm * .0005 * abs(pos) * ST; tot = float((qty * (pay - px)).sum()) - cost - dfee + hp - hc; x = np.r_[0, V[1:], tot]; x[0] = 0; days = list(ts[:-1]) + [E]; dd_ = np.diff(np.r_[0, V[1:], tot]) / s0
        for t, z_ in zip(days, dd_): Dd[t.normalize()] = Dd.get(t.normalize(), 0) + z_
        ml = (max(ks[2] - K, K - ks[3]) - abs(float((qty * px).sum()))) / s0 if wing else np.nan; r = np.log(h[t0:ex]).diff(); R.append(dict(entry=e, expiry=str(E)[:10], iv=va, rv=float(np.sqrt((r ** 2).sum() / T)), pnl=tot / s0, cost=(cost + dfee + hc) / s0, max_loss=ml, worst_mark=min(V + [tot]) / s0, premium=st_ / s0))
    R = pd.DataFrame(R); sk = R[R.pnl.isna()]; R = R.dropna(subset=["pnl"]).reset_index(drop=True); s = pd.Series(Dd).sort_index(); s = s.reindex(pd.date_range(s.index[0], "2025-06-30")).fillna(0); s = s[s.index < END]; _C[key] = (R, s, len(sk)); return _C[key]
def har21(A, h=21):
    """The frozen model of the old studies (V2 range-HAR): line of the mean size of the next h daily moves on the daily range of 1, 5 and 22 days, expanding, 250 days first; x root(pi/2)."""
    if A == "BTC": d = store("y_btc").set_index("t")[["high", "low", "close"]].astype(float)
    else: r = json.load(open(f"{RAW}/k5/y_ETH-USD.json"))["chart"]["result"][0]; q = r["indicators"]["quote"][0]; d = pd.DataFrame({k: q[k] for k in ("high", "low", "close")}, pd.to_datetime(r["timestamp"], unit="s").normalize()); d = d[~d.index.duplicated()]
    d = d[d.index < END].dropna(); d["r"] = np.log(d.close).diff(); d["x"] = np.sqrt(np.log(d.high / d.low) ** 2 / (4 * np.log(2))); d = d[d.x > 0].dropna(); n = len(d); Z = np.c_[np.ones(n), d.x, d.x.rolling(5).mean(), d.x.rolling(22).mean()]; y = d.r.abs().rolling(h).mean().shift(-h).values; g = np.isfinite(Z).all(1); f = np.full(n, np.nan)
    q = None
    for t in range(21 + 250 + h, n):
        if q is None or t % 5 == 0: tr = np.flatnonzero(g[:t - h + 1]); q = np.linalg.lstsq(Z[tr], y[tr], rcond=None)[0]
        f[t] = max(Z[t] @ q, 1e-4)
    return pd.Series(f, d.index) * (np.pi / 2 * 365) ** .5
def veto_days(A, R, late=0): f = har21(A).reindex(pd.to_datetime(R.entry) - (1 + late) * D).values; return f > R.iv.values, np.isfinite(f)
def pick(A, side=-1, wing=2., hedge=True, cm=1., old=False, veto=None, late=0):
    """Daily results with cycles left out: veto 'skip' = leave out when the forecast is above implied; 'only' = take only those."""
    R, s, _ = month_book(A, side, wing, hedge, cm, old)
    if veto is None: return s, R
    v, ok = veto_days(A, R, late); keep = (~v if veto == "skip" else v) & ok; s = s.copy()
    for (_, r), k in zip(R.iterrows(), keep):
        if not k: s[pd.Timestamp(r.entry) + D:pd.Timestamp(r.expiry)] = 0.
    R = R.assign(kept=keep, known=ok); a = pd.Timestamp(R.entry[ok].iloc[0]) + D; return s[a:], R
def cyc(R, k=None):
    x = R.pnl if k is None else R.pnl[k]; R = R if k is None else R[k]; m = mean_se(x, 3); return dict(cycles=len(x), mean_pct=100 * m["gain"], se=100 * m["se"], p=m["p"], implied=float(R.iv.mean()), realised=float(R.rv.mean()), cost_pct=100 * float(R.cost.mean()), worst_pct=100 * float(x.min()))
def run_month(code, f, trades, extra, second, ref): s = f(1., 0, False); r, n = stream(s, f(2., 0, False), f(1., 1, False), ref=ref); r["poker"] = b.expected_value(trades); n.to_frame("r").to_parquet(f"{OUT}/{code}.parquet"); pr(code, dict(real=r, alone=describe(s), half_cost=describe(f(.5, 0, False)), old_cost_guess=describe(f(1., 0, True)), no_cost=describe(f(0., 0, False)), others={k: describe(v) for k, v in second.items()}, **extra))
eras = lambda R: {k: cyc(R[(R.entry >= a) & (R.entry < z)].reset_index(drop=True)) for k, a, z in (("to Feb 2021", "2018", "2021-03"), ("Mar 2021 to 2022", "2021-03", "2023"), ("2023 on", "2023", "2026"))}
def d1(): R = month_book("BTC")[0]; run_month("MI1-D1", lambda c, l, o: pick("BTC", cm=c, old=o)[0].shift(l).fillna(0), R.pnl, dict(cycles=cyc(R), eras=eras(R), old_costs=cyc(month_book("BTC", old=True)[0]), eth_cycles=cyc(month_book("ETH")[0]), eth_eras=eras(month_book("ETH")[0]), skipped=month_book("BTC")[2]), {"Ethereum": pick("ETH")[0], "Bitcoin from March 2021": pick("BTC")[0]["2021-03":]}, pick("BTC")[0])
def d2():
    O = {}
    for A in ("ETH", "BTC"):
        _, R = pick(A, veto="skip"); q = R[R.known].reset_index(drop=True); x = np.where(q.kept, 0., -q.pnl); m = mean_se(x, 3); O[A] = dict(cycles=len(q), left_out=int((~q.kept).sum()), kept_mean_pct=100 * float(q.pnl[q.kept].mean()), left_out_mean_pct=100 * float(q.pnl[~q.kept].mean()), veto_value_pct_a_cycle=100 * m["gain"], se=100 * m["se"], p=m["p"], rank_link=b.link(np.log(q.iv / har21(A).reindex(pd.to_datetime(q.entry) - D).values), q.pnl, L=3))
    _, R = pick("ETH", veto="skip"); run_month("MI1-D2", lambda c, l, o: pick("ETH", cm=c, old=o, veto="skip", late=l)[0], R.pnl[R.kept], dict(veto=O), {"Bitcoin with veto": pick("BTC", veto="skip")[0], "Ethereum always": pick("ETH")[0]}, pick("ETH")[0])
def sell():
    k = dict(hedge=False, veto="skip"); f = lambda c, l, o: pd.concat([pick(A, cm=c, old=o, late=l, **k)[0] for A in VP], axis=1).mean(axis=1); T = pd.concat([(lambda R: R.pnl[R.kept])(pick(A, **k)[1]) for A in VP]); al = pd.concat([pick(A, hedge=False)[0] for A in VP], axis=1).mean(axis=1); run_month("VO-SELL", f, T, dict(by_coin={A: cyc(month_book(A, hedge=False)[0]) for A in VP}, by_coin_kept={A: (lambda R: cyc(R, R.kept))(pick(A, **k)[1]) for A in VP}), {"always": al, "Bitcoin with veto": pick("BTC", **k)[0], "Ethereum with veto": pick("ETH", **k)[0]}, al)
def dvolbuy():
    k = dict(side=1, wing=0, veto="only"); R = pick("BTC", **k)[1]; I = {}
    for m in IV:     # index level: buy variance for 21 sessions when the HAR forecast is above the index (one day late)
        d = anymkt(m); iv = implied(m).reindex(d.index).ffill(limit=3).shift(1); f = wf(base_x(d), np.sqrt(target(d, 21)), 21) * 252 ** .5; rv = np.sqrt((d.r ** 2).rolling(21).mean().shift(-21) * 252); g = pd.DataFrame(dict(x=((np.minimum(rv, 2.5 * iv) ** 2 - iv ** 2) / (2 * iv) * 100), on=f > iv, ok=f.notna())).dropna(); g = g[g.ok]; I[m] = (g.x.where(g.on)).dropna()
    z = pd.DataFrame(I).mean(axis=1).dropna(); e = mean_se(z, 63); run_month("VO-DVOL", lambda c, l, o: pick("BTC", cm=c, old=o, late=l, **k)[0], R.pnl[R.kept], dict(cycles=cyc(R, R.kept), always_bought=cyc(month_book("BTC", 1, 0)[0]), index_level_points=dict(gain=e["gain"], se=e["se"], markets=len(I), better=int(sum(v.mean() > 0 for v in I.values())), gold=float(I["GLD"].mean()), each={m: round(float(v.mean()), 2) for m, v in I.items()})), {"Ethereum": pick("ETH", **k)[0], "Bitcoin always bought": pick("BTC", 1, 0)[0]}, pick("BTC", 1, 0)[0])
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
