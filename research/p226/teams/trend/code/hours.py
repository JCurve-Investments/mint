"""Rules inside the day and parts already inside MINT. usage: hours.py ablate|split|waits|thirds"""
from tl import *
from tl import _sim, ewvol
from rules import replay, B_, G_, slim, full
def p1h():
    f = f"{TR}/btc1h.parquet"
    if not os.path.exists(f):
        z0 = pd.Timestamp("2017-08-17"); d = {pd.Timestamp(x[0], unit="s") + pd.Timedelta(hours=1): float(x[4]) for x in json.load(open(f"{b.RAW}/cb.json")) if pd.Timestamp(x[0], unit="s") < z0}      # as split1.hourly: candles after an exchange stop can start at odd minutes
        import csv, glob, io, zipfile
        for z in sorted(glob.glob(f"{b.RAW}/spot/BTCUSDT-1h-*.zip")):
            q = zipfile.ZipFile(z)
            for x in csv.reader(io.TextIOWrapper(q.open(q.namelist()[0]))):
                if x[0].isdigit(): t = pd.Timestamp(int(x[0]) // (10 ** 6 if len(x[0]) > 14 else 10 ** 3), unit="s"); d[t + pd.Timedelta(hours=1)] = float(x[4])
        s = pd.Series(d).sort_index()[:END].reindex(pd.date_range("2015-07-21", END, freq="h"), method="ffill"); s.to_frame("c").to_parquet(f)
    return pd.read_parquet(f).c
def acc(x, cost=1.): M = b.mint(); return M.best + .5 * (x - ref("btc", cost)[0]).reindex(M.index).fillna(0)
def ablation(without, note):
    """MINT against MINT without the part, same days."""
    M = b.mint().best; w = without.reindex(M.index).fillna(0); g = b.gain(w, M); yr = M.index.year; k = w.std() / M.std(); d = M * k - w; Y = {int(y): round(100 * float(d[yr == y].sum()), 2) for y in np.unique(yr)}; by = max(Y, key=Y.get); q = yr != by; return dict(what=note, gain_pp=g["gain"], **{x: g[x] for x in ("se", "lo", "hi", "p")}, by_year=Y, without_best_year_pp=b.gain(w[q], M[q])["gain"], sharpe_without=b.sharpe(w), sharpe_mint=b.sharpe(M), worst_fall_without=100 * b.drawdown(w), worst_fall_mint=100 * b.drawdown(M), raw_pp=b.raw_gain(w, M)["gain"])
def inside(code, abl, near, forecast=None, lab_=None, more=None):
    M = b.mint().best; e = b.evaluate(M); r = e | dict(already_inside_mint=True, note="This part already is in best MINT, so it adds 0 extra points. The ablation shows what MINT would lose without it.", ablation=abl, neighbours=near) | (more or {}); M.to_frame("r").to_parquet(f"{TR}/s_{code}.parquet"); dump(code, dict(real=r, forecast=forecast, lab=lab_)); print(code, {k: round(v, 2) for k, v in abl.items() if isinstance(v, float)}, near)
def flip(l):
    """Lab of 'always held in place of the rule', turned round: what the rule is worth."""
    for v in l["results"].values(): v["gain"], v["worlds_better"] = -v["gain"], 1 - v["worlds_better"]
    l["note"] = "gain = the trend rule over always holding at the same risk sizing"; return l
def ablate():
    one = lambda c, on: np.ones(len(c)); inv = lambda e: dict(eq_pp=-e["eq_pp"], se=e["se"]); p, g = data()
    def rev(f): e = f | dict(improvement=-f["improvement"], p=float(b.st.norm.sf(-f["improvement"] / f["se"])), measure="MINT's trend rule over always holding (same risk sizing), other markets, points a year at 10% risk"); e["periods"] = [q | dict(value=-q["value"], p=None) for q in f["periods"]]; return e
    ev = rev(evidence(one)); ga, ba = account(None, G_(one))[0], account(B_(one), None)[0]
    m = lambda n: B_(lambda c, on: (c.values > c.shift(n).values).astype(float)); sma = G_(lambda c, on: (c.values > c.rolling(210).mean().values).astype(float)); trd = dict(poker=replay(B_(one), G_(one)))
    e10 = evidence(lambda c, on: (c.values > c.rolling(210).mean().values).astype(float), SEGS[:5])
    inside("GOLD-MA", ablation(ga, "gold always held, sized to the same risk target, in place of the 50/200-day rule"), {"10-month average in place of 50/200, against MINT": eq(account(None, sma)[0]), "10-month average on other markets": [round(e10["improvement"], 2), round(e10["se"], 2)]}, dict(ev, periods=ev["periods"][:5]), flip(lab(one, "gold")), trd)
    inside("TM-BTC1M", ablation(ba, "Bitcoin always held, sized to the same risk target, in place of the 30-day rule"), {f"{n} days in place of 30, against MINT": eq(account(m(n), None)[0]) for n in (10, 20, 45, 60, 90)}, ev, flip(lab(one, "btc")), trd)
    ab = account(B_(one), G_(one))[0]; json.dump(b.clean(ablation(ab, "both halves always held, sized to the same risk targets")), open(f"{HERE}/../out/_ablation_both.json", "w")); fw = flip(lab(one, "btc")); json.dump(b.clean(fw), open(f"{HERE}/../out/_lab_both.json", "w")); json.dump(b.clean(trd), open(f"{HERE}/../out/_poker_both.json", "w")); print("both", ablation(ab, "")["gain_pp"])
@njit(cache=True)
def _hourly(x, on, v, cap):
    n = len(x); H = np.zeros(n); C = np.zeros(n); held = 0.; eq_ = pk = 1.; was = False
    for i in range(n):
        if i: eq_ *= 1 + held * (x[i] / x[i - 1] - 1); pk = max(pk, eq_)
        s = min(.4 / (v[i] * 365 ** .5), 1.) if v[i] > 0 else 0.; w = min(on[i] * s * (.5 if eq_ < .85 * pk else 1.), cap)
        if abs(w - held) > .2 or on[i] != was: C[i] = abs(w - held) * (.0008 + .02 * v[i]); held = w
        was = on[i]; H[i] = held
    return H, C
def hourly_vol(x):
    """20-day-type EWMA of 24-hour returns, kept separately for every hour of the day."""
    n = len(x); v = np.full(n, np.nan)
    for h in range(24): v[h::24] = ewvol(x[h::24])
    return v
def check_hourly(x, look=720, late=1, cost=1., every=1):
    """Net profit per hour of one book that looks at the rule every hour and acts `late` hours later."""
    on = np.zeros(len(x), bool); on[look:] = x[look:] > x[:-look]; H, C = _hourly(x, on, np.nan_to_num(hourly_vol(x)), .85); sh = lambda z, k: np.r_[np.zeros(k), z[:len(z) - k]] if k else z; r = np.r_[0., x[1:] / x[:-1] - 1]; h = sh(H, late + 1); return h * r - sh(C, late) * cost - h * .03 / 8760, int((np.diff(on.astype(int)) != 0).sum())
def daily(z): return z.reshape(-1, 24).sum(1)
def wfast(x, h, look=30, cost=1.):
    """One daily book at hour index h of an hourly price array; net profit per hour."""
    q = x[h::24]; v = ewvol(q); s = np.where(np.isfinite(v), np.minimum(.4 / (np.nan_to_num(v, nan=1.) * ann), 1.), 0.); f = np.zeros(len(q)); f[look:] = q[look:] > q[:-look]; H, C = _sim(np.r_[0., q[1:] / q[:-1] - 1], f, s, np.nan_to_num(v, nan=.04), 0, 1, .0008 * cost, .02 * cost, True); n = len(x); hold = np.zeros(n); c = np.zeros(n); ix = np.arange(h, n, 24); c[ix] = C; k = (np.arange(n) - h) // 24; hold = np.where(k >= 0, H[np.clip(k, 0, len(H) - 1)], 0.); hs = np.r_[0., hold[:-1]]; r = np.r_[0., x[1:] / x[:-1] - 1]; return hs * r - c - hs * .03 / 8760
def hlab(rule_new, rule_old=None, n=80, seed=7700001, T=3650):
    """My hourly made-up market (random volatility, fat tails, slow drift; the bench's daily maker cut into hours). new against old Bitcoin half, with a made-up gold half beside it. Points a year at equal risk."""
    O = {}; old = rule_old or (lambda x: np.mean([wfast(x, h) for h in HOURS], 0)); W_ = 260
    for j, nm in enumerate(("noise", "wild", "trending", "reverting")):
        sd = seed + 1000 * j; g = np.random.default_rng(sd); N = (T + W_) * 24; rb, rg = b.worlds("wild", n, sd + 1, T); hb, hg = b.rule(rb, rg); gl = .5 * (hg * rg - np.abs(np.diff(hg, axis=1, prepend=0)) * b.COST["gold"]); G = []
        for i in range(n):
            t = np.arange(T + W_); a = pd.Series(rb[i]).rolling(20, min_periods=1).std().fillna(.036).clip(.01, .15).values if nm != "noise" else np.full(T + W_, .036); d = np.zeros(T + W_)
            u = g.standard_normal(T + W_)
            for k in range(1, T + W_): d[k] = .992 * d[k - 1] + .126 * u[k]
            e = g.standard_t(4, N) / 2 ** .5; sig = np.repeat(a, 24) / 24 ** .5; z = sig * e + np.repeat(.0009 + (a * 1.3 * d / 19.1 if nm != "noise" else 0. * a), 24) / 24
            if nm in ("trending", "reverting"):
                s = .35 if nm == "trending" else -.35; f = 0.; al = 1 - .95 ** (1 / 24)
                for k in range(1, N): f = (1 - al) * f + al * z[k - 1] / sig[k]; z[k] += s * f * sig[k]
            x = 100 * np.exp(np.cumsum(np.clip(z, -.3, .3))); A, B2 = daily(old(x)), daily(rule_new(x)); A, B2 = .5 * A[W_:] + gl[i, W_:], .5 * B2[W_:] + gl[i, W_:]; G.append(36500 * (B2.mean() / max(B2.std(), 1e-9) * A.std() - A.mean()))
        G = np.array(G); O[nm] = dict(gain=round(float(G.mean()), 2), se=round(float(G.std() / n ** .5), 2), worlds_better=round(float((G > 0).mean()), 2))
    return dict(mode="replace", asset="btc", worlds=n, seed=seed, maker="team trend's hourly made-up market (the bench has daily bars only)", results=O)
def split():
    x = p1h(); X = btc(None, p=x, hours=range(24), step=8760, books=True); X6 = btc(None, books=True); base, _ = ref("btc"); print("hourly marking against 6-hour marking", float((X[[0, 6, 12, 18]].mean(axis=1) - base).abs().max())); M = b.mint().best; A = {h: acc(X[h]).reindex(M.index).fillna(0) for h in X}; four = acc(X[[0, 6, 12, 18]].mean(axis=1))
    # SPLIT1
    def many(L):
        C = np.array([M.values, M.values ** 2] + [z for a in L for z in (a.values, a.values ** 2)]); f = lambda q: np.mean([36500 * (q[0] / np.sqrt(q[1] - q[0] ** 2) * np.sqrt(q[2 + 2 * i + 1] - q[2 + 2 * i] ** 2) - q[2 + 2 * i]) for i in range(len(L))], 0); v = float(f(C.mean(1))); s = f(b._sums(C, 91, 4000, 1)); c = s - s.mean(); return dict(gain_pp=v, se=float(s.std()), p=float((c >= v).mean()), lo=v - float(np.quantile(c, .95)), hi=v - float(np.quantile(c, .05)))
    abl = dict(what="four hours against the average of the four single hours (00, 06, 12, 18), the honest measure", **many([A[h] for h in HOURS]), against_average_of_all_24_hours=many([A[h] for h in A]), against_midnight_the_old_figure=ablation(A[0], "one book at 00:00"))
    each = {f"{h:02d}:00": eq(A[h]) for h in A}; e24 = eq(acc(X.mean(axis=1))); others = []
    C_ = coins_hourly()
    for nm in C_: z = C_[nm]; Y = btc(None, p=z, hours=HOURS, step=8760, books=True)["2018-06-01":]; s = 100 * (b.sharpe(Y.mean(axis=1)) - np.mean([b.sharpe(Y[h]) for h in HOURS])) * Y.std().mean() * ann; u = [100 * (b.sharpe(Y.mean(axis=1)[Y.index.year == y]) - np.mean([b.sharpe(Y[h][Y.index.year == y]) for h in HOURS])) * Y.std().mean() * ann for y in sorted(set(Y.index.year))]; others.append(dict(name=nm, value=float(s), se=float(np.std(u) / len(u) ** .5)))
    w = np.array([1 / q["se"] ** 2 for q in others]); v = np.array([q["value"] for q in others]); sp = float(max(w.sum() ** -.5, v.std() / len(v) ** .5)); fc = dict(measure="split over the average single hour on ten other coins (the coin book's own points a year; year-by-year error)", improvement=float(v.mean()), se=sp, p=float(b.st.norm.sf(v.mean() / sp)), n=len(v), periods=others)
    lb = hlab(lambda x: np.mean([wfast(x, h) for h in HOURS], 0), lambda x: wfast(x, 6)); lb["note"] = "four hours against one fixed hour"; inside("SPLIT1", abl, {"24 daily books in place of four, against MINT": e24, "each single hour against MINT": each}, fc, lb)
    # BRK-1700
    n = A[17]; tw = four; x2 = acc(btc(None, 2., p=x, hours=[17], step=8760), 2.); lt = acc(btc(None, 1., 1, p=x, hours=[17], step=8760)); r = b.evaluate(n, x2=x2, late=lt, capital=0.); r["neighbours"] = {"15:00": each["15:00"], "19:00": each["19:00"]} | {"every hour": each, "average single hour": round(float(np.mean([v["eq_pp"] for v in each.values()])), 2), "2015-2021": eq(n, end="2021-12-31"), "2022 on (after the hour was chosen)": eq(n, start="2022-01-01")}; ch = pd.Series(0., M.index); pk = {}
    for y in range(2017, 2026): t = pd.Timestamp(f"{y}-01-01"); h = max(A, key=lambda h: b.sharpe(X[h][:t - D])); pk[y] = h; k = M.index.year == y; ch[k] = A[h][k]
    r["neighbours"]["best past hour chosen each January, 2017 on"] = dict(eq(ch["2017":]), hours=pk); X17 = X[17]; T = []
    q = x[x.index.hour == 17]; c = X17.cumsum(); T = [c.asof(q.index[min(e, len(q) - 1)].normalize()) - c.asof(q.index[s].normalize() - D) for s, e in episodes(on_btc(q))]; r["poker"] = dict(b.expected_value(T), note="trades of the 17:00 book"); n.to_frame("r").to_parquet(f"{TR}/s_BRK-1700.parquet")
    oth = []
    for nm in C_: Y = btc(None, p=C_[nm], hours=[0, 6, 12, 17, 18], step=8760, books=True)["2018-06-01":]; a4 = Y[[0, 6, 12, 18]].mean(axis=1); k = b.gain(a4, Y[17]); oth.append(dict(name=nm, value=k["gain"], se=k["se"]))
    v = np.array([q["value"] for q in oth]); m17 = pd.concat([btc(None, p=C_[nm], hours=[17], step=8760) for nm in C_], axis=1).mean(axis=1)["2018-06-01":]; m4 = pd.concat([btc(None, p=C_[nm], step=8760) for nm in C_], axis=1).mean(axis=1)["2018-06-01":]; g = b.gain(m4, m17); dump("BRK-1700", dict(real=r, forecast=dict(measure="17:00 book over the four-hour split on ten other coins, points a year at equal risk (equal-weight basket)", improvement=g["gain"], se=g["se"], p=g["p"], n=10, periods=oth), lab=hlab(lambda x: wfast(x, 17)))); print("1700", {k: r[k] for k in ("eq_pp", "se", "lo", "hi", "p", "x2cost_pp", "late_pp", "without_best_year_pp")}, r["neighbours"], g)
    # HOURLY-CHECK
    F_ = lambda look, late=1, cost=1.: (lambda z: pd.Series(z, x.index).pipe(day))(check_hourly(x.values, look, late, cost)[0]); n = acc(F_(720)); r = b.evaluate(n, x2=acc(F_(720, 1, 2.), 2.), late=acc(F_(720, 25)), capital=0., turnover=None, extra=dict(changes_per_year=check_hourly(x.values)[1] / 9.95)); r["neighbours"] = {"660 h": eq(acc(F_(660))), "780 h": eq(acc(F_(780))), "acting at once": eq(acc(F_(720, 0))), "24 daily books (every hour looked at, by a different book)": e24, "only trading on a gap of 1% around the line": None}; r["neighbours"].pop("only trading on a gap of 1% around the line"); n.to_frame("r").to_parquet(f"{TR}/s_HOURLY-CHECK.parquet"); on = np.zeros(len(x), bool); on[720:] = x.values[720:] > x.values[:-720]; c = pd.Series(np.cumsum(check_hourly(x.values)[0]), x.index).values; r["poker"] = b.expected_value([c[min(e + 1, len(c) - 1)] - c[s] for s, e in episodes(on)]); oth = []; L1, L4 = [], []
    for nm in C_: z = C_[nm]; a4 = btc(None, p=z, step=8760)["2018-06-01":]; y = day(pd.Series(check_hourly(z.values)[0], z.index)).reindex(a4.index).fillna(0); k = b.gain(a4, y); oth.append(dict(name=nm, value=k["gain"], se=k["se"])); L1.append(y); L4.append(a4)
    g = b.gain(pd.concat(L4, axis=1).mean(axis=1), pd.concat(L1, axis=1).mean(axis=1)); dump("HOURLY-CHECK", dict(real=r, forecast=dict(measure="hourly check over four daily looks on ten other coins, points a year at equal risk (basket)", improvement=g["gain"], se=g["se"], p=g["p"], n=10, periods=oth), lab=hlab(lambda x: check_hourly(x)[0]))); print("hourly", {k: r[k] for k in ("eq_pp", "se", "lo", "hi", "p", "x2cost_pp", "late_pp", "without_best_year_pp", "changes_per_year")}, r["neighbours"], g)
def coins_hourly():
    f = f"{TR}/coins_1h.parquet"
    if not os.path.exists(f):
        import glob, zipfile; O = {}
        for s in "ETH SOL XRP DOGE ADA LTC LINK BCH AVAX DOT".split():
            L = []
            for z in sorted(glob.glob(f"{b.RAW}/coins/{s}/*.zip")): q = zipfile.ZipFile(z); a = pd.read_csv(q.open(q.namelist()[0]), header=None, usecols=[0, 4]); L.append(a[pd.to_numeric(a[0], errors="coerce").notna()].astype(float))
            a = pd.concat(L); t = pd.to_datetime(np.where(a[0] > 1e14, a[0] / 1e6, a[0] / 1e3), unit="s") + pd.Timedelta(hours=1); c = pd.Series(a[4].values, t); O[s] = c[~c.index.duplicated()].sort_index()[:END]
        pd.DataFrame(O).to_parquet(f)
    O = {}
    for k, v in pd.read_parquet(f).items(): v = v.dropna(); a = v.index[0].normalize() + D; O[k] = v.reindex(pd.date_range(a, END, freq="h")).ffill()
    return O
def wait_run(p, steps, cost=1., late=0):
    """MINT's four Bitcoin books; a buy waits at least `steps` six-hour steps and then until price is at or above the signal price with the trend still on. Exits unchanged."""
    idx, pv = p.index, p.values; O = {}
    for h in HOURS:
        q = p[p.index.hour == h]; x = q.values; v = ewvol(x); s = np.where(np.isfinite(v), np.minimum(.4 / (np.nan_to_num(v, nan=1.) * ann), 1.), 0.); f = on_btc(q).astype(float); f = np.r_[np.zeros(late), f[:len(f) - late]] if late else f; H, C = _sim(np.r_[0., x[1:] / x[:-1] - 1], f, s, np.nan_to_num(v, nan=.04), 0, 1, .0008 * cost, .02 * cost, True); hold = pd.Series(H, q.index).reindex(idx).ffill().fillna(0).values.copy(); co = pd.Series(C, q.index).reindex(idx).fillna(0).values.copy(); rate = pd.Series(.0008 * cost + .02 * cost * np.nan_to_num(v, nan=.04), q.index).reindex(idx).ffill().fillna(.0016).values
        for a, e in episodes(H > 1e-9):
            i = idx.get_loc(q.index[a]); j = idx.get_loc(q.index[e]) if e < len(q) else len(idx) - 1; k = i + steps
            while k < j and not (pv[k] >= pv[i] and pv[k] > pv[k - 120]): k += 1
            k = min(k, j); hold[i:k] = 0; co[i:k] = 0
            if k < j: co[k] = hold[k] * rate[k]
            elif e < len(q): co[j] = 0
        hs = np.r_[0, hold[:-1]]; O[h] = day(pd.Series(hs * np.r_[0, np.diff(pv)] / np.r_[pv[0], q.reindex(idx).ffill().bfill().values[:-1]] - co - hs * .03 / 1460, idx))
    return pd.DataFrame(O).mean(axis=1), pd.DataFrame(O)
def waits():
    p, _ = data(); n = acc(wait_run(p, 2)[0]); X = wait_run(p, 2)[1]; c0 = btc(None, books=True); r = b.evaluate(n, x2=acc(wait_run(p, 2, 2.)[0], 2.), late=acc(wait_run(p, 2, 1., 1)[0]), capital=0.); r["neighbours"] = {f"{6 * s} h": eq(acc(wait_run(p, s)[0])) for s in (1, 4, 8, 12)}; T, N = [], []
    for h in HOURS:
        q = p[p.index.hour == h]; A, B2 = c0[h].cumsum(), X[h].cumsum()
        for s, e in episodes(on_btc(q)): u, v = q.index[s].normalize() - D, q.index[min(e, len(q) - 1)].normalize(); T.append(A.asof(v) - A.asof(u) if A.index[0] <= u else A.asof(v)); N.append(B2.asof(v) - B2.asof(u) if A.index[0] <= u else B2.asof(v))
    x, y = np.array(T), np.array(N); lose = x <= 0; k = np.argsort(x)[:10]; rest = lose.copy(); rest[k] = False; top = np.argsort(-x)[:len(x) // 10]; dd_ = lambda i: dict(n=int(len(y[i])), change_pct_a_trade=100 * float((y - x)[i].mean()), se=100 * float((y - x)[i].std() / len(x[i]) ** .5)); r["poker"] = dict(bitcoin=dict(rule=b.expected_value(y), mint=b.expected_value(x), ten_worst=dd_(k), other_losers=dd_(rest), winners=dd_(~lose), profit_kept_on_best_tenth_pct=100 * float(y[top].sum() / x[top].sum()), trades_skipped=int((np.abs(y) < 1e-12).sum()))); n.to_frame("r").to_parquet(f"{TR}/s_WAIT-BTC.parquet"); oth = []; L1, L4 = [], []
    C_ = coins_hourly()
    for nm in C_: z = C_[nm]; z = z[z.index.hour % 6 == 0]; a4 = btc(None, p=z)["2018-06-01":]; w = wait_run(z, 2)[0].reindex(a4.index).fillna(0); k = b.gain(a4, w); oth.append(dict(name=nm, value=k["gain"], se=k["se"])); L1.append(w); L4.append(a4)
    g = b.gain(pd.concat(L4, axis=1).mean(axis=1), pd.concat(L1, axis=1).mean(axis=1))
    def lw(x):
        ix = pd.date_range("2010-01-01", periods=len(x), freq="h"); s = pd.Series(x, ix)[::6]; w = wait_run(s, 2)[0]; z = np.zeros(len(x)); d = w.reindex(pd.date_range("2010-01-01", periods=len(x) // 24)).fillna(0).values; z[::24] = d; return z
    dump("WAIT-BTC", dict(real=r, forecast=dict(measure="waiting 12 h against buying at once on ten other coins, points a year at equal risk (basket)", improvement=g["gain"], se=g["se"], p=g["p"], n=10, periods=oth), lab=hlab(lw, n=40))); print({k: r[k] for k in ("eq_pp", "se", "lo", "hi", "p", "x2cost_pp", "late_pp", "without_best_year_pp")}, r["neighbours"], g)
def thirds():
    iv = pd.read_csv(f"{b.RAW}/btc_atm_iv_1d.csv", index_col=0, parse_dates=True).iloc[:, 0] / 365 ** .5
    def r3(days, stop, use_iv=True):
        def f(q, h):
            m = pd.Series(np.sqrt((np.log(q).diff() ** 2).rolling(60, min_periods=20).mean()).fillna(.03).values, q.index)
            if use_iv: k = iv.reindex(pd.date_range(iv.index[0], END)).ffill(limit=3).reindex(q.index.normalize()).values; m = pd.Series(np.where(np.isfinite(k), k, m.values), q.index)
            return rs(THIRDS, days, stop)(q, on_btc(q), m.values)
        return f
    for code, d, s, near in (("SCALE2", 10, 1, {"past volatility only": (10, 1, False), "no stop": (10, 0, True), "7-day move": (7, 1, True), "14-day move": (14, 1, True)}), ("SCALE3", 1, 0, {"2-day move": (2, 0, True), "half-day move": (.5, 0, True), "past volatility only": (1, 0, False)})):
        f = r3(d, s); r, n = judge(f, None); r["neighbours"] = {k: eq(account(r3(*v), None)[0]) for k, v in near.items()} | {"option years only (June 2019 on)": eq(n, start="2019-06-04"), "years of the first study (June 2020 on)": eq(n, start="2020-06-01")}; r["poker"] = replay(f, None); n.to_frame("r").to_parquet(f"{TR}/s_{code}.parquet"); g = rs(THIRDS, d, s); dump(code, dict(real=r, forecast=evidence(g, SEGS, g), lab=lab(g))); e = r; print(code, {k: e[k] for k in ("eq_pp", "se", "lo", "hi", "p", "x2cost_pp", "late_pp", "without_best_year_pp", "twin_pp", "kept_best_months", "worst_fall_new")}, r["neighbours"], r["holding_against_mint"])
if __name__ == "__main__": globals()[sys.argv[1]]()
