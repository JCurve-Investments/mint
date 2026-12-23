"""Investigation 2: which objective? usage: pred.py blind | run. blind re-deals the outcomes in time, so it shows errors and power and no result."""
import sys, os, warnings; warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{HERE}/..")
import numpy as np, pandas as pd, numba as nb
from common import *
from scipy import stats as st
OUT = f"{RAW}/predict"; CL = "vol vol_ratio r7 r30 r90 r200 above200 from_high volume bench90 group last_result".split(); TC = CL + ["since_last"]; HC = CL + ["age", "openp", "giveback"]; RV = "vol vol_ratio r30 r90".split(); PEN = 300.
OBJ = "direction win net big loss excursion wait cash ev hold".split(); BIN = {"direction", "win", "big", "loss"}; Y0 = dict(other=2008, coin=2021)
def load():
    T = pd.read_parquet(f"{OUT}/trades.parquet"); H = pd.read_parquet(f"{OUT}/held.parquet"); H["tr"] = H.tr.values
    T["id"] = np.arange(len(T)); return T, H
def dsn(X, m=None, s=None):
    X = np.asarray(X, float)
    if m is None: m, s = np.nanmean(X, 0), np.nanstd(X, 0) + 1e-9; m = np.nan_to_num(m); s = np.where(np.isfinite(s), s, 1.)
    return np.c_[np.ones(len(X)), np.nan_to_num(np.clip((X - m) / s, -3, 3))], m, s
def fit(X, y, binary, pen):
    P = np.eye(X.shape[1]) * pen; P[0, 0] = 1e-6
    if not binary: return np.linalg.solve(X.T @ X + P, X.T @ y)
    P *= .25 ; b = np.zeros(X.shape[1])                                           # a binary outcome carries at most a quarter of the weight per row
    for _ in range(7): p = 1 / (1 + np.exp(-X @ b)); b -= np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]) + P, X.T @ (p - y) + P @ b)
    return b
def one(Xa, Xb, ya, binary, pen, tree=False):
    """Predictions on training rows and on test rows."""
    if tree:
        import lightgbm as lgb
        q = dict(num_leaves=7, learning_rate=.05, n_estimators=80, min_child_samples=300, reg_lambda=20, subsample=.7, subsample_freq=1, verbose=-1, n_jobs=1, random_state=0); g = (lgb.LGBMClassifier if binary else lgb.LGBMRegressor)(**q).fit(Xa, ya); f = (lambda Z: g.predict_proba(Z)[:, 1]) if binary else g.predict; return f(Xa), f(Xb)
    A, m, s = dsn(Xa); B = dsn(Xb, m, s)[0]; b = fit(A, ya, binary, pen); f = (lambda Z: 1 / (1 + np.exp(-Z @ b))) if binary else (lambda Z: Z @ b); return f(A), f(B)
def model(tr, te, o, cols, pen, tree=False):
    """tr, te frames; returns training and test predictions and the test outcome of objective o. Tenths and cuts come from the training rows."""
    lo, hi = np.quantile(tr.net, [.1, .9]) if o != "hold" else (0, 0); Xa, Xb = tr[cols].values, te[cols].values; cut = lambda a: np.clip(a, *np.quantile(a, [.005, .995]))
    if o == "ev":
        n = tr.net.values; B, L = n >= hi, n <= lo; pa, pb = one(Xa, Xb, B * 1., True, pen, tree); qa, qb = one(Xa, Xb, L * 1., True, pen, tree); v = cut(n); mb, ml, mm = v[B].mean(), v[L].mean(), v[~B & ~L].mean(); f = lambda p, q: p * mb + q * ml + (1 - p - q) * mm; return f(pa, qa), f(pb, qb), te.net.values, pb + qb
    y = {"direction": lambda d: (d.dir10 > 0) * 1., "win": lambda d: (d.net > 0) * 1., "net": lambda d: d.net.values, "big": lambda d: (d.net >= hi) * 1., "loss": lambda d: (d.net <= lo) * 1., "excursion": lambda d: (d.mfe + d.mae).values, "wait": lambda d: d.wait.values, "cash": lambda d: d.cash.values, "hold": lambda d: d.y.values}[o]
    ya = np.asarray(y(tr), float); ya = ya if o in BIN else cut(ya); a, b = one(Xa, Xb, ya, o in BIN, pen, tree); return a, b, np.asarray(y(te), float), None
def walk(D, o, pen=PEN, tree=False, famout=False, cols=None):
    """Yearly refits on rows whose outcome closed before the year. Bitcoin uses the coin model, gold the other model; neither is ever in a training set. famout: train on every other family instead."""
    cols = cols or (HC if o == "hold" else TC); own_ = D.fam.isin(["btc", "gold"]).values; tt = D.t.values; end = D.end.values; R = []
    for kind in ("other", "coin"):
        for y in range(Y0[kind], 2026):
            a, b = np.datetime64(f"{y}-01-01"), np.datetime64(f"{y + 1}-01-01"); T_ = (tt >= a) & (tt < b) & (D.kind == kind).values; base = (end < a) & ~own_
            for f in (sorted(set(D.fam[T_]) - {"btc", "gold"}) if famout else [None]):
                te = D[T_ & (D.fam == f).values] if famout else D[T_]; tr = D[base & ((D.fam != f).values if famout else (D.kind == kind).values)]
                if len(tr) < 150 or not len(te): continue
                pa, p, out, s = model(tr, te, o, cols, pen, tree); _, q, _, _ = model(tr, te, o, RV, pen); srt = np.sort(pa)
                R.append(pd.DataFrame(dict(i=te.index, kind=kind, fam=te.fam.values, t=te.t.values, p=p, q=q, y=out, pct=np.searchsorted(srt, p) / len(srt), net=te.net.values if o != "hold" else out, size=s if s is not None else np.nan)))
    return pd.concat(R, ignore_index=True)
def ranks(R, c): g = R.groupby(["kind", R.t.dt.year]); r = g[c].rank(); m = g[c].transform("size"); r = r - (m + 1) / 2; s = r.groupby([R.kind, R.t.dt.year]).transform("std"); return (r / s).fillna(0).values
def links(R, B=4000, seed=7, L=1):
    """Rank link (inside kind and year) of outcome with forecast, with rival, and the part beyond the rival. Months resampled (L months a block)."""
    y, p, q, n = (ranks(R, c) for c in ("y", "p", "q", "net")); mo = (R.t.dt.year * 12 + R.t.dt.month).values // L; _, k = np.unique(mo, return_inverse=True); S = np.array([np.bincount(k, a) for a in (y * p, y * q, p * q, y * y, p * p, q * q, n * p, n * n)])
    def f(s):
        yp, yq, pq = s[0] / np.sqrt(s[3] * s[4]), s[1] / np.sqrt(s[3] * s[5]), s[2] / np.sqrt(s[4] * s[5]); return np.array([yp, yq, (yp - yq * pq) / np.sqrt((1 - yq ** 2) * (1 - pq ** 2) + 1e-12), s[6] / np.sqrt(s[4] * s[7])])
    v = f(S.sum(1)); g = np.random.default_rng(seed); W = g.multinomial(S.shape[1], np.full(S.shape[1], 1 / S.shape[1]), B).T; b = f(S @ W); e = b.std(1); d = b[2] - b[2].mean()
    x = R.p - R.groupby("kind").p.transform("mean"); z = R.y - R.groupby("kind").y.transform("mean"); return dict(link=v[0], se=e[0], rival=v[1], extra=v[2], extra_se=e[2], p=float((d >= v[2]).mean()), link_with_net=v[3], net_se=e[3], calibration_slope=float((x * z).sum() / (x * x).sum()), n=len(R), months=S.shape[1])
# ---------- gate B: the same trend book with changed sizes
@nb.njit(cache=True)
def steady(m, tr, band):
    o = m.copy(); last = 1.
    for i in range(len(m)):
        if i == 0 or tr[i] != tr[i - 1]: last = 1. if np.isnan(m[i]) else m[i]
        elif not np.isnan(m[i]) and abs(m[i] - last) >= band: last = m[i]
        o[i] = last
    return o
class Book:
    """One row per trade and day in the market. Weight 1/volatility at entry over the number of live markets; profit above Treasury bills; costs on every change."""
    def __init__(s, T):
        px = pd.read_parquet(f"{OUT}/px.parquet"); s.ix = px.index; bill = pd.read_csv(f"{RAW}/t3/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; bill = (pd.to_numeric(bill, errors="coerce").ffill() / 36500).reindex(px.index).ffill().fillna(0).values; N = {}; coins = [c for c in px if c in set(T.m[T.fam == "coin"])]; oth = [c for c in px if c in set(T.m[(T.kind == "other") & (T.fam != "gold")])]
        N["coin"] = px[coins].notna().sum(axis=1).values; N["other"] = px[oth].notna().sum(axis=1).values; r = px.pct_change(fill_method=None).values; col = {c: i for i, c in enumerate(px)}; a = s.ix.get_indexer(T.t0) + 2; b = s.ix.get_indexer(T.t1); L = b - a + 1; s.tr = np.repeat(np.arange(len(T)), L); s.k = np.arange(len(s.tr)) - np.repeat(np.cumsum(L) - L, L); s.d = np.repeat(a, L) + s.k; c = np.repeat([col[m] for m in T.m], L)
        s.r = np.nan_to_num(r[s.d, c]) - bill[s.d]; own_ = T.fam.isin(["btc", "gold"]).values[s.tr]; kd = T.kind.values[s.tr]; n = np.where(own_, 1, np.where(kd == "coin", N["coin"][s.d], N["other"][s.d])); s.w = 1 / T.u.values[s.tr] / np.maximum(n, 1); s.c = T.cost.values[s.tr]; s.g = np.where(own_, T.fam.values[s.tr], kd); s.first = s.k == 0; s.last = np.r_[s.first[1:], True]; s.nd = len(s.ix); s.T = T
    def pnl(s, m, g, cm=1., pay=None):
        """m: size for each row, NaN = not in the exam. pay: sizes whose trading costs are charged instead of its own (used for the daily twin)."""
        j = (s.g == g) & np.isfinite(m); w = s.w[j] * m[j]; f = s.first[j]; w0 = s.w[j]; dm = np.abs(np.where(f, w, w - np.r_[0., m[j][:-1]] * w0)); gross = w * s.r[j]
        if pay is not None: q = pay[j]; w = w0 * q; dm = np.abs(np.where(f, w, w - np.r_[0., q[:-1]] * w0))
        x = np.bincount(s.d[j], gross - cm * s.c[j] * (dm + np.where(s.last[j], w, 0.)), s.nd); a = np.datetime64(f"{Y0['coin' if g in ('coin', 'btc') else 'other']}-01-01"); return pd.Series(x, s.ix)[pd.Timestamp(a):END - D]
    def mean_twin(s, m):
        o = np.full(len(m), np.nan)
        for g in np.unique(s.g): j = (s.g == g) & np.isfinite(m); q = np.bincount(s.d[j], m[j] * s.w[j], s.nd) / np.maximum(np.bincount(s.d[j], s.w[j], s.nd), 1e-12); o[j] = q[s.d[j]]
        return o
def both(bk, m, cm=1., pay=None): return bk.pnl(m, "other", cm, pay), bk.pnl(m, "coin", cm, pay)
def rows(bk, R, o, late=0, rule="pct"):
    """The one rule: size = 0.5 + place of the forecast among the training forecasts (0.5 to 1.5). Wait: that share now, the rest three days later. Hold: re-read daily, moved only when it changes by 0.25."""
    m = np.full(len(bk.tr), np.nan); z = R.pct.values if o != "loss" else 1 - R.pct.values
    if o != "hold":
        a = np.full(len(bk.T), np.nan); a[R.i.values] = z if o == "wait" else .5 + z; m = a[bk.tr]
        if o == "wait": m = np.where(bk.k >= 3, 1. * np.isfinite(m) + np.where(np.isfinite(m), 0, np.nan), m)
        if late: f = bk.k < late; m = np.where(f & np.isfinite(m), 0. if o == "wait" else 1., m)
        return m
    H = R[["tr", "t"]].copy(); H["z"] = (.5 + z) if rule == "pct" else np.where(R.p > 0, 1., 0.); key = bk.tr.astype(np.int64) * 100000 + bk.d; hk = H.tr.values.astype(np.int64) * 100000 + bk.ix.get_indexer(H.t) + 2 + late; m = pd.Series(H.z.values, hk).reindex(key).values; yr = bk.ix.year.values[bk.d]; ok = yr >= np.where(np.isin(bk.g, ["coin", "btc"]), Y0["coin"], Y0["other"]); m = steady(m, bk.tr, .25); return np.where(ok, m, np.nan)
def scale(x): return x * .10 / 365 ** .5 / x.std()
def money(bk, m, o, nr=200, cm=1., seed=3, full=True):
    base = np.where(np.isfinite(m), 1., np.nan)
    if not full: q = {}
    def comb(mm, pay=None): a, b = both(bk, mm, cm, pay); return (a / sa).add(b / sb, fill_value=0) * .10 / 365 ** .5 / tot
    a, b = both(bk, base, cm); sa, sb = a.std(), b.std(); tot = 1.; tot = ((a / sa).add(b / sb, fill_value=0)).std(); B_ = comb(base); N_ = comb(m); r = gain(B_, N_, B=4000); O = dict(gain=r["gain"], se=r["se"], range90=r["range90"], base_return=100 * 365 * B_.mean(), mean_size=float(np.nanmean(m)))
    if not full: return O
    tw = comb(bk.mean_twin(m), m); O["against_daily_twin"] = {k: v for k, v in gain(tw, N_, B=4000).items() if k in ("gain", "se")}; g = np.random.default_rng(seed); S = []; ey = lambda x, y: gain(x, y, B=2)["gain"]
    yk = pd.factorize(np.where(bk.T.fam.isin(["btc", "gold"]), bk.T.fam, bk.T.kind).astype(str) + bk.T.t0.dt.year.astype(str).values)[0]; a0 = np.full(len(bk.T), np.nan); a0[bk.tr[bk.first]] = m[bk.first]; I = [np.flatnonzero(yk == i) for i in range(yk.max() + 1)]
    for _ in range(nr):
        if o == "hold":
            mm = m.copy()
            for q in ("other", "coin"): j = np.flatnonzero((bk.g == q) & np.isfinite(m)); mm[j] = np.roll(m[j], g.integers(500, len(j) - 500))
        else:
            pm = np.arange(len(bk.T))
            for i in I: pm[i] = g.permutation(i)
            mm = a0[pm][bk.tr]
            if o == "wait": mm = np.where((bk.k >= 3) & np.isfinite(mm), 1., mm)
        S.append(ey(B_, comb(mm)))
    O["beats_random_twins"] = float((r["gain"] > np.array(S)).mean()); O["random_twin_mean"] = float(np.mean(S)); yrs = {y: ey(B_[B_.index.year == y], N_[N_.index.year == y]) for y in sorted(set(B_.index.year))}; best_ = max(yrs, key=yrs.get); k = B_.index.year != best_; O["without_best_year"] = [int(best_), ey(B_[k], N_[k])]; O["years_better"] = f"{sum(v > 0 for v in yrs.values())}/{len(yrs)}"
    for q in ("other", "coin", "btc", "gold"):
        x, z = bk.pnl(base, q, cm), bk.pnl(m, q, cm); f = .10 / 365 ** .5 / x.std(); r = gain(x * f, z * f, B=2000); O[q] = [r["gain"], r["se"]]
    return O
def frames():
    T, H = load(); T["t"] = T.t0; T["end"] = T.t1; T["dir10"] = T.dir10.fillna(0); H["end"] = H.t + 12 * D; return T, H
def redeal(D_, cols, g, k):
    """Outcomes moved in time inside each kind by a random large step: clues and outcomes keep their own shapes and lose any true link."""
    D_ = D_.copy()
    for kind in ("other", "coin"): j = np.flatnonzero((D_.kind == kind).values); j = j[np.argsort(D_.t.values[j], kind="stable")]; n = len(j); D_.loc[D_.index[j], cols] = np.roll(D_[cols].values[j], int(n * g.uniform(.15, .85)), 0)
    return D_
def blind():
    T, H = frames(); H = H[~H.fam.isin(["btc", "gold"])].reset_index(drop=True); X = {}; bk = Book(T)
    for o in ("wait", "ev", "hold"):
        D0 = H if o == "hold" else T; tg = ["y"] if o == "hold" else ["net", "wait"]; ycol = "y" if o == "hold" else "wait" if o == "wait" else "net"; Z = D0[["r7", "from_high", "group"]]; z = ((Z - Z.mean()) / Z.std()).fillna(0) @ np.array([1, -1, 1.]); Q = [D0.kind, D0.t.dt.year]; res = z - np.linalg.lstsq(np.c_[np.ones(len(z)), D0[RV].values], z, rcond=None)[0] @ np.c_[np.ones(len(z)), D0[RV].values].T; res = (res / res.std()).values; X[o] = {}
        for ic in (0., .03, .05, .10):
            r = []
            for i in range(8 if ic else 16):
                g = np.random.default_rng(100 * i + 5); D1 = redeal(D0, tg, g, i); D1[ycol] += ic * res * D1[ycol].std(); W = walk(D1, o); L = links(W, 1000); r.append((L["extra"], L["extra_se"], L["p"]))
                if ic == 0 and i < 4:
                    if o == "hold": W["tr"] = H.tr.values[W.i.values]
                    r[-1] += (money(bk, rows(bk, W, o), o, full=False)["se"],)
            X[o][f"planted {ic}"] = dict(mean=np.mean([a[0] for a in r]), spread=np.std([a[0] for a in r]), stated_error=np.mean([a[1] for a in r]), found=np.mean([a[2] < .05 for a in r]), **({"gain_se": np.mean([a[3] for a in r if len(a) > 3])} if ic == 0 else {}))
    save(HERE, "blind_pred", X)
def run():
    T, H = frames(); bk = Book(T); O = {}
    for o in OBJ:
        D_ = H if o == "hold" else T; R = walk(D_, o)
        if o == "hold": R["tr"] = H.tr.values[R.i.values]
        P_ = R[~R.fam.isin(["btc", "gold"])]; r = links(P_); r["extra_se_quarters"] = links(P_, 2000, L=3)["extra_se"]
        r["by_family_extra"] = {f: [round(links(g, 1000)[k], 4) for k in ("link", "extra", "extra_se")] for f, g in R.groupby("fam")}; r["family_left_out"] = {k: links(walk(D_, o, famout=True), 1000)[k] for k in ("link", "extra", "extra_se")}; r["first_half_second_half_extra"] = [links(P_[P_.t < "2017"], 500)["extra"], links(P_[P_.t >= "2017"], 500)["extra"]]
        q = P_.groupby("kind").pct.rank(pct=True); r["net_by_third"] = [float(P_.net[(q > a) & (q <= a + 1 / 3 + 1e-9)].mean()) for a in (0, 1 / 3, 2 / 3)]
        if o == "ev": r["rank link of the expected value with the forecast of size"] = float(st.spearmanr(P_.p, P_["size"])[0])
        r["money"] = money(bk, rows(bk, R, o), o)
        if o in ("wait", "ev", "hold"):
            r["costs_doubled"] = money(bk, rows(bk, R, o), o, cm=2., full=False)["gain"]; r["one_day_late"] = money(bk, rows(bk, R, o, late=1), o, full=False)["gain"]; r["neighbours_extra_and_gain"] = {}
            if o == "hold": r["neighbours_extra_and_gain"]["leave when forecast below zero"] = [r["extra"], money(bk, rows(bk, R, o, rule="zero"), o, full=False)["gain"]]
            for nm, kw in (("penalty 30", dict(pen=30.)), ("penalty 3000", dict(pen=3000.)), ("trees", dict(tree=True))):
                S = walk(D_, o, **kw)
                if o == "hold": S["tr"] = H.tr.values[S.i.values]
                r["neighbours_extra_and_gain"][nm] = [links(S[~S.fam.isin(["btc", "gold"])], 500)["extra"], money(bk, rows(bk, S, o), o, full=False)["gain"]]
        O[o] = r; save(HERE, f"pred_{o}", r)
def extra():
    """Amendment 1, descriptive: waiting without any clue, and the hold model trained without the family it is used on."""
    T, H = frames(); bk = Book(T); R = walk(T, "wait"); m = rows(bk, R, "wait"); ok = np.isfinite(m); O = {f"share now {a}, no clue": {k: v for k, v in money(bk, np.where(ok, np.where(bk.k < 3, a, 1.), np.nan), "wait", full=False).items() if k in ("gain", "se", "range90")} for a in (0., .5)}; a = np.nanmean(m[ok & bk.first]); c = np.where(ok, np.where(bk.k < 3, a, 1.), np.nan)
    O["average share now"] = a; f = lambda mm: (lambda x: x[0] / both(bk, np.where(ok, 1., np.nan))[0].std())(both(bk, mm)); g = lambda mm: (lambda x: x[1] / both(bk, np.where(ok, 1., np.nan))[1].std())(both(bk, mm)); z = lambda mm: f(mm).add(g(mm), fill_value=0) * .10 / 365 ** .5 / 2 ** .5; O["wait model against the same share without a clue"] = {k: v for k, v in gain(z(c), z(m)).items() if k in ("gain", "se", "range90")}
    R = walk(H, "hold", famout=True); R["tr"] = H.tr.values[R.i.values]; O["hold, families left out, money"] = {k: v for k, v in money(bk, rows(bk, R, "hold"), "hold", full=False).items() if k in ("gain", "se", "range90")}; O["by family"] = {q: [links(x, 1000)[k] for k in ("extra", "extra_se")] for q, x in R.groupby("fam")}
    o = T[T.kind == "other"]; O["share of fund and futures signals on a Friday, filled at that same close"] = float((o.t0.dt.dayofweek == 4).mean()); b = T[T.fam == "btc"]; x = bk.pnl(np.ones(len(bk.tr)), "btc"); O["check: Bitcoin book sum, trade sum since 2021"] = [float(x.sum()), float((np.expm1(b.res - 2 * b.cost) / b.u)[b.t0 >= "2021"].sum())]; save(HERE, "pred_extra", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
