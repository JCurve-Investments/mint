"""Phase 2: attacks on the rebuilt result. Uses only engine.py. Usage: python attack.py cache_folder results.json gold_source [tests]"""
import sys, json, os, itertools, numpy as np, pandas as pd
import engine as e
S = pd.Timestamp; W = e.WINDOWS; W1 = ("2020-01-01", "2025-06-26"); B0 = e.BASE
RNG = np.random.default_rng(20261224)
f4 = lambda s: [float(s[k]) for k in ("growth", "worst_fall", "sharpe", "sharpe_above_bills")]

def plants(D):
    out = {}; cuts = ["2016-05-03 12:00", "2018-02-07 06:00", "2020-03-12 06:00", "2021-11-09 18:00", "2024-08-05 00:00"]
    def sizes(D2, **k):
        r, B, G, b = e.mint(D2, full=True, ma200=True, **k); return b[["w0", "w1", "w2", "w3"]], G.w
    w0, g0 = sizes(D); worst = 0.0; moved_after = []
    for c in map(S, cuts):
        D2 = dict(D); h = D["coinbase"].copy(); m = h.index + pd.Timedelta(hours=1) > c      # candles not yet closed at the cut
        h.loc[m] = h.loc[m].mul((0.5 if (h.close.asof(c - pd.Timedelta(hours=1)) > h.close.asof(c - pd.Timedelta(days=30, hours=1))) else 2.0) * np.exp(np.cumsum(RNG.normal(0, .01, m.sum()))), axis=0); D2["coinbase"] = h
        g = D["gold"].copy(); mg = g.index >= c.normalize(); g[mg] *= np.exp(np.cumsum(RNG.normal(0, .02, mg.sum()))); D2["gold"] = g
        t = D["tbill"].copy(); t[t.index >= c.normalize()] *= 3; D2["tbill"] = t
        w, G = sizes(D2); a = w.index <= c; ga = G.index <= c.normalize()
        worst = max(worst, (w - w0)[a].abs().max().max(), (G - g0)[ga].abs().max()); moved_after.append(float((w - w0)[~a].abs().max().max()))
        # the detector must catch a planted cheat: the same prices stamped one hour too early
        x0, _ = sizes(D, label_shift=1); x1, _ = sizes(D2, label_shift=1)
        out.setdefault("planted cheat, change in decisions at or before cut", []).append(float((x1 - x0)[x0.index <= c].abs().max().max()))
    out["largest change in any decision made before the altered prices (must be 0)"] = float(worst)
    out["largest change afterwards (must be above 0)"] = moved_after
    # known answers
    hi = pd.date_range("2015-07-20", "2025-06-30 23:00", freq="h"); n = np.arange(len(hi)) + 1
    def syn(p, gold=None):
        x = dict(D); x["coinbase"] = pd.DataFrame({k: p for k in ("open", "high", "low", "close")}, index=hi); 
        if gold is not None: x["gold"] = gold
        return x
    flatg = D["gold"] * 0 + 1500.0; z = D["tbill"] * 0 + 0.25; days = lambda r: r[W1[0]:W1[1]]
    x = syn(np.full(len(hi), 1e4), flatg); x["tbill"] = z
    r = days(e.mint(x)); out["flat prices, T-bills 0.25%: yearly % got / by hand"] = [float(r.mean() * 36500), 0.5 * (0.75 * 3 - 1)]
    x = syn(1e4 * 1.001 ** (n / 24), flatg); x["tbill"] = z; r = days(e.mint(x))
    out["+0.1% every day: yearly % got / by hand"] = [float(r.mean() * 36500), 0.5 * (0.85 * 36.5 - 0.10 * 3 - 1)]
    # independent slow re-implementation of one book with plain loops
    h = D["coinbase"].close; P = []; t = S("2015-07-20 06:00")
    last = {}; ser = dict(zip(h.index + pd.Timedelta(hours=1), h.to_numpy())); cur = None; tt = S("2015-07-20 01:00"); px = {}
    while tt <= S("2025-06-30 23:00"):
        cur = ser.get(tt, cur); 
        if tt.hour == 6: px[tt] = cur
        tt += pd.Timedelta(hours=1)
    T = list(px); p = [px[a] for a in T]; v = None; size = 0.0; idx = top = 1.0; L = .5 ** .05; path = []
    for i in range(len(p)):
        if i:
            q = p[i] / p[i - 1] - 1; v = q * q if v is None else L * v + (1 - L) * q * q
        if T[i] < S("2015-07-21"): continue
        if path: idx *= 1 + size * (p[i] / p[i - 1] - 1); top = max(top, idx)
        wish = min(.4 / (v ** .5 * 365 ** .5), 1.) if i >= 30 and p[i] > p[i - 30] else 0.
        if idx < .85 * top: wish *= .5
        wish = min(wish, .85)
        if abs(wish - size) > .2 or (wish == 0 and size > 0): size = wish
        path.append((T[i], size))
    a = pd.Series(dict(path)); b = e.btc_half(D["coinbase"], B0); book1 = b.w1.reindex(a.index)
    out["largest gap between fast engine and slow plain-loop rebuild of the 06:00 book"] = float((a - book1).abs().max())
    # random walks: no edge should appear before costs, costs should show
    g = []
    for s in range(60):
        rr = RNG.standard_t(4, len(hi)) * .0045; p = 1e4 * np.exp(np.cumsum(rr) - 0) ; p = 1e4 * np.cumprod(1 + np.clip(rr, -.3, .3))
        bb = e.btc_half(pd.DataFrame({"open": p, "high": p, "low": p, "close": p}, index=hi), B0)
        g.append([float((bb.w * bb.step).mean() * 146000), float(bb.cost.mean() * 146000)])
    g = np.array(g); out["60 random walks, Bitcoin half: mean yearly % before costs, its error, yearly % costs"] = [float(g[:, 0].mean()), float(g[:, 0].std() / 60 ** .5), float(g[:, 1].mean())]
    return out

def fills(D):
    out = {}
    for wn, w in W.items():
        o = {}
        for m, nm in ((False, "Best MINT"), (True, "200-day rule")):
            st = lambda **k: f4(e.stats(x := e.mint(D, ma200=m, extra=True, **k), e.bill_daily(D["tbill"], x.index, B0), w))
            for d in (None, "open", 1, 2, 6): o[f"{nm}, Bitcoin filled " + {None: "at decision price", "open": "next hourly open"}.get(d, f"{d} h late")] = st(delay=d)
            for c in (1, 2, 3): o[f"{nm}, costs x{c}"] = st(cost_x=float(c))
            o[f"{nm}, 6 h late and costs x3"] = st(delay=6, cost_x=3.0)
        out[wn] = o
    return out

def neighbours(D):
    base, B, G, b = e.mint(D, full=True); bill = e.bill_daily(D["tbill"], B.index, B0); out = {}
    def quick(r, w):
        x = r.to_numpy()[r.index.searchsorted(S(w[0])):r.index.searchsorted(S(w[1]), "right")]
        q = np.append(1, np.cumprod(1 + x)); return 100 * (q[-1] ** (365 / len(x)) - 1), 100 * (q / np.maximum.accumulate(q) - 1).min(), x.mean() / x.std() * 365 ** .5
    axes = dict(trend=[10, 15, 20, 25, 30, 35, 40, 50, 60, 75, 90], halflife=[10, 15, 20, 30, 40, 60], target=[.2, .3, .4, .5, .6], band=[0, .05, .1, .15, .2, .25, .3, .4], cap=[.5, .7, .85, 1.], brake=[0, .7, .8, .85, .9, .95])
    one = {}
    for k, vals in axes.items():
        for v in vals:
            c = {**B0, k: v}
            if k in ("trend",): Gx = G
            else: Gx = e.gold_half(D["gold"], D["tbill"], B.index, {**c, "target": .4}) if k != "target" else G
            r = .5 * e.btc_daily(e.btc_half(D["coinbase"], c), "fixed", c) + .5 * Gx.ret
            one[f"{k}={v}"] = [round(x, 2) for w in W.values() for x in quick(r, w)]
    out["one setting at a time (0 brake = none): growth, fall, Sharpe 2020-25 then 2015-25"] = one
    gg = {}; 
    for a, s in itertools.product([10, 20, 30, 40, 50, 60, 80, 100], [100, 150, 200, 250, 300]):
        if a < s:
            r = .5 * B + .5 * e.gold_half(D["gold"], D["tbill"], B.index, {**B0, "gfast": a, "gslow": s}).ret
            gg[f"{a}/{s}"] = [round(x, 2) for w in W.values() for x in quick(r, w)]
    if D["gold"].std() == 0: gg = {}
    out["gold averages"] = gg
    rows = []; keys = []
    for t, hl, ta, ba, ca, br in itertools.product([10, 15, 20, 25, 30, 35, 40, 50, 60, 75, 90], [10, 20, 40, 60], [.3, .4, .5], [.1, .2, .3], [.7, .85, 1.], [0, .85, .9]):
        c = {**B0, "trend": t, "halflife": hl, "target": ta, "band": ba, "cap": ca, "brake": br}
        r = .5 * e.btc_daily(e.btc_half(D["coinbase"], c), "fixed", c) + .5 * G.ret
        keys.append((t, hl, ta, ba, ca, br)); rows.append([x for w in W.values() for x in quick(r, w)])
    R = pd.DataFrame(rows, index=pd.MultiIndex.from_tuples(keys, names=list(axes)), columns=["g20", "f20", "s20", "g15", "f15", "s15"][:3 * len(W)])
    R.round(3).to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"neighbour_grid_{len(W)}w.csv")); c = R.loc[(30, 20, .4, .2, .85, .85)]
    def rank(tab, cc, cols): return {k: dict(chosen=round(float(cc[k]), 2), better=int((tab[k] > cc[k] + 1e-9).sum()), of=len(tab), median=round(float(tab[k].median()), 2), p10=round(float(tab[k].quantile(.1)), 2), p90=round(float(tab[k].quantile(.9)), 2), best=round(float(tab[k].max()), 2)) for k in cols}
    out["joint grid of Bitcoin settings"] = rank(R, c, R.columns)
    same = R.xs((20, .4, .2, .85, .85), level=["halflife", "target", "band", "cap", "brake"]); out["trend length only"] = rank(same, c, R.columns)
    Gt = pd.DataFrame(gg, index=R.columns).T
    if gg: out["gold averages rank"] = rank(Gt, Gt.loc["50/200"], R.columns)
    out["average Sharpe by trend length over all other settings (2020-25, 2015-25)"] = {int(k): [round(float(v[q]), 2) for q in ("s20", "s15") if q in v] for k, v in R.groupby(level="trend").mean().iterrows()}
    return out

def concentration(D):
    r, B, G, b = e.mint(D, full=True, extra=True); bill = e.bill_daily(D["tbill"], r.index, B0); out = {}
    for wn, w in W.items():
        o = {"all": f4(e.stats(r, bill, w))}
        db = (b.w * b.step).groupby(b.index.normalize()).sum(); on = b.w.groupby(b.index.normalize()).max() > 0
        parts = []
        for nm, hold, pnl in (("BTC", on, .5 * db), ("gold", G.w > 0, .5 * G.w * G.r)):
            pnl = pnl[w[0]:w[1]]; hold = hold[w[0]:w[1]]; ep = (hold != hold.shift()).cumsum()[hold]
            for _, ix in ep.groupby(ep).groups.items(): parts.append((float(pnl[ix].sum()), nm, ix, pnl))
        parts.sort(key=lambda t: -t[0]); o["number of holding periods, Bitcoin and gold"] = [sum(t[1] == n for t in parts) for n in ("BTC", "gold")]
        o["five best"] = [[t[1], str(t[2][0].date()), str(t[2][-1].date()), round(100 * t[0], 1)] for t in parts[:5]]
        for n in (5, 10):
            x = r.copy()
            for t in parts[:n]: x[t[2]] -= t[3][t[2]]
            o[f"without best {n} holding periods"] = f4(e.stats(x, bill, w))
        x = r[w[0]:w[1]]
        for n in (5, 10, 20): y = x.copy(); y[y.nlargest(n).index] = 0; o[f"without best {n} days"] = f4(e.stats(y, bill))
        for yr in sorted(set(x.index.year)): o[f"without {yr}"] = f4(e.stats(x[x.index.year != yr], bill)); o[f"only {yr}"] = f4(e.stats(x[x.index.year == yr], bill))
        out[wn] = o
    return out

def block_boot(a, b, n=4000, L=91):
    a = a.to_numpy(); b = b.to_numpy(); N = len(a); k = int(np.ceil(N / L)); i = (RNG.integers(0, N, (n, k))[:, :, None] + np.arange(L)).reshape(n, -1)[:, :N] % N
    A, Bb = a[i], b[i]; g = lambda x: 100 * (np.exp(np.log1p(x).mean(1) * 365) - 1); s = lambda x: x.mean(1) / x.std(1) * 365 ** .5
    dg, ds = g(A) - g(Bb), s(A) - s(Bb)
    return dict(growth_gap_error=round(float(dg.std()), 2), chance_growth_gap_below_0=round(float((dg <= 0).mean()), 3), sharpe_gap_error=round(float(ds.std()), 2), chance_sharpe_gap_below_0=round(float((ds <= 0).mean()), 3))

def simplest(D):
    out = {}; r, B, G, b = e.mint(D, full=True, extra=True); bill = e.bill_daily(D["tbill"], r.index, B0)
    day = b.index.normalize(); p = (1 + b.step).groupby(day).prod() - 1; wb = b.w.groupby(day).mean()
    for wn, w in W.items():
        sl = slice(w[0], w[1]); mb, mg = wb[sl].mean(), G.w[sl].mean()
        def fixed(k=1., kg=1.):
            a, g = k * mb, kg * mg
            x = .5 * (a * p - (a - .75) * .03 / 365 - .01 / 365) + .5 * (g * G.r + (1 - g) * (bill - .0025 / 365) - g * .004 / 365)
            vb = b.vol.groupby(day).last()
            return (x - (.5 * a * ((1 + p) / (1 + x) - 1)).abs() * (.0008 + .02 * vb) - (.5 * g * ((1 + G.r) / (1 + x) - 1)).abs() * (.0032 + .02 * G.vol))[sl]
        c = fixed(); m = r[sl]; X = np.column_stack([np.ones(len(m)), p[sl], G.r[sl]]); y = (m - bill[sl]).to_numpy(); co = np.linalg.lstsq(X, y, rcond=None)[0]; res = y - X @ co
        nb = len(res) // 91; al = [float(np.linalg.lstsq(np.delete(X, slice(j * 91, j * 91 + 91), 0), np.delete(y, slice(j * 91, j * 91 + 91)), rcond=None)[0][0]) for j in range(nb)]
        k = m.std() / c.std(); c2 = fixed(k, k); c3 = fixed(m.std() / c2.std() * k, m.std() / c2.std() * k)
        out[wn] = {"average Bitcoin size, gold size (share of each half)": [round(float(mb), 3), round(float(mg), 3)], "MINT": f4(e.stats(m, bill)), "always the same average size": f4(e.stats(c, bill)),
            "gap test, average size": block_boot(m, c), "same swings as MINT (fixed sizes scaled)": f4(e.stats(c3, bill)), "gap test, same swings": block_boot(m, c3),
            "alpha yearly % after fixed Bitcoin and gold exposure, jackknife error, betas, R2": [round(float(co[0] * 36500), 2), round(float(36500 * np.std(al) * (nb - 1) ** .5), 2), [round(float(z), 3) for z in co[1:]], round(float(1 - res.var() / y.var()), 3)]}
    return out

def coins(D, cache):
    out = {}
    names = "ETH LTC BCC NEO BNB XRP EOS TRX ADA XLM IOTA ETC QTUM ICX ONT VEN DASH XMR ZEC WAVES OMG NANO BTT HC".split()
    c = {**B0, "pair": 0.}
    def one(h):
        s0 = h.index[0].ceil("D") + pd.Timedelta(days=31); b = e.btc_half(h, c, start=max(s0, e.START)); b = b[b.index <= h.index[-1]]
        d = e.btc_daily(b, "fixed", c); z = d * 0; pr = (1 + b.step).groupby(b.index.normalize()).prod() - 1; mw = b.w.mean()
        k = mw * pr - mw * .03 / 365 - .01 / 365; k = k.clip(lower=-.99); s, q, t = (e.stats(u, z) for u in (d, pr, k))
        return d, k, dict(first=str(d.index[0].date()), last=str(d.index[-1].date()), rule=f4(s)[:3], hold=f4(q)[:3], same_average_size=f4(t)[:3], avg_size=round(float(mw), 2), years=round(len(d) / 365, 1))
    R = {}; K = {}
    for n in names:
        h = e.cached(cache, f"coin_{n}.csv", lambda: e.dl_binance(n + "USDT")); 
        if len(h) < 24 * 60: out[n] = f"too short: {len(h)} hours"; continue
        if h.index.to_series().diff().max() > pd.Timedelta(days=30):       # keep the longest unbroken stretch (symbol reused or halted)
            g = (h.index.to_series().diff() > pd.Timedelta(days=30)).cumsum(); h = h[g == g.value_counts().idxmax()]
        d, k, out[n] = one(h); R[n] = d; K[n] = k
    d, k, out["BTC (Binance, same length)"] = one(D["binance"])
    t = pd.DataFrame({n: v for n, v in out.items() if isinstance(v, dict) and not n.startswith("BTC")}).T
    g = lambda col, i: np.array([x[i] for x in t[col]], float)
    out["summary"] = {"coins": len(t), "coins with rule growth above 0": int((g("rule", 0) > 0).sum()), "median growth rule / hold / same size": [round(float(np.median(g(q, 0))), 1) for q in ("rule", "hold", "same_average_size")],
        "median Sharpe rule / hold / same size": [round(float(np.median(g(q, 2))), 2) for q in ("rule", "hold", "same_average_size")], "rule Sharpe better than same size": int((g("rule", 2) > g("same_average_size", 2)).sum()), "median worst fall rule / hold": [round(float(np.median(g(q, 1))), 1) for q in ("rule", "hold")]}
    A = pd.DataFrame(R)["2019-01-01":].mean(axis=1); Q = pd.DataFrame(K)["2019-01-01":].mean(axis=1); z = A * 0
    out["equal mix of all coins available, 2019 on: rule, same size"] = [f4(e.stats(A, z))[:3], f4(e.stats(Q, z))[:3], block_boot(A, Q)]
    for w in (("2019-01-01", "2021-12-31"), ("2022-01-01", "2025-06-30")): out[f"equal mix {w[0][:4]}-{w[1][:4]}: rule, same size"] = [f4(e.stats(A, z, w))[:3], f4(e.stats(Q, z, w))[:3]]
    return out

def gold_signal(D):
    out = {}; first = max(S("2010-06-01"), D["gold"].index[0]); days = pd.date_range(first, "2025-06-30"); bill = e.bill_daily(D["tbill"], days, B0); r0 = e.mint(D, extra=True, full=True)
    c = {**B0, "gold_start": first}
    def always(**k):
        c2 = {**c, "gfast": 1, "gslow": 1, **k}; g = D["gold"]; cal = g.reindex(pd.date_range(g.index[0], g.index[-1])).ffill()
        old = pd.Series.rolling
        D2 = g; p = g.to_numpy(); vol = e.ewvol(p, c2["halflife"]); f = g.index.searchsorted(c2["gold_start"]); held = np.zeros(len(p))
        held[f:] = e.book(p[f:], np.ones(len(p) - f, bool), vol[f:], c2["gtarget"], 252, c2, lag=1); dd = np.diff(held, prepend=0.); v = np.append(0, vol[:-1])
        ret = np.append(0, held[:-1]) * np.append(0, p[1:] / p[:-1] - 1) - np.abs(dd) * (c2["gfee"] + .02 * np.nan_to_num(v))
        own = pd.Series(held, index=g.index).reindex(pd.date_range(g.index[0], days[-1])).ffill().shift(1).reindex(days).fillna(0)
        return pd.Series(ret, index=g.index).reindex(days).fillna(0) + (1 - own) * (bill - .0025 / 365) - own * .004 / 365, own
    G = e.gold_half(D["gold"], D["tbill"], days, c); sig = G.ret - G.w * .004 / 365; al, own = always()
    more = {"2010-2025": ("2011-01-01", "2025-06-30"), "2011-2015 only": ("2011-01-01", "2015-09-30")} if first < S("2011-01-01") else {}
    for nm, w in {**W, **more}.items():
        a, b = sig[w[0]:w[1]], al[w[0]:w[1]]; x = bill[w[0]:w[1]]; k = (a - x).std() / (b - x).std(); q = x + k * (b - x)
        out[nm] = {"gold half with signal": f4(e.stats(a, bill)), "always held, sized by swings": f4(e.stats(b, bill)), "always held, scaled to equal swings": f4(e.stats(q, bill)), "scale": round(float(k), 2), "gap test": block_boot(a, q)}
        if nm in W: 
            B = r0[1]; out[nm]["whole account: signal / always held scaled"] = [f4(e.stats(.5 * B + .5 * a, bill, w)), f4(e.stats(.5 * B + .5 * q, bill, w))]
    return out

def intraday(D):
    out = {}; h = D["coinbase"]
    for m, nm in ((False, "Best MINT"), (True, "200-day rule")):
        r, B, G, b = e.mint(D, full=True, extra=True, ma200=m); day = b.index.normalize(); v0 = (1 + r).cumprod().shift(1).fillna(1.)
        hs = h.reindex(pd.date_range(b.index[0], periods=len(b) * 6, freq="h")); cl = hs.close.ffill().to_numpy().reshape(-1, 6); lo = hs.low.fillna(hs.close.ffill()).to_numpy().reshape(-1, 6)
        sr = (b.w * b.step - b.cost); q = (1 + sr); start = q.groupby(day).cumprod() / q; o = {}
        base = v0.reindex(day).to_numpy(); 
        ch = base[:, None] * (1 + .5 * (start.to_numpy()[:, None] * (1 + b.w.to_numpy()[:, None] * (cl / b.P.to_numpy()[:, None] - 1)) - 1))
        lw = base[:, None] * (1 + .5 * (start.to_numpy()[:, None] * (1 + b.w.to_numpy()[:, None] * (lo / b.P.to_numpy()[:, None] - 1)) - 1))
        end = b.index.hour == 18; ch[end, 5] = v0.to_numpy() * (1 + r.to_numpy()); lw[end, 5] = np.minimum(lw[end, 5], ch[end, 5])   # the last mark of a day also holds gold, funding and resets
        for wn, w in W.items():
            k = (day >= S(w[0])) & (day <= S(w[1])); dc = (1 + r)[w[0]:w[1]].cumprod(); s0 = v0[S(w[0])]
            def dd(mark, low=None):
                top = np.maximum.accumulate(np.append(s0, mark)); u = mark if low is None else low; return round(float(100 * (u / top[1:] - 1).min()), 2)
            o[wn] = {"daily close": f4(e.stats(r, bill := e.bill_daily(D["tbill"], r.index, B0), w))[1], "6-hour marks": dd(ch[k][:, 5]), "hourly closes": dd(ch[k].ravel()), "hourly lows against highest hourly close": dd(ch[k].ravel(), lw[k].ravel()),
                     "worst day by close": round(float(100 * r[w[0]:w[1]].min()), 2), "worst within-day fall from day start, hourly lows": round(float(100 * (lw[k] / base[k][:, None] - 1).min()), 2)}
        out[nm] = o
    return out

def funding_sweep(D):
    out = {}
    r, B, G, b = e.mint(D, full=True, extra=True); bill = e.bill_daily(D["tbill"], r.index, B0); w = b.w.groupby(b.index.normalize()).mean()
    for wn, wi in W.items():
        o = {}
        for F in (0, .03, .06, .11, .20): o[f"funding {F:.0%}"] = f4(e.stats(r - .5 * (w - .75) * (F - .03) / 365, bill, wi))
        o["no funding pair, buyer pays 3%"] = f4(e.stats(r + .5 * (-.75 * .03) / 365, bill, wi))
        o["Bitcoin half alone"] = f4(e.stats(B, bill, wi)); out[wn] = o
        if D["gold"].std() > 0: o["gold half alone"] = f4(e.stats(G.ret, bill, wi))
    return out

if __name__ == "__main__":
    cache, outf, src = sys.argv[1:4]; D = e.load(cache, src)
    todo = sys.argv[4].split(",") if len(sys.argv) > 4 else ["plants", "fills", "neighbours", "concentration", "simplest", "gold_signal", "intraday", "funding_sweep"] + (["coins"] if src != "paxg" else [])
    if src == "bills": todo.remove("gold_signal") if "gold_signal" in todo else None
    res = json.load(open(outf)) if os.path.exists(outf) else {}; mine = res.setdefault(src, {})
    for t in todo:
        mine[t] = globals()[t](D, cache) if t == "coins" else globals()[t](D); json.dump(res, open(outf, "w"), indent=1); print("done", src, t, flush=True)
