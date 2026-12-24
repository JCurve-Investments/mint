"""P226 mind: shared clue panels, learners and money. Every daily Series is dated d = value known by the end of day d (UTC). Run from /tmp/work/mind."""
import os, sys, json, glob, zipfile, importlib.util, functools, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats as st
sys.path.insert(0, "/home/user/mint/research/p226"); import bench as b
RAW, END, D = b.RAW, b.END, b.D; M_ = f"{RAW}/mind"; STORE = "/home/user/wt/ll06yn/research/timemachine/data/store"; CAL = pd.date_range("2000-01-01", END - D); TEAM = "mind"; H = 5
_s = importlib.util.spec_from_file_location("data3", "/home/user/wt/e8/research/edge1/inv3/data3.py"); data3 = importlib.util.module_from_spec(_s); _s.loader.exec_module(data3)
FUT = "ZW ZC ZS CT SB KC LE CL NG HO SI HG GC 6E 6J 6B 6A ZN ZB ES NQ".split(); FUT = [m for m in FUT]; NOGOLD = [m for m in FUT if m != "GC"]; ALL = FUT + ["GLD", "BTC"]; data3.GROUP["SI"] = "metal"; data3.LISTED["SI"] = "HKNUZ"
# ---------------------------------------------------------------- raw series
@functools.lru_cache(None)
def store(name, field="close", ff=10):
    a = pd.read_csv(f"{STORE}/{name}.csv.gz", usecols=["t", "available_at", field]); a = a[(a.t < "2025-07-01") & (a.available_at < "2025-07-01T00:00:01")]; s = pd.Series(pd.to_numeric(a[field], errors="coerce").values, pd.to_datetime(a.available_at.str[:19])).dropna().sort_index(); s.index = s.index.ceil("D") - D; s = s[~s.index.duplicated(keep="last")]; return s.reindex(CAL, method="ffill", tolerance=ff * D)
def yh(s): a = pd.read_csv(f"{RAW}/b1/{s}.csv", index_col=0, parse_dates=True); a = a[~a.index.duplicated(keep="last")]; return a[a.index < END]
def ff(s, n=6): return s.reindex(CAL, method="ffill", tolerance=n * D)
@functools.lru_cache(None)
def fut(m):
    """Log return by session of one future, contract jumps removed."""
    f = f"{RAW}/b1/{m}F.csv"; a = pd.read_csv(f, index_col=0, parse_dates=True).close; a = a[a > 0].dropna(); a = a[~a.index.duplicated(keep="last")].sort_index(); a = a[(a.index < END) & (a.index.dayofweek < 5)]; r = np.log(a).diff().clip(-.25, .25); k = data3.rolls(m, a.index); k = np.unique(np.r_[k, k + 1]).astype(int); k = k[(k > 0) & (k < len(r))]; r.iloc[k] = np.nan; return r
@functools.lru_cache(None)
def btc_px():
    a = store("y_btc"); return a.dropna()
@functools.lru_cache(None)
def gold_px(): return yh("GLD").adj.dropna()
def logret(m):
    if m == "GLD": return np.log(gold_px()).diff()
    if m == "BTC": c = btc_px(); c = c[c.index.dayofweek < 5]; return np.log(c).diff()
    return fut(m)
@functools.lru_cache(None)
def pool_raw():
    """Session returns of the 23 markets on a common weekday calendar; closed days are missing (never filled with a price of the same day)."""
    R = pd.DataFrame({m: logret(m) for m in ALL}); R = R[(R.index >= "2000-01-01") & (R.index < END) & (R.index.dayofweek < 5)]; return R[R.notna().sum(axis=1) > 8]
@functools.lru_cache(None)
def cot():
    c = pd.read_parquet(f"{M_}/cot.parquet"); c["t"] = pd.to_datetime(c.report_date_as_yyyy_mm_dd); n = lambda k: pd.to_numeric(c[k]); oi = n("open_interest_all"); c["n"] = (n("noncomm_positions_long_all") - n("noncomm_positions_short_all")) / oi; c["h"] = (n("comm_positions_short_all") - n("comm_positions_long_all")) / oi; c["m"] = c.m.str.replace("F$", "", regex=True); return c
def cz(k, ch, ix, lag=5):
    p = cot().pivot_table(index="t", columns="m", values=k); p["GLD"] = p["GC"]; p = p.reindex(columns=ALL); p = p.ffill(limit=2).diff(4) if ch else p; z = ((p - p.rolling(156, min_periods=52).mean()) / p.rolling(156, min_periods=52).std()).clip(-3, 3); z.index = z.index + lag * D; return z.reindex(ix, method="ffill", tolerance=12 * D)
CL = "m1 m3 m12 w1 level change hedgers volchg dollar vix".split()
@functools.lru_cache(None)
def pool():
    """Daily pool panel. X[date, market, clue], Y = next 5 sessions from the NEXT close over own volatility, V = daily volatility."""
    R = pool_raw(); ix = R.index; r0 = R.fillna(0); S = r0.cumsum(); V = R.ewm(halflife=40, min_periods=60).std().where(R.notna().rolling(20).sum() > 5).ffill(limit=5); n = lambda k: ((S - S.shift(k)) / (V * k ** .5)).clip(-3, 3); dx = store("y_dxy_lh").reindex(ix); vx = np.log(store("y_vix_lh").reindex(ix)); same = lambda a: pd.DataFrame(np.repeat(np.asarray(a)[:, None], len(ALL), 1), ix, ALL)
    P = dict(m1=n(21), m3=n(63), m12=n(252), w1=n(5), level=cz("n", 0, ix), change=cz("n", 1, ix), hedgers=cz("h", 0, ix), volchg=(np.log(R.rolling(10, min_periods=6).std() / V)).clip(-3, 3), dollar=same((np.log(dx / dx.shift(21)) / .025).clip(-3, 3)), vix=same(((vx - vx.rolling(252, min_periods=120).mean()) / vx.rolling(252, min_periods=120).std()).clip(-3, 3))); live = V.notna() & S.shift(252).notna() & (R.notna().cumsum() > 252)
    Y = ((S.shift(-6) - S.shift(-1)) / (V * 5 ** .5)).clip(-3, 3).where(live); Y = Y - Y.expanding(500).mean().shift(7).fillna(0); X = np.stack([P[k].reindex(columns=ALL).where(live).fillna(0).values for k in CL], 2); return X, Y, V.where(live), ix
# ---------------------------------------------------------------- own panels
def z2(x, n=730, mp=180): return b.standard(x, n, mp)
@functools.lru_cache(None)
def btc_panel():
    p = btc_px(); l = np.log(p); r = l.diff(); v = r.ewm(halflife=20, min_periods=30).std(); s60 = r.rolling(60).std(); X = pd.DataFrame(index=p.index); g = lambda s: s.reindex(p.index); X["trend"] = sum((((l - l.shift(k)) / (s60 * k ** .5)).clip(-3, 3)) for k in (28, 91, 182)) / 3; X["ma"] = np.sign(p.rolling(50).mean() - p.rolling(200).mean()); X["week"] = ((l - l.shift(7)) / (v * 7 ** .5)).clip(-3, 3); X["calm"] = -np.log(v / v.rolling(365, min_periods=100).median()).clip(-2, 2) * 2
    vo = g(store("y_btc", "volume")); vo = vo.where(vo > 0); X["attention"] = z2(np.log(vo.rolling(7).mean() / vo.rolling(182, min_periods=100).mean())); f = pd.read_csv(f"{STORE}/b_btc_funding_8h_v.csv.gz"); f = f[f.t < "2025-07-01"]; f = f.set_index(pd.to_datetime(f.t.str[:19])).funding_rate_8h; f = f.groupby((f.index - pd.Timedelta(seconds=1)).normalize()).sum(); X["funding"] = -z2(g(f.rolling(7).mean())); oi = store("b_btc_oi_1d", "open_interest_usd"); X["oi"] = -z2(g(np.log(oi / oi.shift(28)))); X["premium"] = z2(g((store("d_btc_dvol_1d") / 100) ** 2) - 365 * (r ** 2).rolling(30).mean())
    X = X.join(outside().reindex(p.index)[["risk5", "shares3m", "vixcalm", "dollar3m", "real3m"]].mul([1, 1, 1, -1, -1])); e = pd.read_csv(f"{RAW}/exflow.csv"); e.index = pd.to_datetime(e.time.str[:10]) + 2 * D; X["exflow"] = -z2(((e.FlowInExNtv - e.FlowOutExNtv).rolling(7).sum() / e.SplyExNtv).reindex(p.index).astype(float)); c = pd.read_parquet(f"{M_}/cm.parquet"); c.index = c.index + 2 * D; X["addresses"] = z2(np.log(c.AdrActCnt.rolling(28).mean() / c.AdrActCnt.rolling(182).mean()).reindex(p.index)); h30, h60 = c.HashRate.rolling(30).mean(), c.HashRate.rolling(60).mean(); below = h30 < h60; cr = (~below) & (below.astype(int).rolling(5).sum().shift(1) >= 5); d = pd.Series(np.arange(len(c)), c.index); d = d - d.where(cr).ffill(); X["hash"] = z2(np.exp(-d / 30).fillna(0).reindex(p.index)); X["issuance"] = z2(-np.log(c.IssTotUSD / c.IssTotUSD.rolling(365).mean()).reindex(p.index)); X["mvrv"] = z2(-np.log(c.CapMVRVCur).reindex(p.index)); y = ((l.shift(-5) - l) / (v * 5 ** .5)).clip(-3, 3); y = y - y.expanding(250).mean().shift(6).fillna(0); return X.replace([np.inf, -np.inf], np.nan), y, v
@functools.lru_cache(None)
def outside():
    """Outside markets, calendar days."""
    s, vx, dx, ry = store("y_spx_lh"), store("y_vix_lh"), store("y_dxy_lh"), store("f_dfii10_lh", "value"); l = np.log; O = pd.DataFrame(index=CAL); O["shares3m"] = np.tanh((s / s.shift(91) - 1) / .18); O["vixcalm"] = np.tanh((20 - vx) / 8); O["dollar3m"] = np.tanh((dx / dx.shift(91) - 1) / .08); O["real3m"] = np.tanh((ry - ry.shift(91)) / .5); O["risk5"] = (z2(l(s / s.shift(7))) - z2(l(vx / vx.shift(7)))) / 2; return O
@functools.lru_cache(None)
def gold_panel():
    p = store("y_gold_fut_lh").dropna(); q = gold_px(); ix = fut("GC").index; r = fut("GC").fillna(0); l = r.cumsum(); pp = np.exp(l); v = r.ewm(halflife=20, min_periods=30).std(); s60 = r.rolling(60).std(); X = pd.DataFrame(index=ix)
    X["trend"] = sum((((l - l.shift(k)) / (s60 * k ** .5)).clip(-3, 3)) for k in (21, 63, 252)) / 3; X["ma"] = np.sign(pp.rolling(50).mean() - pp.rolling(200).mean()); X["week"] = ((l - l.shift(5)) / (v * 5 ** .5)).clip(-3, 3); X["calm"] = -np.log(v / v.rolling(252, min_periods=100).median()).clip(-2, 2) * 2; O = outside().reindex(ix); X["vixcalm"] = -O.vixcalm; X["dollar3m"] = -O.dollar3m; X["real3m"] = -O.real3m; X["shares3m"] = -O.shares3m; X["flight"] = -O.risk5; X["crowding"] = -cz("n", 0, ix)["GLD"]; g = store("g_gpr_1d", "gprd"); X["warrisk"] = z2(np.log(g.rolling(7).mean() / g.rolling(182).mean())).reindex(ix); vo = yh("GLD").volume; vo = vo.where(vo > 0).reindex(ix); X["volume"] = b.standard(np.log(vo.rolling(5, min_periods=3).mean() / vo.rolling(126, min_periods=60).mean()), 504, 180)
    y = ((l.shift(-6) - l.shift(-1)) / (v * 5 ** .5)).clip(-3, 3); y = y - y.expanding(250).mean().shift(7).fillna(0); return X.replace([np.inf, -np.inf], np.nan), y, v
# ---------------------------------------------------------------- learners
PEN = 300.
def ridge(X, y, dates, mode="monthly", freeze="2012-12-31", pen=PEN, w=1., start=None, hl=36, every=1, known=8, reg=None):
    """X [rows, K], y, dates of the rows. Forecast for each row from weights that saw only outcomes finished before the first day of the month of the row. mode: frozen | monthly | forget | regime (reg: 0/1 per row). w: independent observations per row."""
    X = np.nan_to_num(np.asarray(X, float)); y = np.asarray(y, float); K = X.shape[1]; d = pd.DatetimeIndex(dates); mo = (d.year * 12 + d.month).values; kd = d + pd.Timedelta(days=known + 2); km = (kd.year * 12 + kd.month).values; m0, m1 = mo.min(), mo.max(); ok = np.isfinite(y); G = 2 if mode == "regime" else 1; A = np.zeros((G, m1 - m0 + 3, K, K)); c = np.zeros((G, m1 - m0 + 3, K)); rg = np.zeros(len(y), int) if reg is None else np.asarray(reg, int)
    for g in range(G):
        for m in np.unique(km[ok]):
            i = ok & (km == m) & ((rg == g) | (G == 1)); A[g, m - m0] = w * X[i].T @ X[i]; c[g, m - m0] = w * X[i].T @ y[i]
    P = np.eye(K); W = np.zeros((G, m1 - m0 + 1, K)); fm = pd.Timestamp(freeze); fm = min(fm.year * 12 + fm.month - m0, m1 - m0) if freeze else None; dec = .5 ** (1 / hl) if mode == "forget" else 1.; a = np.zeros((G, K, K)); u = np.zeros((G, K)); cur = np.zeros((G, K)); cn = np.zeros(G)
    for m in range(m1 - m0 + 1):                                                     # weights of month m use outcomes known in months before m
        if m > 0: a, u = dec * a + A[:, m - 1], dec * u + c[:, m - 1]
        if mode == "frozen":
            if m == fm + 1: cur[0] = np.linalg.solve(a[0] + pen * P, u[0])
        elif m % every == 0:
            if G == 1: cur[0] = np.linalg.solve(a[0] + pen * P, u[0])
            else: p0 = np.linalg.solve(a.sum(0) + pen * P, u.sum(0)); cur = np.stack([np.linalg.solve(a[g] + pen * P, u[g] + pen * p0) for g in (0, 1)])
        W[:, m] = cur
    f = np.einsum("ij,ij->i", X, W[rg if G > 1 else np.zeros(len(y), int), mo - m0]); f[~np.any(W[0] != 0, 1)[mo - m0]] = np.nan; return f, W
def rls(X, y, lam=.998, delta=10., H_=6, prior=None):
    """Daily recursive least squares; an outcome enters H_ rows later."""
    X = np.nan_to_num(np.asarray(X, float)); y = np.asarray(y, float); n, K = X.shape; th = np.zeros(K); P = np.eye(K) / delta; f = np.full(n, np.nan)
    for t in range(n):
        j = t - H_
        if j >= 0 and np.isfinite(y[j]): x = X[j]; g = P @ x / (lam + x @ P @ x); th = th + g * (y[j] - x @ th); P = (P - np.outer(g, x @ P)) / lam; P = (P + P.T) / 2
        f[t] = X[t] @ th if t > 250 else np.nan
    return f
def pool_fc(mode="monthly", freeze="2012-12-31", train=None, pen=PEN, clues=CL, **k):
    """Pooled model on the 23 markets; forecast frame for all markets. train: markets the weights learn from. Days of 23 markets count as about 5 independent markets, 5-day outcomes as a fifth."""
    X, Y, V, ix = pool(); c = [CL.index(q) for q in clues]; T, n = Y.shape; tr = np.array([m in (train or ALL) for m in ALL]); Yt = Y.values.copy(); Yt[:, ~tr] = np.nan; reg = np.repeat((X[:, 0, CL.index("vix")] > 0).astype(int)[:, None], n, 1).reshape(-1) if mode == "regime" else None; f, W = ridge(X[..., c].reshape(T * n, -1), Yt.reshape(-1), np.repeat(ix, n), mode, freeze, pen, w=5 / tr.sum() / 5, reg=reg, **k); f = pd.DataFrame(f.reshape(T, n), ix, ALL).where(V.notna()); return f, W
# ---------------------------------------------------------------- money
def ffd(z): return z.dropna().reindex(CAL).ffill(limit=6)
def score(f, n=730, mp=180): return b.standard(ffd(f), n, mp)
def bothsize(zb=None, zg=None, fmt="size", twin_mult=True, extra=None, start=None):
    """bench.apply_clue for the two halves together. zb, zg: daily scores in standard units, known at the end of their date."""
    M = b.mint(); mk = lambda z, a, l, c: None if z is None else pd.Series(b.policy(z.dropna().values, fmt), z.dropna().index).shift(1 + l + 2 * b.LAG[a]).reindex(M.index)
    f = lambda l, c: b.multiply(mk(zb, "btc", l, c), mk(zg, "gold", l, c), cm=c); n, t = f(0, 1.); s = max([z.dropna().index[0] for z in (zb, zg) if z is not None] + [pd.Timestamp(start or "2015-07-20")]); tw = {}
    for a, z in (("btc", zb), ("gold", zg)):
        if z is not None: h = M["h_" + a][s:] > 0; tw[a] = float(mk(z, a, 0, 1)[s:][h].mean())
    T = b.multiply(pd.Series(tw["btc"], M.index) if "btc" in tw else None, pd.Series(tw["gold"], M.index) if "gold" in tw else None)[0]; r = b.evaluate(n, twin=T, x2=f(0, 2.)[0], late=f(1, 1.)[0], start=s, turnover=t, capital=0., extra=dict(average_multiple=tw) | (extra or {})); return r, n[s:]
OWN = dict(btc=(.4, 365), gold=(.12, 252))
def ownsize(a):
    """MINT's volatility size whether the trend is on or not, known before the day of the return it applies to (Bitcoin d-1; gold d-2 with booking a day later, i.e. aligned with bench h_gold)."""
    r = b.rets()[a]; r = r if a == "btc" else r[r != 0]; v = (r ** 2).ewm(alpha=1 - .966, min_periods=30).mean() ** .5; s = np.minimum(OWN[a][0] / (v * OWN[a][1] ** .5), .85); s = s.reindex(b.mint().index, method="ffill"); return s
def band(w, k=.1):
    o = np.zeros(len(w)); c = 0.; v = w.fillna(0).values
    for i, x in enumerate(v):
        if abs(x - c) >= k or (x == 0 and c != 0): c = x
        o[i] = c
    return pd.Series(o, w.index)
def tbill():
    t = pd.read_csv(f"{RAW}/t3/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; return pd.to_numeric(t, errors="coerce").ffill().reindex(CAL, method="ffill").fillna(0) / 36500
def half(a, w, l=0, c=1., old=None):
    """Daily return of one whole half holding w (decided at the end of day d). Bitcoin earns from d+1 and pays 3% a year on the holding (MINT's funding case); gold from d+3 in bench dates (next close, booked a day later); idle money earns about what MINT's idle money earned (.1 and .55 of the T-bill)."""
    M = b.mint(); R = b.rets().reindex(M.index).fillna(0); r = R.btc if a == "btc" else R.gold.shift(1).fillna(0); x = w.reindex(CAL).ffill(limit=6).shift(1 + l + 2 * b.LAG[a]).reindex(M.index).fillna(0).clip(-.85, .85); t = x.diff().abs().fillna(0); o = M["h_" + a].diff().abs().fillna(0); return x * r - (c * t - (c - 1) * o) * b.COST[a] - (.03 / 365 * x.abs() if a == "btc" else 0) + tbill().reindex(M.index) * (.1 if a == "btc" else .55), x, float(t.mean() * 365)
def replace(wb=None, wg=None, twin=None, extra=None, start=None):
    """MINT with one or both halves held by another rule. twin: dict(wb=, wg=) = the same machinery with the no-clue or frozen holding; over_frozen compares the two."""
    M = b.mint()
    def f(W, l, c):
        o = M.best.copy(); t = 0.
        for a, w in W.items():
            if w is not None: p, x, q = half(a, w, l, c); o = o + .5 * (p - M[a]); t += .5 * q
        return o, t
    W = dict(btc=wb, gold=wg); n, t = f(W, 0, 1.); s = max([w.dropna().index[0] for w in W.values() if w is not None] + [pd.Timestamp(start or "2015-07-20")]); e = dict(average_holding_new_and_mint={a: [float(w.dropna()[s:].mean()), float(M["h_" + a][s:].mean())] for a, w in W.items() if w is not None}, **(extra or {})); tw = None
    if twin is not None: tw = f(twin, 0, 1.)[0]; e["over_frozen"] = vs(tw[s:], n[s:]); e["twin_eq_pp"] = b.gain(M.best[s:], tw[s:])["gain"]
    r = b.evaluate(n, twin=tw, x2=f(W, 0, 2.)[0], late=f(W, 1, 1.)[0], start=s, turnover=t, capital=0., extra=e); return r, n[s:]
@functools.lru_cache(None)
def rulehold(a):
    """MINT's plain trend rule in this file's machinery (one decision a day, band .1): the twin of every replacement."""
    p = btc_px() if a == "btc" else np.exp(fut("GC").fillna(0).cumsum()); on = (p > p.shift(30)) if a == "btc" else (p.rolling(50).mean() > p.rolling(200).mean()); return band((ownsize(a).reindex(p.index, method="ffill") * on).fillna(0))
def book(sc, mk=None, start="2004-01-01", cost=.0004, late=0, hold=1, longonly=False, every=None, R=None, V=None, gross=None):
    """Long/short (or long) book of many markets in daily steps. sc: frame of scores known at close t (sign and size). Each market: risk by its score over the usual score; filled at the next close (earns from t+2). Aimed at 10% yearly risk by its own trailing risk (two days old). Returns daily excess return on calendar days and turnover."""
    if R is None: R = pool_raw(); V = pool()[2]
    mk = mk or NOGOLD; S = sc[mk].copy(); S = S if every is None else S[np.r_[True, S.index.to_period("W")[1:] != S.index.to_period("W")[:-1]]].reindex(S.index).ffill(limit=6); u = S.abs().mean(axis=1).expanding(120).mean().shift(1); w = S.div(u, axis=0).clip(-2, 2) / V[mk] * .10 / 252 ** .5 / len(mk) ** .5; w = w.clip(-3, 3).fillna(0); w = w if hold == 1 else w.rolling(hold, min_periods=1).mean(); r0 = R[mk].fillna(0); q = lambda W: (W.shift(2 + late).fillna(0) * r0).sum(axis=1); g = q(w); k = (.10 / 252 ** .5 / g.rolling(504, min_periods=120).std().shift(2)).clip(upper=3).ffill(); w = w.mul(k, axis=0).fillna(0); w = pd.DataFrame(w, w.index, mk); to = w.diff().abs().sum(axis=1).shift(1 + late).fillna(0); o = (q(w) - to * cost)[start:]; return o.reindex(pd.date_range(o.index[0], END - D)).fillna(0), float(to[start:].mean() * 252)
def stream(mkbook, twinbook=None, share=.2, extra=None):
    """mkbook(late, costmult) -> (daily excess series, turnover). MINT plus the stream at 20% of risk; twinbook: the frozen or no-learning version treated the same way."""
    x, to = mkbook(0, 1.); n, cap = b.add_stream(x, share); a2 = b.add_stream(mkbook(0, 2.)[0], share)[0]; al = b.add_stream(mkbook(1, 1.)[0], share)[0]; e = dict(stream_alone=alone(x), **(extra or {}))
    if twinbook is not None: y = twinbook(0, 1.)[0]; m = b.add_stream(y, share)[0]; e["over_frozen"] = vs(m, n); e["twin_alone"] = alone(y); e["twin_eq_pp"] = b.gain(b.mint().best.reindex(m.index), m)["gain"]
    r = b.evaluate(n, x2=a2, late=al, turnover=to * cap, capital=cap, extra=e); return r, n
def alone(x):
    x = x[x.ne(0).cumsum() > 0]
    if len(x) < 400: return dict(per_year_pct=0., se=0., sharpe=0., from_=None, since_2015=0., sharpe_2015=0.)
    s = b._sums([x.values], 91, 3000, 5)[0]; m, sd = x.mean(), x.std(); return dict(per_year_pct=36500 * m, se=36500 * s.std(), sharpe=m / sd * 365 ** .5 if sd > 0 else 0., from_=str(x.index[0])[:10], since_2015=36500 * x["2015-07-20":].mean(), sharpe_2015=float(x["2015-07-20":].mean() / x["2015-07-20":].std() * 365 ** .5) if x["2015-07-20":].std() > 0 else 0.)
def vs(m, n): i = m.index.intersection(n.index); g = b.gain(m[i], n[i]); return {k: g[k] for k in ("gain", "se", "p", "lo", "hi")}
def dirbook(z, asset):
    """bench direction book as a callable for stream()."""
    z = z.dropna(); r = b.rets()[asset].reindex(z.index).fillna(0); return lambda l, c: b._direction(z, r, b.COST[asset], l + b.LAG[asset], c)
def joined(*bk):
    """Average of several stream makers, each brought to 10% risk with its own past."""
    def f(l, c):
        L = []; T = 0.
        for q in bk: x, t = q(l, c); s = (.1 / 365 ** .5 / x.rolling(365, min_periods=90).std().shift(2)).clip(upper=5).fillna(0); L.append(x * s); T += t * float(s.mean())
        A = pd.concat(L, axis=1); return A.mean(axis=1).fillna(0), T / len(bk)
    return f
def rankpool(f, y, start="2013-01-01", end=None, dates=None, L=None):
    """Correlation (ranks inside each market) of forecast and outcome over many markets, error from redrawn 91-day blocks of days. Periods as registered: before and after the middle."""
    k = f.columns.intersection(y.columns); a, c = f[k][start:end], y[k][start:end]; ok = a.notna() & c.notna(); a, c = a.where(ok).rank(), c.where(ok).rank(); a, c = (a - a.mean()) / a.std(), (c - c.mean()) / c.std(); s, n = (a * c).sum(axis=1).values, ok.sum(axis=1).values.astype(float); L = L or 63; g = np.random.default_rng(3); T = len(s); i = g.integers(0, max(T - L, 1), (3000, max(T // L, 1))); C, N = np.r_[0, np.cumsum(s)], np.r_[0, np.cumsum(n)]; B = (C[i + L] - C[i]).sum(1) / np.maximum((N[i + L] - N[i]).sum(1), 1); v = s.sum() / n.sum(); e = float(B.std()); return dict(link=float(v), se=e, p=float(st.norm.sf(v / e)) if e > 0 else 1., n=int(n.sum()), days=T)
def periods(f, y, cuts): return [dict(name=f"{a[:4]}-{c[:4]}", **{k: q[k] for k in ("link", "se")} | dict(value=q["link"])) for a, c in cuts for q in [rankpool(f, y, a, c)]]
def fc(d, name, per=None, **k): return dict(kind=name, link=d["link"], se=d["se"], p=d["p"], n=d["n"], periods=per or [], **k)
def own_link(z, y, start="2015-07-20", end=None): z, y = z.align(y, join="inner"); return b.link(z[start:end], y[start:end])
CUTS = [("2005-01-01", "2012-12-31"), ("2013-01-01", "2018-12-31"), ("2019-01-01", "2025-06-30")]
# ---------------------------------------------------------------- laboratory, cached by settings
def lab(fmt, asset="btc", link=None, **k):
    os.makedirs("/tmp/work/mind/lab", exist_ok=True); lk = None if link is None else round(float(np.clip(link, -.2, .2)), 3); key = "_".join(map(str, [fmt, asset, lk] + [f"{a}{c}" for a, c in sorted(k.items())])); f = f"/tmp/work/mind/lab/{key}.json"
    if not os.path.exists(f): json.dump(b.clean(b.lab_clue(fmt, asset, link_measured=lk, **({"n": 100} | k))), open(f, "w"))
    return json.load(open(f))
def show(code, r):
    q = lambda x: "-" if x is None else f"{x:+.2f}"; print(f"{code:15s} eq {q(r['eq_pp'])} ({r['se']:.2f}) [{q(r['lo'])},{q(r['hi'])}] p{r['p']:.2f} x2 {q(r.get('x2cost_pp'))} late {q(r.get('late_pp'))} noBest {q(r['without_best_year_pp'])} twin {q(r.get('twin_pp'))} n{r['days']}", ("| over frozen %+.2f (%.2f) p%.2f" % tuple(r["over_frozen"][k] for k in ("gain", "se", "p"))) if "over_frozen" in r else "", ("| alone %.2f sh %.2f / 2015 %.2f" % (r["stream_alone"]["per_year_pct"], r["stream_alone"]["sharpe"], r["stream_alone"]["sharpe_2015"])) if "stream_alone" in r else "", flush=True)
