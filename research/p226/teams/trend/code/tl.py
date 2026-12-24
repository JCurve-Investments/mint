"""P226 team trend, shared code: MINT's books with a changed rule, other-market evidence, made-up prices, trade tables. Run from /tmp/work/trend. Nothing from 2025-07-01 on."""
import json, os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, "/home/user/wt/tech/research/tech1/quant", os.path.join(HERE, "..", "..", "..")]
import bench as b
import qlib as Q
from qlib import px6, gold_px, day, HOURS, gold_on, markets, group, fee, months_boot, F
from numba import njit
D, END, T0 = b.D, b.END, b.START; TR = f"{b.RAW}/trend"; W = "/tmp/work/trend"; ann = 365 ** .5
def dump(n, o): json.dump(b.clean(o), open(f"{HERE}/../out/{n}.json", "w"), indent=1); print("##", n, json.dumps(b.clean(o))[:1500], flush=True)
os.makedirs(f"{HERE}/../out", exist_ok=True)
# ------------------------------------------------------------------ one trade-management state machine for real prices, other markets and made-up prices
SIG, STOP, TARGET, BE, TIME, TRAIL, HALFT, PROOF, THIRDS, BEHIND = range(10)
@njit(cache=True)
def fs(l, on, v60, v20, mode, a, e, m):
    """Share of full size after each decision. l log price, on trend signal, v60/v20 daily volatility known at the decision, m: one-day move for THIRDS. Uses values up to the decision only."""
    n = len(l); o = np.zeros(n); st = 0; p0 = pk = M = s0 = 0.; age = 0; armed = False; wait = np.nan
    for i in range(n):
        if not on[i]: st = 0; wait = np.nan; armed = False; continue
        if st == 0:
            if mode == THIRDS and wait == wait and not l[i] > wait: continue
            st = 1; p0 = pk = l[i]; age = 0; armed = False; M = (m[i] * a ** .5 if mode == THIRDS else v60[i] * 10 ** .5); s0 = v20[i]
            if not M > 0: M = .03 * 10 ** .5
            o[i] = .5 if mode in (HALFT, PROOF) else 1 / 3 if mode == THIRDS else 1.; continue
        age += 1; r = l[i] - p0
        if mode == THIRDS:
            if e > 0 and r <= (0. if st == 3 else -.5 * M): st = 0; wait = p0; continue
            st = max(st, 3 if r >= M else 2 if r >= .5 * M else 1); o[i] = st / 3; continue
        if st == 2:                                            # sold early, waiting
            if mode == TRAIL and l[i] > pk: st = 1; pk = l[i]; s0 = v20[i]; o[i] = 1.
            continue
        pk = max(pk, l[i])
        if mode == STOP and r <= -a * M: st = 2; continue
        if mode == TARGET and r >= a * M: st = 2; continue
        if mode == BE:
            if r >= a * M: armed = True
            if armed and r <= 0: st = 2; continue
        if mode == TIME and age >= a: st = 2; continue
        if mode == TRAIL and l[i] <= pk - a * s0: st = 2; continue
        if mode == HALFT: o[i] = .5 if age < a else 1.; continue
        if mode == PROOF: armed = armed or r >= a * M; o[i] = 1. if armed else .5; continue
        if mode == BEHIND: o[i] = a if r < 0 else 1.; continue
        o[i] = 1.
    return o
def rs(mode, a=0., e=0.):
    """Rule factory: fun(price series, trend on) -> f."""
    def f(c, on, move=None):
        l = np.log(np.asarray(c, float)); r = pd.Series(np.diff(l, prepend=l[0])); v60 = np.sqrt((r ** 2).rolling(60, min_periods=20).mean()).fillna(.03).values; v20 = np.sqrt((r ** 2).ewm(halflife=20, adjust=False).mean()).fillna(.03).values
        return fs(l, np.asarray(on, bool), v60, v20, mode, float(a), float(e), v60 if move is None else np.asarray(move, float))
    return f
def ewvol(x):
    """Engine's own volatility: exponential average of squared returns started at the first return."""
    r = np.r_[np.nan, x[1:] / x[:-1] - 1]; return pd.Series(r ** 2).ewm(alpha=1 - F.LAM, adjust=False).mean().values ** .5
# ------------------------------------------------------------------ simulators (qlib's, plus: a change of the rule's state always trades)
@njit(cache=True)
def _sim(r, f, s, v, delay, brake, c0, c1, force):
    # as the engine: a full entry smaller than the .2 band waits; other changes of the rule's state trade at once
    n = len(r); H = np.zeros(n); C = np.zeros(n); held = prev = 0.; eq = pk = 1.; was = 0.
    for i in range(n):
        if i and brake: eq *= 1 + (prev if delay else held) * r[i]; pk = max(pk, eq)
        w = min(f[i] * s[i] * (.5 if brake and eq < .85 * pk else 1.), .85 if brake else 9.); prev = held
        go = abs(w - held) > .2 or (w == 0 and held > 0) or (force and abs(f[i] - was) > 1e-9 and not (was == 0 and f[i] >= 1)); new = w if go else held
        C[i] = abs(new - held) * (c0 + c1 * v[i]); held = new; was = f[i]; H[i] = held
    return H, C
P6 = GP = None
def data():
    global P6, GP
    if P6 is None: P6 = px6(); GP = gold_px(); GP = GP[GP.index < END]
    return P6, GP
def on_btc(q, n=30): return (q.values > q.shift(n).values)
def btc(fun=None, cost=1., late=0, hours=HOURS, p=None, force=True, step=1460, books=False, hold=False):
    """fun(q, h) -> f at the daily decisions of the book at hour h; None = MINT's 30-day rule. Mean of the books by day."""
    p = data()[0] if p is None else p; O, HH = {}, {}
    for h in hours:
        q = p[p.index.hour == h]; x = q.values; v = ewvol(x); s = np.where(np.isfinite(v), np.minimum(.4 / (np.nan_to_num(v, nan=1.) * ann), 1.), 0.); f = on_btc(q).astype(float) if fun is None else np.nan_to_num(np.asarray(fun(q, h), float)); f = np.r_[np.zeros(late), f[:len(f) - late]] if late else f
        H, C = _sim(np.r_[0., x[1:] / x[:-1] - 1], f, s, np.nan_to_num(v, nan=.04), 0, 1, .0008 * cost, .02 * cost, force); hh = pd.Series(H, q.index).reindex(p.index).ffill().shift(1).fillna(0); c = pd.Series(C, q.index).reindex(p.index).fillna(0); O[h] = day((hh * p.diff() / q.reindex(p.index).ffill().shift(1)).fillna(0) - c - hh * .03 / step); HH[h] = day(hh) / (step / 365)
    X = pd.DataFrame(O); return (X.mean(axis=1), pd.DataFrame(HH).mean(axis=1), X) if hold else X if books else X.mean(axis=1)
IR = None
def tbill():
    global IR
    if IR is None: a = pd.read_csv(f"{b.RAW}/t3/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; a = pd.to_numeric(a, errors="coerce"); a = a[a.index < END].reindex(pd.date_range(a.index[0], END - D)).ffill().shift(2); IR = (np.maximum(a / 100 - .0025, 0) / 365).fillna(0)
    return IR
def gold_gld(fun=None, cost=1., late=0, g=None, force=True, hold=False, cash=True):
    """MINT's gold rule on a price series (GLD): decided at a close, filled at the next. Session dates. Idle money earns T-bills."""
    g = data()[1] if g is None else g; x = g.values; v = ewvol(x); s = np.where(np.isfinite(v), np.minimum(.12 / (np.nan_to_num(v, nan=1.) * 252 ** .5), 1.), 0.); f = gold_on(g).astype(float) if fun is None else np.nan_to_num(np.asarray(fun(g, 0), float)); f = np.r_[np.zeros(late), f[:len(f) - late]] if late else f; r = np.r_[0., x[1:] / x[:-1] - 1]
    H, C = _sim(r, f, s, np.nan_to_num(v, nan=.01), 1, 1, .0012 * cost, .02 * cost, force); H = pd.Series(H, g.index); h = H.shift(2).fillna(0); o = h * r - pd.Series(C, g.index).shift(1).fillna(0)
    if cash: dd = pd.Series(g.index, g.index).diff().dt.days.fillna(1); o = o + (1 - h) * tbill().reindex(g.index).ffill().fillna(0) * dd
    return (o, h) if hold else o
GW = None
def gold_world():
    global GW
    if GW is None:
        P, days = Q.gold_world(); pg = 100 * np.cumprod(1 + P["rg"], 1); c = pd.Series(pg[0], days); GW = P, days, pg, c, c[P["dg"][0]]
    return GW
def gold(fun=None, cost=1., late=0, force=True, hold=False):
    """MINT's gold half in the engine itself (gold futures, calendar-day averages, next-close fill, T-bills on idle money, profit dated as MINT books it). fun(c, h) sees trading days only."""
    P, days, pg, c, ct = gold_world(); base = Q.BASE("A0", "gold", pg)
    if fun is None: S = base
    else: cx = gold_long(); f = np.nan_to_num(np.asarray(fun(cx, 0), float))[-len(ct):]; f = np.where(ct.index < ct.index[0] + 200 * D, f * base[0][P["dg"][0]], f); f = np.r_[np.zeros(late), f[:len(f) - late]] if late else f; S = pd.Series(f, ct.index).reindex(days).ffill().fillna(0).values[None]
    Q.V.signal = lambda rule, a, x: S
    try: H, N, _, _ = Q.V.leg("gold", pg, P["dg"], P["fg"], P["ir"], "A0", cost, on_change=fun is not None and force, **Q.Z.NEW)
    finally: Q.V.signal = Q.BASE
    o = pd.Series(F.realised("gold", N, P["dg"])[0], days); return (o, pd.Series(H[0], days)) if hold else o
GL = None
def gold_long():
    """Engine gold with older futures prices (2000 on) in front, so that long look-backs are ready in 2015."""
    global GL
    if GL is None: ct = gold_world()[4]; o = Q.repair(Q.yh("GCF").adj); o = o[o.index < ct.index[0]]; GL = pd.concat([o * float(ct.iloc[0] / o.iloc[-1]), ct])
    return GL
REF = {}
def ref(a, c=1.):
    if (a, c) not in REF: REF[a, c] = (btc if a == "btc" else gold)(None, c, hold=True)[:2]
    return REF[a, c]
def account(fb=None, fg=None, cost=1., late=0, force=True):
    """Best MINT with the rule in one or both halves; also the rule's holding against MINT's in each half."""
    M = b.mint(); o = M.best.copy(); k = {}
    for a, f in (("btc", fb), ("gold", fg)):
        if f is None: continue
        n, h = (btc if a == "btc" else gold)(f, cost, late, force=force, hold=True)[:2]; m, h0 = ref(a, cost); d = n - m; o = o + .5 * d.reindex(o.index).fillna(0); k[a] = float(h[T0:].mean() / h0[T0:].mean())
    return o, k
def judge(fb=None, fg=None, start=None, end=None, force=True, parts=True):
    """Full real-history record of a rule: twin, doubled costs, a day late, each half alone. Returns record and account."""
    n, k = account(fb, fg, force=force); tw = b.multiply(**{dict(btc="mb", gold="mg")[a]: pd.Series(v, n.index) for a, v in k.items()})[0]; r = b.evaluate(n, twin=tw, x2=account(fb, fg, 2., force=force)[0], late=account(fb, fg, 1., 1, force)[0], start=start, end=end, capital=0., extra=dict(holding_against_mint=k))
    if parts and fb is not None and fg is not None: r["by_half"] = {a: {q: e[q] for q in ("eq_pp", "se", "lo", "hi", "p")} for a, e in (("bitcoin", b.evaluate(account(fb, None, force=force)[0], start=start)), ("gold", b.evaluate(account(None, fg, force=force)[0], start=start)))}
    return r, n
def eq(n, **k): e = b.evaluate(n, **k); return dict(eq_pp=round(e["eq_pp"], 2), se=round(e["se"], 2))
# ------------------------------------------------------------------ other markets
MK, PREF = {}, {}
def pan(c, f, fee_, force=True):
    x = c.values; v = ewvol(x); u = pd.Series(v).expanding(60).median().values; ok = np.isfinite(u); s = np.where(ok, np.minimum(.8 * np.nan_to_num(u, nan=1.) / np.nan_to_num(v, nan=1.), 1.), 0.); r = np.r_[0., x[1:] / x[:-1] - 1]; H, C = _sim(r, np.nan_to_num(np.asarray(f, float)), s, np.nan_to_num(v), 1, 0, fee_, 0., force); H = pd.Series(H, c.index); k = (.1 / 252 ** .5 / pd.Series(u, c.index)).shift(2); return (H.shift(2) * r - pd.Series(C, c.index).shift(1)) * k
def coins():
    """Daily closes (00:00 UTC) of big coins except Bitcoin: from the full archive when it is there, else ten coins from hourly files."""
    f = f"{TR}/coins_daily.parquet"
    if not os.path.exists(f):
        import glob, zipfile; O = {}
        for s in "ETH SOL XRP DOGE ADA LTC LINK BCH AVAX DOT".split():
            L = []
            for z in sorted(glob.glob(f"{b.RAW}/coins/{s}/*.zip")): q = zipfile.ZipFile(z); a = pd.read_csv(q.open(q.namelist()[0]), header=None, usecols=[0, 4]); a = a[pd.to_numeric(a[0], errors="coerce").notna()].astype(float); L.append(a)
            a = pd.concat(L); t = pd.to_datetime(np.where(a[0] > 1e14, a[0] / 1e6, a[0] / 1e3), unit="s") + pd.Timedelta(hours=1); c = pd.Series(a[4].values, t).sort_index(); c = c[c.index.hour == 0]; c.index = c.index - D; O[s] = c[c.index < END]
        pd.DataFrame(O).to_parquet(f)
    return {k: v.dropna() for k, v in pd.read_parquet(f).items()}
def mk(role):
    if role not in MK:
        if role == "gold_old": MK[role] = {"GC": Q.repair(Q.yh("GCF").adj[:"2015-07-19"])}
        elif role == "coin": MK[role] = coins()
        else: MK[role] = markets(role)
    return MK[role]
SEGS = (("gold futures 2001 to mid-2015", "gold_old", "2001-06-01", "2015-07-19"), ("practice markets 2001-2014", "p", "2001-01-01", "2014-12-31"), ("practice markets 2015-2025", "p", "2015-01-01", "2025-06-30"), ("exam markets 2001-2014", "e", "2001-01-01", "2014-12-31"), ("exam markets 2015-2025", "e", "2015-01-01", "2025-06-30"), ("ten big coins 2018-2025", "coin", "2018-01-01", "2025-06-30"))
def msig(c, coin): return on_btc(c) if coin else gold_on(c)
def book_(X):
    G = {}
    for m, s in X.items(): G.setdefault(group(m) if m[0] != "~" else "coin", {})[m] = s
    Z = pd.DataFrame({g: pd.DataFrame(d).mean(axis=1) for g, d in G.items()}).sort_index(); return Z
def evidence(fun, segs=SEGS, fun_coin=None, force=True, base=None):
    """fun(c, on) -> f on every market against MINT's rule there. Points a year at 10% risk; pooled over the segments by precision."""
    P = []; done = {}
    for nm, role, lo, hi in segs:
        if role not in done:
            A, B_ = {}, {}
            for m, c in mk(role).items():
                if len(c) < 400: continue
                co = role == "coin"; f = fun_coin if co and fun_coin else fun; on = msig(c, co); key = ("~" + m) if co else m; fe = .0015 if co else fee(m)
                if (role, m) not in PREF: PREF[role, m] = pan(c, on.astype(float), fe)
                A[key] = PREF[role, m] if base is None else pan(c, base(c, on), fe, force); B_[key] = pan(c, f(c, on), fe, force)
            done[role] = book_(A), book_(B_), len(A)
        a, x, n = done[role]; a, x = a[lo:hi], x[lo:hi]; w = 1 / a.std().replace(0, np.nan); a, x = (a.fillna(0) * w).sum(axis=1), (x.fillna(0) * w).sum(axis=1); k = 10 / (252 ** .5 if role != "coin" else 365 ** .5); g, se, p = months_boot(a, x); P.append(dict(name=nm, value=g, se=se, p=p, markets=n))
    w = np.array([1 / max(q["se"], .05) ** 2 for q in P]); v = np.array([q["value"] for q in P]); m = float((w * v).sum() / w.sum()); s = float(w.sum() ** -.5); from_ = b.st.norm.sf(m / s); return dict(measure="gain of the rule over MINT's rule on other markets, points a year at 10% risk, pooled by precision (segments of the same years are not fully independent)", improvement=m, se=s, p=float(from_), n=int(sum(q["markets"] for q in P)), periods=P)
# ------------------------------------------------------------------ made-up prices
def lab_state(R, asset):
    """MINT's trend state and full size on many paths; column t = known after day t."""
    lp = np.cumsum(np.log1p(R), 1); on = np.zeros(R.shape, bool)
    if asset == "btc": on[:, 30:] = lp[:, 30:] > lp[:, :-30]
    else: pg = np.exp(lp); c = np.cumsum(np.c_[np.zeros(len(pg)), pg], 1); on[:, 200:] = (c[:, 201:] - c[:, 151:-50]) / 50 > (c[:, 201:] - c[:, 1:-200]) / 200
    v = pd.DataFrame((R ** 2).T).ewm(alpha=.034, adjust=False).mean().values.T; tg, ppy = (.4, 365) if asset == "btc" else (.12, 252); return lp, on, np.minimum(tg / np.sqrt(np.maximum(v, 1e-9) * ppy), .85)
def lab(fun, asset="btc", n=150, **k):
    """fun(c, on) -> f, run path by path on the bench's made-up prices in place of MINT's rule."""
    def fn(R):
        lp, on, s = lab_state(R, asset); H = np.zeros_like(R)
        for i in range(len(R)): H[i, 1:] = (np.minimum(np.nan_to_num(np.asarray(fun(pd.Series(np.exp(lp[i])), on[i]), float)) * s[i], .85))[:-1]
        return H
    return b.lab_price(fn, asset, n, **k)
# ------------------------------------------------------------------ trades
def episodes(on): z = np.flatnonzero(np.diff(np.r_[0, np.asarray(on, int), 0])); return list(zip(z[::2], z[1::2]))
def trades(fb=None, fg=None, start="2015-07-20"):
    """MINT's own trades (signal on to off): net result of each under the rule, as a share of the half's money. All four Bitcoin books, gold."""
    p, g = data(); T = []; X = btc(fb, books=True)
    for h in HOURS:
        q = p[p.index.hour == h]; c = X[h].cumsum()
        for s, e in episodes(on_btc(q)): u, v = q.index[s], q.index[min(e, len(q) - 1)]; T.append(("btc", h, u, v, c.asof(v.normalize()) - c.asof(u.normalize() - (D if h == 0 else D))))
    z = gold(fg).cumsum(); g = gold_world()[4]
    for s, e in episodes(gold_on(g)): u, v = g.index[s], g.index[min(e + 1, len(g) - 1)] + D; v = min(v, z.index[-1]); T.append(("gold", 0, u, v, z[v] - z[u]))
    T = pd.DataFrame(T, columns=["half", "book", "start", "end", "r"]); return T[T.start >= start].reset_index(drop=True)
