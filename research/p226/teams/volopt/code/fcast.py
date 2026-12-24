"""Forecast entries. usage: fcast.py <entry function names...>. Each saves out/<code>.json (numbers) and the account series; entries.py turns them into entry files."""
from vl import *
REL = releases(); EVD = {k: set(q.t.dt.normalize()) for k, q in REL.groupby("k")}; ALL = set().union(*EVD.values()); FIVE = ["SPY", "TLT", "SLV", "6E=F", "6J=F"]
B, G = coin("BTC"), gold()
def keep(code, r, n): n.to_frame("r").to_parquet(f"{OUT}/{code}.parquet"); return r
def nxt(d):
    """Date of the next row (Bitcoin: next day; markets: next session, next weekday at the end)."""
    i = d.index.to_series().shift(-1); i.iloc[-1] = d.index[-1] + (D if (d.index.dayofweek >= 5).any() else pd.offsets.BDay(1)); return pd.DatetimeIndex(i)
def isev(ix, S=ALL): return np.array([t in S for t in ix], float)
def since(d, S=ALL, k=5):
    """Rows whose next day is day 1..k after a release (release day itself not counted)."""
    e = isev(nxt(d), S) > 0; n = len(e); o = np.zeros(n, bool)
    for j in range(1, k + 1): o[j:] |= e[:-j]
    return o & ~e
def two(fb, fg): """Average record of Bitcoin and gold: equal weights, errors treated as separate."""; g = (fb["gain"] + fg["gain"]) / 2; s = (fb["se"] ** 2 + fg["se"] ** 2) ** .5 / 2; return dict(gain=g, se=s, p=float(st.norm.sf(g / s)), n=fb["n"] + fg["n"], periods=[dict(name=f"{nm} {q['name']}", value=q["value"], se=q["se"]) for nm, f in (("Bitcoin", fb), ("gold", fg)) for q in f["periods"]])
def pack(code, rec, real, n, **k): keep(code, real, n); r = save(code, dict(rec=rec, real=real, **k)); print("##", code, {a: round(rec[a], 5) for a in ("gain", "se", "p")}, [(q["name"], round(q["value"], 4), round(q["se"], 4)) for q in rec.get("periods", [])]); show(real); print({a: v for a, v in b.clean(k).items()}, flush=True); return r
# ---------------------------------------------------------------- S4
def s4():
    f = {}; R = {}; U = {}
    for nm, d in (("btc", B), ("gold", G)): y = target(d); f0, f1 = ewma(d), wf(base_x(d), y); R[nm], _ = cmpf(y, level(f0, y), f1); f[nm] = mult(f0, f1); U[nm] = risk_use(d, f0, f1)
    real, n = money(f["btc"], f["gold"], start=b.START); parts = {k: money(**{a: f[k]}, start=b.START)[0] for k, a in (("btc", "mb"), ("gold", "mg"))}
    # what the scaling MINT already has is worth: MINT against the same rule at constant size when in
    M = b.mint(); q = {}
    for a, d, T, ppy in (("btc", B, .40, 365), ("gold", G, .12, 252)):      # MINT's own size formula divided out, so the share of the four books that is in stays; same average holding
        z = np.minimum(T / np.sqrt(ewma(d) * ppy), .85); z = z.shift(1, freq="D") if a == "btc" else book(z, 2); z = z.reindex(M.index).ffill().bfill(); h = M["h_" + a]; on = h > 1e-9; c = h[on].mean() / (h / z)[on].mean(); q[a] = (c / z).clip(0, 5)
    flat = M.best.copy()
    for a in ("btc", "gold"): h = M["h_" + a]; w = (h * q[a]).clip(upper=.85).fillna(0); flat += .5 * M[a] * ((w / h.where(h > 1e-9)).fillna(1) - 1)
    already = b.gain(flat, M.best); parts2 = {}
    for a in ("btc", "gold"): h = M["h_" + a]; w = (h * q[a]).clip(upper=.85).fillna(0); one = M.best + .5 * M[a] * ((w / h.where(h > 1e-9)).fillna(1) - 1); parts2[a] = b.gain(one, M.best)["gain"]
    already["by_half"] = parts2; already["by_period"] = {f"{x}-{z}": [b.gain(flat[x:z], M.best[x:z])[k] for k in ("gain", "se")] for x, z in (("2015", "2018"), ("2019", "2021"), ("2022", "2025"))}; already["sharpe"] = [b.sharpe(flat), b.sharpe(M.best)]
    # about 150 markets, always long: risk target against the same average size
    P, Sg = {}, {}
    for m in names():
        d = mkt(m)
        if len(d) < 1500: continue
        s = np.sqrt(ewma(d)); w = (s.expanding(250).median().shift(1) / s).clip(upper=2).shift(2); r = np.expm1(d.r); k = w.notna(); w, r = w[k], r[k]; x = w * r - w.diff().abs().fillna(0) * .0005; tw = w.expanding(60).mean().shift(1).fillna(1.); y_ = tw * r; vol = y_.std(); P[m] = (x / x.std() - y_ / vol); Sg[m] = 252 ** .5 * (x.mean() / x.std() - y_.mean() / vol)
    X = pd.DataFrame(P)["1990":]; z = X.mean(axis=1); e = mean_se(z, 60); per = {}
    for a, c in (("1990", "1999"), ("2000", "2009"), ("2010", "2019"), ("2020", "2025")): q_ = mean_se(z[a:c], 60); per[f"{a}-{c}"] = [q_["gain"] * 252 ** .5, q_["se"] * 252 ** .5]
    pack("S4-VOLTGT", two(R["btc"], R["gold"]), real, n, parts={k: [v["eq_pp"], v["se"]] for k, v in parts.items()}, risk=U, scaling_mint_already_has=already, panel=dict(markets=len(P), sharpe_gain=e["gain"] * 252 ** .5, se=e["se"] * 252 ** .5, better=int(sum(v > 0 for v in Sg.values())), periods=per))
# ---------------------------------------------------------------- release days
def ev_f(d): y = target(d); X = base_x(d); f0 = wf(X, y); X["ev"] = isev(nxt(d)); return y, f0, wf(X, y)
def s6():
    R, F, U = {}, {}, {}
    for nm, d in (("btc", B), ("gold", G)): y, f0, f1 = ev_f(d); R[nm], _ = cmpf(y, f0, f1); F[nm] = mult(f0, f1); e = isev(nxt(d)) > 0; q = (ql(y, f0) - ql(y, f1))[e].dropna(); R[nm]["on_release_days"] = mean_se(q, 6); U[nm] = risk_use(d, f0, f1); U[nm]["size_on_release_days"] = float(F[nm].reindex(d.index)[e].mean())
    O = {}
    for m in FIVE: y, f0, f1 = ev_f(anymkt(m)); O[m] = (ql(y, f0) - ql(y, f1)).dropna()
    p, _ = pool(O); real, n = money(F["btc"], F["gold"], lb=1, lg=1, start=b.START); pack("S6-H5", two(R["btc"], R["gold"]), real, n, on_release_days={k: v["on_release_days"] for k, v in R.items()}, others=p, each={m: float(v.mean()) for m, v in O.items()}, risk=U)
def ratio(z2, flag, h=1, m=30):
    """Expanding ratio of squared standardised results on flagged rows to the rest, known before each row."""
    f = np.asarray(flag, bool); a = z2.where(f).shift(h); c = z2.where(~f).shift(h); r = a.expanding().mean() / c.expanding().mean(); return r.where(a.expanding().count() >= m).fillna(1.)
LEV = np.array([.05, .25, .5, .75, .95])
def pin(y, s, z):
    """Range score (average over 5 marks) for a range = scale s x past marks of z."""
    q = np.c_[[z.shift(1).expanding(250).quantile(t) for t in LEV]].T * s.values[:, None]; e = y.values[:, None] - q; return pd.Series(np.where(e >= 0, LEV * e, (LEV - 1) * e).mean(1) / s.values, y.index), pd.DataFrame(q, y.index)
def widen(d, flag, post=False):
    y = target(d); f0 = wf(base_x(d), y); f0 = f0; s0 = np.sqrt(f0); r1 = d.r.shift(-1); z = r1 / s0; k = ratio(z ** 2, flag); s1 = s0 * np.where(flag, np.sqrt(k), 1.); a, qa = pin(r1, s0, z); c, qc = pin(r1, s1, z); c = c * s1 / s0; g = (a - c)[flag].dropna(); base = float(a[flag].mean()); cov = lambda q: float(((r1 >= q[0]) & (r1 <= q[4]))[flag & q[0].notna().values].mean())
    return g / base, k, pd.Series(np.where(flag, 1 / np.sqrt(k), 1.), d.index), dict(coverage90_before=cov(qa), coverage90_after=cov(qc), ratio_now=float(k.iloc[-1]), events=len(g)), mean_se((ql(y, f0) - ql(y, f0 * np.where(flag, k, 1.)))[flag].dropna(), 12)
def rec_ev(g, L=6): r = mean_se(g, L); h = len(g) // 3; r["periods"] = [dict(name=f"{q.index[0].year}-{q.index[-1].year}", value=mean_se(q, L)["gain"], se=mean_se(q, L)["se"]) for q in (g[:h], g[h:2 * h], g[2 * h:])]; return r
def mag(code, fl, L, lag):
    R, F, I, Q = {}, {}, {}, {}
    for nm, d in (("btc", B), ("gold", G)): g, k, m, i, q = widen(d, fl(d)); R[nm] = rec_ev(g, L); F[nm] = m; I[nm] = i; Q[nm] = q
    O = {m: widen(anymkt(m), fl(anymkt(m)))[0] for m in FIVE}; p, _ = pool(O); real, n = money(F["btc"], F["gold"], lb=1, lg=lag, start=b.START); pack(code, two(R["btc"], R["gold"]), real, n, info=I, qlike_on_those_days=Q, others=p, each={m: float(v.mean()) for m, v in O.items()})
def mag_event(): mag("MAG-EVENT", lambda d: isev(nxt(d)) > 0, 6, 1)
def mag_post(): mag("MAG-POST", lambda d: since(d), 30, 1)
# ---------------------------------------------------------------- after a release: V2-M and ANT-AFTER
Y2 = store("f_dgs2_lh"); Y2 = pd.Series(pd.to_numeric(Y2[[c for c in Y2.columns if c not in ("t", "available_at")][0]], errors="coerce").values, Y2.t).dropna()
def after(d, kind):
    """Rows = release days (value known at that day's end). y = mean volatility of the next 5 days; fits use past releases only."""
    y = target(d, 5); X = base_x(d); s = np.sqrt(d.v.rolling(22).mean().shift(1)); T = {k: isev(d.index, EVD[k]) for k in EVD}; e = isev(d.index) > 0; ok = e.copy(); dy = Y2.diff().abs().reindex(d.index); X0 = X.copy(); X1 = X.copy()
    if kind == "size": X1["react"] = (d.r.abs() / s).clip(upper=5); X1["cpi"], X1["fomc"] = T["cpi"], T["fomc"]
    elif kind == "surprise": X1["sur"] = (dy / dy.shift(1).rolling(250, min_periods=60).mean()).clip(upper=6)
    q = e & X1.notna().all(axis=1).values & np.isfinite(y.values); yq, a, c = y[e], X0[e], X1[e]; k = c.notna().all(axis=1); yq, a, c = yq[k], a[k], c[k]; f0, f1 = wf(a, yq, h=1, first=60, step=1), wf(c, yq, h=1, first=60, step=1); return yq, f0, f1, c
def aft(code, kind, extra=None):
    R, F, C = {}, {}, {}
    for nm, d in (("btc", B), ("gold", G)):
        y, f0, f1, X = after(d, kind); x = (ql(y, f0) - ql(y, f1)).dropna(); R[nm] = rec_ev(x); m = mult(f0, f1); full = pd.Series(np.nan, d.index); full[m.index] = m; full = full.ffill(limit=4).fillna(1.); F[nm] = full; col = "react" if kind == "size" else "sur"; C[nm] = dict(events=len(x), raw_link=b.link(X[col], np.log(y), L=6), link_beyond_base=b.link(X[col].reindex(f0.dropna().index), np.log(y / f0).dropna(), L=6))
    O = {}
    for m in FIVE: y, f0, f1, X = after(anymkt(m), kind); O[m] = (ql(y, f0) - ql(y, f1)).dropna()
    p = mean_se(pd.DataFrame(O).mean(axis=1).dropna(), 6); p["better"] = int(sum(v.mean() > 0 for v in O.values())); real, n = money(F["btc"], F["gold"], start=b.START); pack(code, two(R["btc"], R["gold"]), real, n, links=C, others=p, each={m: float(v.mean()) for m, v in O.items()}, **(extra or {}))
def v2m(): aft("V2-M", "size")
def ant():
    x = {}
    for nm, d in (("btc", B), ("gold", G)):
        f = pd.read_csv(f"/tmp/work/volopt/old/egg5ej/research/hybrid/anticipation/out/features_{nm}.csv", index_col=0, parse_dates=True); f = f[f.index < END]; z = f[["surprise_cpi", "surprise_core", "surprise_nfp", "surprise_fomc"]].abs().max(axis=1).dropna(); q = pd.Series(z.values, pd.DatetimeIndex(z.index) - D); q = q[~q.index.duplicated()]; y = target(d, 5); y0 = d.v.rolling(22).mean(); j = q.index.intersection(d.index); x[nm] = dict(b.link(q[j], np.log(y / y0)[j], L=6))
    aft("ANT-AFTER", "surprise", dict(original_surprise_numbers=x))
# ---------------------------------------------------------------- HYBD-TYPE
def hybd():
    h = hourly("BTC").c; r2 = np.log(h).diff() ** 2; T = REL[REL.t >= "2015-10-01"].copy(); rows = []
    for t, k in T.values:
        e = pd.Timestamp(t).ceil("h"); hrs = [e] if pd.Timestamp(t).minute == 0 else [e, e + pd.Timedelta(hours=1)]; hrs = [pd.Timestamp(t).floor("h") + pd.Timedelta(hours=1)]; w = r2.reindex(hrs).sum(); p = [r2.reindex([q - j * D for q in hrs]).sum() for j in range(1, 60) if (hrs[0] - j * D).dayofweek < 5 and (hrs[0] - j * D).normalize() not in ALL][:20]; rows.append((pd.Timestamp(t), k, w, np.mean(p)))
    q = pd.DataFrame(rows, columns=["t", "k", "w", "s"]).set_index("t"); q = q[(q.w > 0) & (q.s > 0)]; q["z"] = q.w / q.s; one = q.z.shift(1).expanding(20).mean(); typ = q.groupby("k").z.transform(lambda z: z.shift(1).expanding(10).mean()); k = one.notna() & typ.notna(); x = (ql(q.z, one) - ql(q.z, typ))[k]; none = (ql(q.z, q.z.shift(1).expanding(20).mean() * 0 + 1) - ql(q.z, one))[k]; rec = rec_ev(x); st_ = {a: dict(n=len(g), mean_ratio=float(g.z.mean()), median_ratio=float(g.z.median())) for a, g in q.groupby("k")}
    # daily: one ratio against type ratios, in money and on other markets
    F, O, DD = {}, {}, {}
    for nm in ["btc", "gold", "SPY", "TLT", "SLV", "6E=F"]:
        d = {"btc": B, "gold": G}.get(nm); d = anymkt(nm) if d is None else d; y = target(d); f0 = wf(base_x(d), y); u = y / f0; nx = nxt(d); e = isev(nx) > 0; k1 = ratio(u, e); k2 = k1.copy()
        for a in EVD: s_ = isev(nx, EVD[a]) > 0; k2 = k2.where(~s_, ratio(u.where(s_ | ~e), s_, m=20).where(lambda z: z != 1., k1))
        g = (ql(y, f0 * np.where(e, k1, 1)) - ql(y, f0 * np.where(e, k2, 1)))[e].dropna(); DD[nm] = mean_se(g, 6); O[nm] = {a: float(u[isev(nx, EVD[a]) > 0].mean() / u[~e].mean()) for a in EVD}
        if nm in ("btc", "gold"): F[nm] = pd.Series(np.where(e, np.sqrt(k1 / k2), 1.), d.index).clip(0, 2)
    real, n = money(F["btc"], F["gold"], lb=1, lg=1, start=b.START); pack("HYBD-TYPE", rec, real, n, release_hour=st_, one_ratio_against_none=mean_se(none, 6), daily_gain_of_types=DD, daily_ratios=O)
# ---------------------------------------------------------------- option indexes on other markets
def ivf(d, iv, h, lag=1): y = target(d, h); X = base_x(d); f0 = wf(X.assign(iv=1.).drop(columns="iv")[iv.reindex(d.index).ffill(limit=3).shift(lag).notna().values], y[iv.reindex(d.index).ffill(limit=3).shift(lag).notna().values], h); q = np.log(iv.reindex(d.index).ffill(limit=3).shift(lag)) * 2; k = q.notna().values; X["iv"] = q; return y[k], f0, wf(X[k], y[k], h)
def gvz(code, h):
    y, f0, f1 = ivf(G, implied("GLD"), h); rec, x = cmpf(y, f0, f1, cuts=("2013-01-01", "2017-01-01", "2021-01-01")); O = {}
    for m in IV:
        if m == "GLD": continue
        y_, a, c = ivf(anymkt(m), implied(m), h); O[m] = (ql(y_, a) - ql(y_, c)).dropna()
    p, _ = pool(O); m = mult(f0, f1); real, n = money(None, m, start=b.START); pack(code, rec, real, n, others=p, each={k: round(float(v.mean()), 4) for k, v in O.items()}, risk=risk_use(G, f0, f1), same_day_gvz=cmpf(*ivf(G, implied("GLD"), h, 0))[0]["gain"])
def vvgvz(): gvz("VV-GVZ", 1)
def maggvz(): gvz("MAG-GVZ", 5)
# ---------------------------------------------------------------- averages
def models(d):
    y = target(d); X = base_x(d); v = pd.DataFrame(dict(v1=d.v, v5=d.v.rolling(5).mean(), v22=d.v.rolling(22).mean())); e5 = d.v.ewm(alpha=1 - .5 ** .2, min_periods=30).mean(); lin = pd.Series(np.nan, d.index); n = len(d); Z = np.c_[np.ones(n), v.values]; Y = y.values; g = np.isfinite(Z).all(1) & np.isfinite(Y); w = 1 / v.v22.values ** 2
    for a in range(520, n, 21): tr = np.flatnonzero(g[:a]); q = np.sqrt(w[tr])[:, None]; B_ = np.linalg.lstsq(Z[tr] * q, Y[tr] * q[:, 0], rcond=None)[0]; lin.iloc[a:a + 21] = Z[a:a + 21] @ B_
    return y, pd.DataFrame(dict(today=level(ewma(d), y), fast=level(e5, y), har=wf(X, y), lin=np.maximum(lin, .1 * v.v22)))
def avg_best(d): y, F = models(d); F = F.dropna(); y = y[F.index]; a = np.exp(np.log(F).mean(axis=1)); L = F.apply(lambda f: ql(y, f)); c = L.shift(1).expanding(60).mean(); pick = c.fillna(0).values.argmin(1); best = pd.Series(F.values[np.arange(len(F)), pick], F.index); return y, best, a, F
def vvavg():
    R, F_, U, S = {}, {}, {}, {}
    for nm, d in (("btc", B), ("gold", G)): y, be, a, F = avg_best(d); R[nm], _ = cmpf(y, be, a); F_[nm] = mult(be, a); U[nm] = risk_use(d, be, a); S[nm] = {k: float(ql(y, F[k]).mean()) for k in F} | dict(best_so_far=float(ql(y, be).mean()), average=float(ql(y, a).mean()))
    O = {}
    for m in names():
        d = mkt(m)
        if len(d) < 1500 or m == "GLD": continue
        y, be, a, _ = avg_best(d); O[m] = (ql(y, be) - ql(y, a)).dropna()
    p, z = pool(O); p["periods"] = {f"{a}-{c}": [mean_se(z[a:c])[k] for k in ("gain", "se")] for a, c in (("1988", "1999"), ("2000", "2009"), ("2010", "2019"), ("2020", "2025"))}; real, n = money(F_["btc"], F_["gold"], start=b.START); pack("VV-AVG", two(R["btc"], R["gold"]), real, n, losses=S, others=p, risk=U)
# ---------------------------------------------------------------- funding, war risk
def v4v5():
    f = store("b_btc_funding_8h_v"); f = f.groupby(f.t.dt.normalize()).funding_rate_8h.mean() * 3 * 36500; d = B[B.index >= f.index[0]]; X = base_x(B).reindex(d.index); y = target(d); q = pd.DataFrame(dict(a=f.abs(), b=(f - f.shift(7)).abs())).reindex(d.index); q = np.log1p(q); k = q.notna().all(axis=1).values; y, X, q = y[k], X[k], q[k]; f0, f1 = wf(X, y, first=300), wf(X.join(q), y, first=300); Rb, _ = cmpf(y, f0, f1, cuts=("2022-07-01",)); mb = mult(f0, f1); Ub = risk_use(B.reindex(y.index), f0, f1)
    g = store("g_gpr_1d"); s = pd.Series(g.gprd.values, g.t); z = (s - s.shift(1).rolling(90).mean()) / s.shift(1).rolling(90).std(); av = pd.Series(z.values, g.available_at).groupby(level=0).last(); av = av[av.index < END]
    def gp(d): y = target(d); X = base_x(d); w = av.reindex(av.index.union(d.index)).ffill().reindex(d.index); k = w.notna().values; X1 = X.assign(g=w.clip(-3, 5)); return y[k], wf(X[k], y[k]), wf(X1[k], y[k])
    y, f0, f1 = gp(G); Rg, _ = cmpf(y, f0, f1); mg = mult(f0, f1); O = {}
    for m in ("CL=F", "SPY", "GC=F", "BNO"):
        try: a = gp(anymkt(m))
        except KeyError: continue
        O[m] = (ql(a[0], a[1]) - ql(a[0], a[2])).dropna()
    p, _ = pool(O); real, n = money(mb, mg, start=b.START); pack("V2-V4V5", two(Rb, Rg), real, n, others=p, each={m: float(v.mean()) for m, v in O.items()}, risk=dict(btc=Ub, gold=risk_use(G.reindex(y.index), f0, f1)))
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
