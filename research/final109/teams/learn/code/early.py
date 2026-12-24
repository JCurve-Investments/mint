"""Test B: what earns in U3-LEARN, then the same learned book on early coins, early Bitcoin and early gold. TRANSFER-BTC and FULLMODEL-BTC on the same early coins."""
from base import *
import glob
sys.path.insert(0, "/home/user/mint/research/p226/teams/mind"); import run_a as RA
O = {}; M = pd.read_pickle(f"{W_}/models.pkl"); W, MO, marks = M["W"], M["MO"], M["marks"]; t05 = T0(CUT); wk = np.arange(len(WED))
# ---------------------------------------------------------------- panels from plain daily prices (no volume before 2017 for coins: that clue is left at its average, 0)
def mk(P, coin, cost):
    P = P.astype(float); o = dict(P=P, V=P * np.nan, coin=coin); C, L, r, v = clues_daily(o); at = lambda A, off=0: A.reindex(WED + off * D, method="ffill", tolerance=5 * D).values; m = macro()[0].reindex(WED, method="ffill", tolerance=6 * D); live = np.isfinite(at(v)) & np.isfinite(at(C["m3"])) & np.isfinite(at(L, 8)) & np.isfinite(at(L, 1)) & (at(r.notna().cumsum()) > (180 if coin else 260)) & (at(r.abs().rolling(20, min_periods=10).median()) > 0); n = P.shape[1]; X = np.nan_to_num(np.stack([at(C[c]) if c in C else np.repeat(m[c].values[:, None], n, 1) for c in CL], 2)).astype("float32"); vv = at(v); h = 7 if coin else 5; d = at(L, 8) - at(L, 1); y = np.where(live, np.clip(d / (vv * h ** .5), -3, 3), np.nan); Y = pd.DataFrame(y); t = ((L > L.shift(30)) if coin else (np.exp(L).rolling(50).mean() > np.exp(L).rolling(200).mean())).astype(float).reindex(WED, method="ffill", tolerance=5 * D).values
    return dict(X=X, y=(Y - Y.expanding(26).mean().shift(2).fillna(0)).values, ret=np.where(live, np.expm1(np.clip(d, -2, 1.5)), np.nan), v=np.where(live, vv, np.nan), live=live, m=np.array(P.columns), g=np.array(["x"] * n), cost=np.array(cost, float), h=h, coin=coin, on=t)
XQ = lambda p: np.nan_to_num(np.concatenate([p["X"], np.log(np.maximum(p["v"], 1e-4) / .015)[..., None].clip(-3, 3)], 2))
def gapz(f):
    o = np.full(f.shape, np.nan)
    for j in range(f.shape[1]):
        q = pd.Series(f[:, j]).dropna()
        if len(q) > 25: z = (q - q.shift(1).rolling(104, min_periods=20).mean()) / q.shift(1).rolling(104, min_periods=20).std(); o[q.index, j] = z.clip(-3, 3)
    return o
def u3(p, frozen=False):
    X = XQ(p); PQ = np.full(p["y"].shape, np.nan)
    for i, a in enumerate(marks): z = marks[i + 1] if i + 1 < len(marks) else len(WED); mo = MO[i] if not frozen else MO[0 if a < t05 else int(np.argmin([abs(m - t05) for m in marks]))]; PQ[a:z] = mo.predict_proba(X[a:z].reshape(-1, X.shape[2]))[:, 1].reshape(z - a, -1)
    raw = np.where(p["live"] & (p["on"] > 0), PQ, np.nan); z = gapz(raw); started = np.maximum.accumulate(np.isfinite(z), 0); return np.where(p["live"] & started, np.nan_to_num(z), np.nan)
def full_book(p):                                                          # FULLMODEL-BTC's score, frozen as in fam1 (30-day trend, practice trades to 2004)
    dev = panel("dev"); P = daily("dev")["P"].ffill(limit=5); td = (P.rolling(50).mean() > P.rolling(200).mean()).astype(float).reindex(WED, method="ffill", tolerance=5 * D).values; y1 = np.where(dev["live"], (np.log1p(dev["ret"]) / (dev["v"] * 5 ** .5)).clip(-4, 4), np.nan); m = (td > 0) & np.isfinite(y1) & (wk < t05 - 1)[:, None]; Xq = XQ(dev)[m]; mu, s = Xq.mean(0), Xq.std(0); Zq = (Xq - mu) / s; w = 5 / np.maximum(m.sum(1), 1)[np.nonzero(m)[0]]; u = y1[m]; be = np.linalg.solve((Zq * w[:, None]).T @ Zq + 300 * np.eye(Zq.shape[1]), (Zq * w[:, None]).T @ (u - np.average(u, weights=w))); z = gapz(np.where(p["live"] & (p["on"] > 0), ((XQ(p) - mu) / s) @ be, np.nan)); return np.where(p["live"] & np.maximum.accumulate(np.isfinite(z), 0), np.nan_to_num(z), np.nan)
def wbook(p, Z, cm=1.):                                                    # like lib.book but with one market allowed
    x = book(p, Z, cm, per_market=True); n = np.isfinite(x).sum(1); return np.where(n >= 1, np.nansum(x, 1) / np.maximum(n, 1), np.nan)
def explain(x, p, a, z):
    """Weekly book against plain exposure (equal risk, always held) and plain trend (held only in trend), same markets; what is left, with 13-week blocks."""
    live = np.where(np.isfinite(p["y"]), 1., np.nan); h = wbook(p, live, 0.); t = wbook(p, np.where(np.isfinite(live), p["on"], np.nan), 0.); k = slice(T0(a), T0(z)); q = pd.DataFrame(dict(x=x[k], hold=h[k], trend=t[k])).dropna(); q = q / q.std(); A = np.c_[np.ones(len(q)), q.hold, q.trend]; f = lambda i: np.linalg.lstsq(A[i], q.x.values[i], rcond=None)[0]; g = np.random.default_rng(3); n = len(q); L = 13; bs = np.array([f((g.integers(0, n - L, n // L)[:, None] + np.arange(L)).ravel()) for _ in range(1000)]); c = f(np.arange(n)); r2 = 1 - (q.x - A @ c).var() / q.x.var(); return dict(weeks=n, share_explained=float(r2), left_sr=float(c[0] * 52 ** .5), left_se=float(bs[:, 0].std() * 52 ** .5), on_hold=[float(c[1]), float(bs[:, 1].std())], on_trend=[float(c[2]), float(bs[:, 2].std())], hold_sr=SR(q.hold.values), trend_sr=SR(q.trend.values), book_sr=SR(q.x.values))
# prices
f = f"{RAW}/r153_info"; cm = {}
for g in sorted(glob.glob(f"{f}/cm_*.csv")):
    k = os.path.basename(g)[3:-4]; d = pd.read_csv(g, parse_dates=["time"])
    if "PriceUSD" not in d or "_" in k: continue
    s = pd.to_numeric(d.set_index("time").PriceUSD, errors="coerce").dropna(); s = s[~s.index.duplicated()]
    if len(s) and s.index[0] < pd.Timestamp("2016-10-01") and not any(w in k for w in ("usd", "dai", "pax", "xau")): cm[k] = s[:"2025-06-29"]
E = pd.DataFrame(cm).asfreq("D"); print("coins with prices before October 2016:", len(E.columns), list(E.columns)); alt = [c for c in E if c != "btc"]; ec = mk(E[alt], True, [.0015] * len(alt)); bt = mk(E[["btc"]], True, [.001])
g_ = RA.fut("GC").fillna(0); gl = np.log(RA.gold_px()).diff(); rg = pd.concat([g_[:"2004-12-31"], gl["2005-01-01":]]); rg = rg[(rg.index.dayofweek < 5) & (rg.index < END)].dropna(); G = pd.DataFrame(dict(gold=np.exp(rg.cumsum()))); go = mk(G, False, [.0002]); print("gold from", G.index[0], "live", WED[np.argmax(go["live"][:, 0])])
# exploratory: old window
rng_ = dict(btc=("2015-07-22", "2025-06-18"), gold=("2015-07-22", "2025-06-18")); O["old window explained"] = {}
for nm, p in (("btc", bt), ("gold", go)): x = wbook(p, u3(p)); O["old window explained"][nm] = explain(x, p, *rng_[nm]); print("OLD WINDOW", nm, b.clean(O["old window explained"][nm]))
# confirmatory
def early(nm, Zf):
    r = {}; parts = []
    for tag, p, a, z in (("other coins to July 2017", ec, "2013-01-02", "2017-08-02"), ("Bitcoin 2012 to July 2015", bt, "2012-01-04", "2015-07-22")) + ((("gold 1995 to 2004", go, "1995-01-04", CUT),) if nm == "U3-LEARN" else ()):
        Z = Zf(p); k = slice(T0(a), T0(z)); r[tag] = dict(net=alone(wbook(p, Z)[k]), doubled=alone(wbook(p, Z, 2.)[k])["sr"], coins_a_week=float(np.isfinite(Z[k]).sum(1).mean()), explained=explain(wbook(p, Z), p, a, z), always_in=alone(wbook(p, np.where(np.isfinite(Z), 1., np.nan))[k])["sr"]); q = r[tag]["net"]; e = r[tag]["explained"]; print(f"{nm} {tag}: SR {q['sr']:+.2f} ({q['se']:.2f}) x2 {r[tag]['doubled']:+.2f} n{q['n']} coins {r[tag]['coins_a_week']:.1f} always in {r[tag]['always_in']:+.2f} | left after hold and trend {e['left_sr']:+.2f} ({e['left_se']:.2f}) explained {e['share_explained']:.0%}"); 
    # Bitcoin and the other coins share days: one series, half risk each where both exist
    x = [wbook(p, Zf(p)) for p in (ec, bt)]; x = [np.where((wk >= T0(a)) & (wk < T0(z)), v, np.nan) for v, a, z in zip(x, ("2013-01-02", "2012-01-04"), ("2017-08-02", "2015-07-22"))]; x = [v / np.nanstd(v) for v in x]; j = np.nanmean(np.stack(x, 1), 1); r["coins and Bitcoin joined"] = alone(j); L = [(r["coins and Bitcoin joined"]["sr"], r["coins and Bitcoin joined"]["se"])] + ([(r["gold 1995 to 2004"]["net"]["sr"], r["gold 1995 to 2004"]["net"]["se"])] if nm == "U3-LEARN" else []); m, s = ST.pool(L); r["primary"] = dict(sr=m, se=s, p=float(st.norm.sf(m / s))); print("  PRIMARY", nm, {k: round(v, 3) for k, v in r["primary"].items()}, "joined coins", [round(v, 2) for v in L[0]]); O[nm] = r
early("U3-LEARN", u3); early("U3 frozen (not a test)", lambda p: u3(p, True)); early("TRANSFER-BTC", lambda p: standard(np.where(wk[:, None] >= 0, apply(p, W["frozen"]), np.nan))); early("FULLMODEL-BTC", full_book); save("early", O)
