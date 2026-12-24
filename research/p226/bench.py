"""Project 226 test bench: one yardstick for all 226 entries, on real history and in made-up markets. Paper research. Nothing dated 2025-07-01 or later is read.
Real:  evaluate(new) compares a changed account with the best MINT.   apply_clue(z, asset, fmt) turns any clue into money in the same five ways the lab uses.
Lab:   lab_clue(fmt, ...) hides a clue of known strength in made-up markets and measures the same money.   lab_price(fn) runs a price-only rule on made-up prices."""
import json, os
import numpy as np, pandas as pd
from scipy import stats as st
RAW = os.environ.get("E8_RAW", "/tmp/e8/raw"); END = pd.Timestamp("2025-07-01"); D = pd.Timedelta(days=1); BLOCK = 91; HERE = os.path.dirname(os.path.abspath(__file__))
COST = dict(btc=.0010, gold=.0005); START = pd.Timestamp("2015-07-20"); LAG = dict(btc=0, gold=1)   # gold orders fill at the next close, as in MINT
FORMATS = ("direction", "size", "filter", "derisk", "boost")

# ------------------------------------------------------------------ data
def mint(start=START, end=END - D):
    """Best MINT (version 1 + four-part split). best = .5 btc + .5 gold + .5 carry. h_btc, h_gold = daily holding of each half (0 to .85), decided before the day's return.
    Gold profit is booked one day after the session it was earned in, so its holding is moved with it."""
    x = pd.read_parquet(f"{RAW}/t3/best.parquet").fillna(0); e = pd.read_parquet(f"{RAW}/t3/exposure.parquet"); x["h_btc"], x["h_gold"] = e.btc.reindex(x.index).fillna(0), e.gold.shift(1).reindex(x.index).fillna(0); assert x.index.max() < END; return x[start:end]
def rets():
    """Daily return of Bitcoin (calendar day, UTC) and gold (GLD, session date; zero on closed days)."""
    p = pd.read_parquet(f"{RAW}/t3/px.parquet"); assert p.index.max() < END; return p

# ------------------------------------------------------------------ statistics
def _sums(cols, L, B, seed):
    X = np.asarray(cols, float); n = X.shape[1]; L = min(L, max(2, n // 4)); k = n // L; C = np.c_[np.zeros(len(X)), np.cumsum(X, 1)]; a = np.random.default_rng(seed).integers(0, n - L + 1, (B, k)); return (C[:, a + L] - C[:, a]).sum(2) / (k * L)
def gain(base, new, ppy=365, L=BLOCK, B=4000, seed=1):
    """new against base after new is scaled to base's risk. Points a year, block-bootstrap error, one-sided p, 90% range."""
    x, y = np.asarray(base, float), np.asarray(new, float); f = lambda mx, xx, my, yy: 100 * ppy * (my / np.sqrt(np.maximum(yy - my * my, 1e-18)) * np.sqrt(np.maximum(xx - mx * mx, 0)) - mx)
    v = float(f(x.mean(), (x * x).mean(), y.mean(), (y * y).mean())); s = f(*_sums([x, x * x, y, y * y], L, B, seed)); c = s - s.mean(); return dict(gain=v, se=float(s.std()), p=float((c >= v - 1e-12).mean()), lo=v - float(np.quantile(c, .95)), hi=v - float(np.quantile(c, .05)))
def raw_gain(base, new, ppy=365, L=BLOCK, B=4000, seed=1):
    d = np.asarray(new, float) - np.asarray(base, float); s = 100 * ppy * _sums([d], L, B, seed)[0]; return dict(gain=100 * ppy * float(d.mean()), se=float(s.std()))
def link(x, y, L=BLOCK, B=2000, seed=1):
    """Rank link of a clue with what follows, block-bootstrap error (blocks of rows), one-sided p."""
    a = pd.DataFrame(dict(x=np.asarray(x, float), y=np.asarray(y, float))).replace([np.inf, -np.inf], np.nan).dropna(); n = len(a); a = a.rank().apply(lambda s: (s - s.mean()) / s.std()); v = float((a.x * a.y).mean()); s = _sums([(a.x * a.y).values], min(L, max(5, n // 8)), B, seed)[0]; e = float(s.std()); return dict(link=v, se=e, p=float(st.norm.sf(v / e)) if e > 0 else 1., n=n, lo=v - 1.645 * e, hi=v + 1.645 * e)
def power(true, se, alpha=.05): return float(st.norm.sf(st.norm.isf(alpha) - true / se)) if se > 0 else 1.
def sharpe(x, ppy=365): x = np.asarray(x, float); s = x.std(); return float(x.mean() / s * ppy ** .5) if s > 0 else 0.
def drawdown(x): e = np.cumprod(1 + np.asarray(x, float)); return float((e / np.maximum.accumulate(np.r_[1, e])[1:] - 1).min())
def expected_value(trades):
    """Poker view of a list of net trade results (fractions): chance of winning, average win and loss, expected value."""
    t = np.asarray(trades, float); t = t[np.isfinite(t)]; w, l = t[t > 0], t[t <= 0]; return dict(trades=len(t), won=float((t > 0).mean()) if len(t) else None, avg_win_pct=100 * float(w.mean()) if len(w) else None, avg_loss_pct=100 * float(l.mean()) if len(l) else None, ev_pct=100 * float(t.mean()) if len(t) else None, ev_se_pct=100 * float(t.std() / max(len(t), 1) ** .5) if len(t) else None)

# ------------------------------------------------------------------ real history: the common yardstick
def evaluate(new, twin=None, x2=None, late=None, start=None, end=None, turnover=None, capital=None, extra=None):
    """new: daily net return of the changed account (Series). Compared with best MINT on the same days. twin: account with the same average exposure and no clue. x2, late: accounts at doubled costs and one day late."""
    new = new.dropna(); M = mint()["best"]; ix = M.index.intersection(new.index); ix = ix[(ix >= pd.Timestamp(start or "1900")) & (ix <= pd.Timestamp(end or "2100"))]; b, n = M[ix], new[ix]; g = gain(b, n); r = raw_gain(b, n); yr = ix.year
    k = b.std() / n.std() if n.std() > 0 else 1.; d = n * k - b; Y = {int(y): round(100 * float(d[yr == y].sum()), 2) for y in np.unique(yr)}; by = max(Y, key=Y.get); q = yr != by
    B = rets().btc.reindex(ix).fillna(0); Q = ix.to_period("Q"); qr = B.groupby(Q).transform(lambda z: (1 + z).prod() - 1); v = B.rolling(30, min_periods=10).std(); med = v.median(); P = lambda m: round(36500 * float(d[m].mean()), 2) if m.sum() > 20 else None
    m = B.groupby(ix.to_period("M")).apply(lambda z: (1 + z).prod() - 1); top = m.nlargest(max(3, round(.2 * len(m)))).index; t = np.isin(ix.to_period("M"), top)
    o = dict(window=[str(ix[0])[:10], str(ix[-1])[:10]], days=len(ix), raw_pp=r["gain"], raw_se=r["se"], eq_pp=g["gain"], se=g["se"], lo=g["lo"], hi=g["hi"], p=g["p"], worst_fall_mint=100 * drawdown(b), worst_fall_new=100 * drawdown(n), sharpe_mint=sharpe(b), sharpe_new=sharpe(n), by_year=Y, without_best_year_pp=gain(b[q], n[q])["gain"] if q.sum() > 200 else None,
             by_market=dict(bull=P((qr > .2).values), bear=P((qr < -.1).values), sideways=P(((qr <= .2) & (qr >= -.1)).values), calm=P((v <= med).values), stormy=P((v > med).values)), kept_best_months=100 * float((n[t] * k).sum() / b[t].sum()) if b[t].sum() > 0 else None, turnover_per_year=turnover, capital_share=capital,
             chance_of_seeing={f"+{a}": round(power(a, g["se"]), 3) for a in (.1, .5, 1, 2, 3, 5)}, chance_of_seeing_own_size=round(power(max(g["gain"], 0), g["se"]), 3))
    for nm, s in (("twin", twin), ("x2cost", x2), ("late", late)):
        if s is not None: o[f"{nm}_pp"] = gain(s.reindex(ix).fillna(0), n)["gain"] if nm == "twin" else gain(b, s.reindex(ix).fillna(0))["gain"]
    if twin is not None: h = gain(twin.reindex(ix).fillna(0), n); o["over_twin"] = {i: h[i] for i in ("gain", "se", "p", "lo", "hi")}
    return o | (extra or {})
def add_stream(s, share=.2, cap=2.):
    """MINT plus an income stream (daily return ABOVE T-bills, after its own costs) held at `share` of MINT's risk; size from the last 180 days, two days old. Returns account, average money used."""
    b = mint()["best"]; s = s.reindex(b.index).fillna(0) if s.index[0] <= b.index[0] else s.reindex(b.index[b.index >= s.index[0]]).fillna(0); b = b[s.index]; v = s.rolling(180, min_periods=60).std().shift(2); vb = b.rolling(365, min_periods=60).std().shift(2); w = (share * vb / v).clip(upper=cap).replace([np.inf, -np.inf], np.nan); k = w.notna(); w = w[k]; return (b[k] + w * s[k]), float(w.mean())
def multiply(mb=None, mg=None, cm=1.):
    """MINT with its Bitcoin and gold holdings multiplied by mb, mg. The Series carry the date of the PROFIT they change: a clue known at the end of day d may first change Bitcoin profit dated d+1 and gold profit dated d+3 (next close, booked a day later). Cap .85 a half is kept."""
    M = mint(); o = M.best.copy(); turn = 0.
    for a, m in (("btc", mb), ("gold", mg)):
        if m is None: continue
        m = m.reindex(M.index).ffill().fillna(1.); h = M["h_" + a]; w = np.minimum(h * m, .85); q = (w / h.where(h > 1e-9)).fillna(1.); dt = (w - h).diff().abs().fillna(0); o += .5 * M[a] * (q - 1) - .5 * dt * COST[a] * cm; turn += .5 * float(dt.mean() * 365)
    return o, turn

def policy(z, fmt):
    """A clue in standard units (up = good) to a decision. direction: own long/short position. The others multiply MINT's holding."""
    z = np.clip(z, -2.5, 2.5)
    return dict(direction=z / 1.0, size=np.clip(1 + .5 * z, 0, 2), filter=np.where(z < -.84, 0., 1.), derisk=np.where(z < -1, .5, 1.), boost=np.where(z > 1, 1.5, 1.))[fmt]
def standard(x, n=365, mp=90):
    """Clue against its own past (rolling, own value left out)."""
    x = x.astype(float); b = x.shift(1).rolling(n, min_periods=mp); return ((x - b.mean()) / b.std()).replace([np.inf, -np.inf], np.nan).clip(-3, 3)
def _direction(z, r, cost, late, cm):
    """Long/short book sized to constant risk. z known at the end of day t, held on t+1."""
    v = (r ** 2).ewm(halflife=20, min_periods=20).mean() ** .5; w = (z.clip(-2.5, 2.5) * .10 / 365 ** .5 / v).clip(-1.5, 1.5).fillna(0); w = w.ewm(halflife=2).mean(); h = w.shift(1 + late).fillna(0); return h * r - h.diff().abs().fillna(0) * cost * cm, float(h.diff().abs().mean() * 365)
def apply_clue(z, asset="btc", fmt="size", extra_late=0):
    """Full real-history record for a clue. z: daily Series in standard units, value known by the END of its date (UTC). It acts from the next day."""
    z = z.dropna(); r = rets()[asset].reindex(z.index).fillna(0); late = extra_late
    if fmt == "direction":
        f = lambda l, c: add_stream(_direction(z, r, COST[asset], l + LAG[asset], c)[0]); n, w = f(late, 1.); return evaluate(n, x2=f(late, 2.)[0], late=f(late + 1, 1.)[0], turnover=_direction(z, r, COST[asset], late, 1.)[1] * w, capital=w)
    m = pd.Series(policy(z.values, fmt), z.index); k = "mb" if asset == "btc" else "mg"; f = lambda l, c: multiply(**{k: m.shift(1 + l + 2 * LAG[asset])}, cm=c); n, t = f(late, 1.); s = z.index[0]; M = mint(); h = M["h_" + asset][s:] > 0; c = float(m.shift(1 + 2 * LAG[asset]).reindex(M.index)[s:][h].mean()); tw = multiply(**{k: pd.Series(c, M.index)})[0]
    return evaluate(n, twin=tw, x2=f(late, 2.)[0], late=f(late + 1, 1.)[0], start=s, end=z.index[-1] + D, turnover=t, capital=0., extra=dict(average_multiple=c))

# ------------------------------------------------------------------ the laboratory
T_ = 3650; WARM = 260
def worlds(gen, n, seed, T=T_):
    """Daily returns of Bitcoin and gold on n paths. blocks: real days in 60-day blocks (2014-2020). wild: random volatility, fat tails, jumps and changing drift (a different maker, used for the final exam). shock: wild plus crashes of 25 to 45% spread over 1 to 3 days."""
    g = np.random.default_rng(seed); N = T + WARM
    if gen == "blocks":
        X = rets()["2014-10-01":"2020-12-31"][["btc", "gold"]].fillna(0).values; new = g.random((n, N)) < 1 / 60; new[:, 0] = True; s = g.integers(0, len(X), (n, N)); k = np.maximum.accumulate(np.where(new, np.arange(N), 0), 1); i = (np.take_along_axis(s, k, 1) + np.arange(N) - k) % len(X); return X[i, 0], X[i, 1]
    out = []
    for base, sr, lev in ((.036, .85, .1), (.0082, .45, 0.)):
        a = np.zeros(n); d = g.standard_normal(n); R = np.zeros((n, N)); e = g.standard_t(4, (n, N)) / 2 ** .5; u = g.standard_normal((n, N, 2))
        for t in range(N): a = .975 * a + .16 * u[:, t, 0]; d = .992 * d + .126 * u[:, t, 1]; R[:, t] = base * np.exp(a - .32) * (e[:, t] + (sr + 1.3 * d) / 19.1)
        if gen == "shock":
            for i in range(n):
                for t in g.integers(WARM, N - 5, 4): R[i, t:t + 1 + g.integers(0, 3)] += (-g.uniform(.12, .3) if base > .02 else -g.uniform(.02, .06))
        out.append(np.clip(R, -.6, .6))
    return out[0], out[1]
def rule(rb, rg):
    """MINT's trend rules on many paths: holdings known before each day. Small simplification: daily resizing without the no-trade band."""
    def hold(r, on, target, ppy):
        v = np.zeros(len(r)) + 1e-4; H = np.zeros_like(r)
        for t in range(1, r.shape[1]): v = .966 * v + .034 * r[:, t - 1] ** 2 if t > 1 else r[:, 0] ** 2 + 1e-6; H[:, t] = np.where(on[:, t - 1], np.minimum(target / np.sqrt(v * ppy), .85), 0.)
        return H
    lb = np.cumsum(np.log1p(rb), 1); on = np.zeros(rb.shape, bool); on[:, 30:] = lb[:, 30:] > lb[:, :-30]; pg = np.exp(np.cumsum(np.log1p(rg), 1)); c = np.cumsum(np.c_[np.zeros(len(pg)), pg], 1); on2 = np.zeros(rg.shape, bool); on2[:, 200:] = (c[:, 201:] - c[:, 151:-50]) / 50 > (c[:, 201:] - c[:, 1:-200]) / 200
    return hold(rb, on, .4, 365), hold(rg, on2, .12, 252)
def _clue(g, n, N, hl, active):
    phi = .5 ** (1 / hl); x = np.zeros((n, N)); e = g.standard_normal((n, N)); x[:, 0] = e[:, 0]
    for t in range(1, N): x[:, t] = phi * x[:, t - 1] + (1 - phi * phi) ** .5 * e[:, t]
    if active < 1: ep = np.repeat(g.random((n, N // 5 + 1)) < active, 5, 1)[:, :N]; x = x * ep
    return x, phi
STRENGTH = dict(none=0., weak=.03, moderate=.07, strong=.15)
def _account(rb, rg, x, asset, fmt, late, cm, markets, g):
    hb, hg = rule(rb, rg); cb, cg = COST["btc"], COST["gold"]; t_ = lambda h: np.abs(np.diff(h, axis=1, prepend=0)); base = .5 * (hb * rb - t_(hb) * cb) + .5 * (hg * rg - t_(hg) * cg); L = 1 + late; z = np.c_[np.zeros((len(x), L)), x[:, :-L]]; r, h, c = (rb, hb, cb) if asset == "btc" else (rg, hg, cg)
    if fmt in ("direction", "stream"): return base, r, z, c
    m = policy(z, fmt); w = np.minimum(h * m, .85); new = base + .5 * (w - h) * r - .5 * (t_(w) - t_(h)) * c * cm; return base, new, None, None
def lab_clue(fmt, asset="btc", h=5, halflife=5, active=1., markets=1, late=0, link_measured=None, n=150, seed=7000001, exam=True, cost=None):
    """Money from a hidden clue when it is used exactly as `fmt` says. link = correlation with the next h days. markets > 1: the clue exists separately in that many independent markets (format stream or direction).
    exam=False: practice maker (blocks). exam=True: worlds from another maker (wild, shock) with other seeds. Points a year at equal risk against MINT's rule, average over worlds and its error; found = share of worlds where a yearly-block t-test would call it significant."""
    S = list(STRENGTH.items()) + ([("as_measured", float(link_measured))] if link_measured is not None else []) + [("misleading", None), ("fading", None), ("strong_late", .15), ("strong_double_cost", .15), ("strong_in_crashes", .15)]; O = {}
    for j, (nm, rho) in enumerate(S):
        sd = seed + 1000 * j + (0 if exam else 500000); g = np.random.default_rng(sd); gen = "blocks" if not exam else "shock" if nm == "strong_in_crashes" else "wild"; N = T_ + WARM; rb, rg = worlds(gen, n, sd + 1); x, phi = _clue(g, n, N, halflife, active); k = h ** .5 * (1 - phi) / (1 - phi ** h); t = np.arange(N) / N
        beta = np.full(N, (rho or 0.) * k) if rho is not None else (np.where(t < 1 / 3, .10, -.10) * k if nm == "misleading" else np.clip(.15 * (1 - 2 * t), 0, None) * k); beta = beta / max(active, 1e-9) ** .5 if active < 1 else beta
        l = late + (nm == "strong_late"); cm = 2. if nm == "strong_double_cost" else 1.; q = lambda r: pd.DataFrame(r.T).ewm(halflife=20, min_periods=5).std().shift(1).bfill().values.T
        def plant(r, x, beta): s = q(r); y = r.copy(); y[:, 1:] += beta[1:] * x[:, :-1] * s[:, 1:]; return np.clip(y, -.6, .6)
        if asset == "btc": rb = plant(rb, x, beta)
        else: rg = plant(rg, x, beta)
        a = _account(rb, rg, x, asset, fmt, l, cm, markets, g); base = a[0][:, WARM:]
        if fmt in ("direction", "stream"):
            c = a[3] if cost is None else cost; P = 0.
            for m in range(min(markets, 12)):
                if m == 0: r, zz = a[1], a[2]
                else: r0 = worlds(gen, n, sd + 31 * m)[m % 2]; x2, _ = _clue(np.random.default_rng(sd + 77 * m), n, N, halflife, active); r = plant(r0, x2, beta); zz = np.c_[np.zeros((n, 1 + l)), x2[:, :-1 - l]]
                w = np.clip(np.clip(zz, -2.5, 2.5) * .10 / 365 ** .5 / np.maximum(q(r), 1e-4), -1.5, 1.5); w = pd.DataFrame(w.T).ewm(halflife=2).mean().values.T; P = P + w * r - np.abs(np.diff(w, axis=1, prepend=0)) * c * cm
            P = P[:, WARM:] * (markets / min(markets, 12)) ** 0; k_ = .2 * base.std(1, keepdims=True) / np.maximum(P.std(1, keepdims=True), 1e-9); new = base + np.minimum(k_, 3.) * P
        else: new = a[1][:, WARM:]
        sb, sn = base.std(1), np.maximum(new.std(1), 1e-9); G = 36500 * (new.mean(1) / sn * sb - base.mean(1)); d = new * (sb / sn)[:, None] - base; blk = d[:, :T_ // 91 * 91].reshape(n, -1, 91).mean(2); tt = blk.mean(1) / np.maximum(blk.std(1), 1e-12) * blk.shape[1] ** .5
        b20 = np.argsort(-base[:, :T_ // 30 * 30].reshape(n, -1, 30).sum(2), 1)[:, :T_ // 30 // 5]; nm_ = (new * (sb / sn)[:, None])[:, :T_ // 30 * 30].reshape(n, -1, 30).sum(2); bm = base[:, :T_ // 30 * 30].reshape(n, -1, 30).sum(2)
        O[nm] = dict(gain=round(float(G.mean()), 2), se=round(float(G.std() / n ** .5), 2), worlds_better=round(float((G > 0).mean()), 2), found=round(float((tt > 1.67).mean()), 2), kept_best_months=round(100 * float(np.take_along_axis(nm_, b20, 1).sum() / np.take_along_axis(bm, b20, 1).sum()), 0))
    return dict(format=fmt, asset=asset, horizon_days=h, clue_halflife=halflife, active_share=active, markets=markets, extra_late=late, worlds=n, maker="wild/shock (final exam)" if exam else "blocks (practice)", seed=seed, results=O)
def lab_price(fn, asset="btc", n=150, seed=7500001, cm=1., mode="replace"):
    """fn(R) takes daily returns [paths, days] and returns the holding for each day known before that day (use only R[:, :t] for day t). replace: takes the place of MINT's half in that market. add: added as an income stream at 20% of risk.
    Worlds: noise (days shuffled, no pattern of any kind), blocks (real 60-day blocks), wild (final exam), shock, trending (positive memory), reverting (falls recover)."""
    O = {}
    for j, nm in enumerate(("noise", "blocks", "wild", "shock", "trending", "reverting")):
        sd = seed + 1000 * j; g = np.random.default_rng(sd); rb, rg = worlds(nm if nm in ("blocks", "wild", "shock") else "wild", n, sd)
        if nm == "noise": i = np.argsort(g.random(rb.shape), 1); rb, rg = np.take_along_axis(rb, i, 1), np.take_along_axis(rg, i, 1)
        if nm in ("trending", "reverting"):
            for r in (rb, rg):
                s = r.std(1); f = np.zeros(len(r))
                for t in range(1, r.shape[1]): f = .95 * f + .05 * r[:, t - 1] / s; r[:, t] += (.35 if nm == "trending" else -.35) * f * s
        hb, hg = rule(rb, rg); t_ = lambda h: np.abs(np.diff(h, axis=1, prepend=0)); leg = lambda h, r, c, m=1.: .5 * (h * r - t_(h) * c * m); base = leg(hb, rb, COST["btc"]) + leg(hg, rg, COST["gold"]); r, c = (rb, COST["btc"]) if asset == "btc" else (rg, COST["gold"]); w = np.nan_to_num(fn(r)); other = leg(hg, rg, COST["gold"]) if asset == "btc" else leg(hb, rb, COST["btc"])
        s = 2 * leg(w, r, c, cm); new = other + s / 2 if mode == "replace" else base + s * .2 * base.std(1, keepdims=True) / np.maximum(s.std(1, keepdims=True), 1e-9); base, new = base[:, WARM:], new[:, WARM:]; G = 36500 * (new.mean(1) / np.maximum(new.std(1), 1e-9) * base.std(1) - base.mean(1)); O[nm] = dict(gain=round(float(G.mean()), 2), se=round(float(G.std() / n ** .5), 2), worlds_better=round(float((G > 0).mean()), 2))
    return dict(mode=mode, asset=asset, worlds=n, seed=seed, results=O)

# ------------------------------------------------------------------ the register
FIELDS = "code aim why_unresolved method_was_ok missing fixable fix alternative methods previous_estimate previous_uncertainty test_kind shares_test_with test corrected_result real lab forecast best_use uses_checked evidence_needed blocker unblocks goal evidence_level".split()
def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, (np.bool_, bool)): return bool(o)
    if isinstance(o, (int, np.integer)): return int(o)
    if isinstance(o, (float, np.floating)): return None if not np.isfinite(o) else round(float(o), 5)
    return o if o is None else str(o)
def put(team, code, series=None, **k):
    """Save one entry. series: daily account return of MINT with this entry applied (kept for the combined test)."""
    bad = [x for x in k if x not in FIELDS]; assert not bad, bad; d = f"{HERE}/teams/{team}/entries"; os.makedirs(d, exist_ok=True); json.dump(clean(dict(code=code, team=team, **k)), open(f"{d}/{code}.json", "w"), indent=1)
    if series is not None: os.makedirs(f"{RAW}/p226", exist_ok=True); assert series.index.max() < END; series.to_frame("r").to_parquet(f"{RAW}/p226/{code}.parquet")
