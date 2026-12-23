"""FILTER-1 (PREREG_FILTER1.md). Usage: filter1.py <dir with Binance zips>. Raw prices are not committed; sources are in the prereg."""
import csv, glob, io, json, math, os, sys, zipfile, datetime as dt
import numpy as np
from scipy import stats as st
from statistics import NormalDist
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ["TRY"] = "3"
sys.path.insert(0, os.path.join(HERE, "..", "sim")); sys.path.insert(0, os.path.join(HERE, "..", "v1"))
import fast as F, sim, pit
T2 = "try2" in sys.argv
UTC = dt.timezone.utc; END = dt.datetime(2025, 7, 1, tzinfo=UTC).timestamp(); D0 = lambda y, m=1, d=1: dt.datetime(y, m, d, tzinfo=UTC).timestamp(); H = 3600; DAY = 86400
SPLIT = {"btc": D0(2022), "gold": D0(2016)}
ECO = {"btc": [(D0(2014), "2014-16"), (D0(2017), "2017"), (D0(2018), "2018"), (D0(2019), "2019"), (D0(2020), "2020"), (D0(2021), "2021"), (D0(2022), "2022 fall"), (D0(2023), "2023 recovery"), (D0(2024), "2024-25 rally")],
       "gold": [(D0(2000), "2000-07"), (D0(2008), "2008-09"), (D0(2010), "2010-11"), (D0(2012), "2012-15"), (D0(2016), "2016-18"), (D0(2019), "2019-20"), (D0(2021), "2021-22"), (D0(2023), "2023-25")]}
NAMES = ["vol 10/60", "vol 60/250", "straightness", "above 150-mean", "below 180-high", "since last exit", "last result", "largest bar share", "speed 5 bars", "signals in 120", "volume 10/60", "taker share", "US release"]

def bars(t, c, v, tk, w, off=0):
    """t = bar open; returns bar END times (value known then)."""
    g = (t - off) // w; e = np.flatnonzero(np.r_[g[1:] != g[:-1], True]); s = np.r_[0, e[:-1] + 1]
    cs = lambda x: np.add.reduceat(x, s); return (g[e] + 1) * w + off, c[e], cs(v), cs(tk)

def load(zdir):
    r = [(x[0], x[4], x[5], np.nan) for x in json.load(open(f"{HERE}/data/cb.json")) if x[0] < D0(2017, 8, 17)]; z0 = D0(2017, 8, 17)
    for f in sorted(glob.glob(f"{zdir}/BTCUSDT-1h-*.zip")):
        z = zipfile.ZipFile(f)
        for x in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
            if not x[0].isdigit(): continue
            t = int(x[0]) / (1e6 if len(x[0]) > 14 else 1e3)
            if z0 <= t < END: r.append((t, float(x[4]), float(x[5]), float(x[9])))
    b = np.array(sorted(r), float); S = {"btc": {f"{w}h": bars(*b.T, w * H) for w in (2, 4, 8)}, "gold": {}}
    g = [json.loads(l) for l in open(f"{HERE}/data/xau4h.jsonl") if l.strip()]
    g = np.array(sorted((dt.datetime.strptime(x["Date"], "%Y.%m.%d %H:%M").replace(tzinfo=UTC).timestamp(), x["Close"], x["Volume"], np.nan) for x in g), float); g = g[g[:, 0] < END - 4 * H]
    S["gold"] |= {f"{w}h": bars(*g.T, w * H) for w in (4, 8)}
    tk = bars(*b.T, DAY); tkd = {int(a): (v, k) for a, v, k in zip(tk[0], tk[2], tk[3])}
    for a, s in (("btc", "y_btc"), ("gold", "y_gold_fut_lh")):
        q = [(D0(*map(int, x["t"][:10].split("-"))) + DAY, float(x["close"]), float(x["volume"] or 0)) for x in pit.series(s) if x["close"] not in (None, "")]; q = np.array(sorted(x for x in q if x[0] <= END), float)
        k = np.array([tkd.get(int(t), (np.nan, np.nan)) for t in q[:, 0]]); S[a]["1d"] = (q[:, 0], q[:, 1], k[:, 0] if a == "btc" else np.full(len(q), np.nan), k[:, 1] if a == "btc" else np.full(len(q), np.nan))
    return S

RULES = {"btc": [("mom30", "1d"), ("mom20", "1d"), ("mom45", "1d"), ("mom30", "8h"), ("mom30", "4h"), ("mom30", "2h")],
         "gold": [("sma", "1d"), ("mom30", "1d"), ("mom20", "1d"), ("mom45", "1d"), ("sma", "8h"), ("mom30", "8h"), ("sma", "4h"), ("mom30", "4h")]}
def roll(x, k, f=np.mean):
    o = np.full(len(x), np.nan)
    if len(x) >= k: o[k - 1:] = f(np.lib.stride_tricks.sliding_window_view(x, k), axis=1)
    return o
REL = sorted(dt.datetime.fromisoformat(r["t"].replace("Z", "+00:00")).timestamp() for s in ("e_cpi_release", "e_nfp_release", "e_fomc_release") for r in pit.series(s)); REL = np.array(REL)

def on(rule, p):
    if rule == "sma": a, b = roll(p, 50), roll(p, 200); return np.nan_to_num(a) > np.nan_to_num(b, nan=np.inf)
    k = int(rule[3:]); return np.r_[np.zeros(k, bool), p[k:] > p[:-k]]

def signals(a, rule, tf, S):
    t, p, v, tk = S[a][tf]; l = np.log(p); r = np.r_[0, np.diff(l)]; s = on(rule, p); w = np.flatnonzero(np.diff(np.r_[False, s].astype(int)) == 1); x = np.flatnonzero(np.diff(np.r_[False, s].astype(int)) == -1)
    sd = lambda k: roll(r * r, k) ** .5
    s10, s60 = sd(10), sd(60); s250 = roll(np.nan_to_num(s60), 250); ab = roll(abs(r), 30, np.sum); mx = roll(abs(r), 30, np.max); m150 = roll(l, 150); hi = roll(l, 180, np.max); v10, v60 = roll(v, 10), roll(v, 60); k10, k60 = roll(tk, 10) / v10, roll(tk, 60) / v60
    gap = np.r_[0, np.diff(t)]; O = []; prev = None
    for i in w:
        j = x[x > i]
        if not len(j): break
        j = j[0]; pr = prev; u = s60[i] * 30 ** .5 if i >= 60 else np.nan; res = (l[j] - l[i]) / u if u and u == u else np.nan; prev = (j, res)
        if i < 320 or gap[i - 200:j + 1].max() > 7 * DAY: continue
        since = t[i] - REL[REL <= t[i]][-1] if len(REL[REL <= t[i]]) else 9e9
        f = [math.log(s10[i] / s60[i]), math.log(s60[i] / s250[i]) if s250[i] > 0 else np.nan, abs(l[i] - l[i - 30]) / ab[i], (l[i] - m150[i]) / (s60[i] * 150 ** .5), (hi[i] - l[i]) / (s60[i] * 180 ** .5),
             math.log1p(i - pr[0]) if pr else np.nan, np.clip(pr[1], -10, 10) if pr else np.nan, mx[i] / ab[i], (l[i] - l[i - 5]) / (s60[i] * 5 ** .5), float(((w < i) & (w > i - 120)).sum()),
             math.log(v10[i] / v60[i]) if v10[i] > 0 and v60[i] > 0 else np.nan, k10[i] - k60[i], float(since < 3 * DAY)]
        O.append(dict(a=a, rule=rule, tf=tf, t0=t[i], t1=t[j], bars=int(j - i), res=float(np.clip(res, -10, 10)), good=l[j] > l[i], x=f))
    return O


def cl_se(e, c):  # se of sum of influence values e, clustered by c
    u = np.unique(c, return_inverse=True)[1]; g = np.bincount(u, e); return math.sqrt((g * g).sum() * len(g) / max(len(g) - 1, 1))
def diff(y, m, c):
    a, b = y[m].mean(), y[~m].mean(); e = np.where(m, (y - a) / m.sum(), -(y - b) / (~m).sum()); s = cl_se(e, c); return a - b, s, (a - b) / s
def rho(x, y, c):
    x, y = st.rankdata(x), st.rankdata(y); x, y = (x - x.mean()) / x.std(), (y - y.mean()) / y.std(); r = (x * y).mean(); s = cl_se((x * y - r * x * x) / len(x), c); return r, r / s
def free(sig):  # largest set of signals that do not overlap in time
    n, e = 0, -1
    for s in sorted(sig, key=lambda s: s["t1"]):
        if s["t0"] >= e: n += 1; e = s["t1"]
    return n
def need(d, f=.72, share=1 / 3, al=.05, pw=.8):
    z = NormalDist().inv_cdf(1 - al / 2) + NormalDist().inv_cdf(pw); a, b = f + d * (1 - share), f - d * share; return math.ceil(z * z * (a * (1 - a) / share + b * (1 - b) / (1 - share)) / d ** 2)

OUT = {"btc": ["dollar 5d", "dollar 60d", "10y 5d", "10y 60d", "real yield 60d", "S&P 5d", "S&P 60d", "VIX vs year", "GPR vs year", "funding 7d", "gold 20d"], "gold": ["dollar 5d", "dollar 60d", "10y 5d", "10y 60d", "real yield 60d", "S&P 5d", "S&P 60d", "VIX vs year", "GPR vs year", "futures traders"]}
def outside(sig, a):
    """Clues from other markets, last value published by the time of the buy."""
    P = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp(); C = {}
    def ser(n, f):
        q = sorted((P(r["available_at"]), f(r)) for r in pit.series(n) if f(r) is not None); q = np.array(q, float); return q[q[:, 0] <= END]
    fl = lambda k: lambda r: float(r[k]) if r[k] not in (None, "") else None
    chg = lambda q, k, log: np.c_[q[k:, 0], (np.log(q[k:, 1] / q[:-k, 1]) if log else q[k:, 1] - q[:-k, 1])]
    rel = lambda q, k: np.c_[q[k:, 0], [(q[i, 1] - q[i - k:i, 1].mean()) / (q[i - k:i, 1].std() + 1e-12) for i in range(k, len(q))]]
    dx, ty, ry, sp, vx, gp = ser("y_dxy_lh", fl("close")), ser("f_dgs10", fl("value")), ser("f_dfii10_lh", fl("value")), ser("y_spx_lh", fl("close")), ser("y_vix_lh", fl("close")), ser("g_gpr_1d", fl("gprd"))
    ty, gp = ty[ty[:, 0] > D0(1998)], gp[gp[:, 0] > D0(1998)]; vx[:, 1] = np.log(vx[:, 1])
    L = [chg(dx, 5, 1), chg(dx, 60, 1), chg(ty, 5, 0), chg(ty, 60, 0), chg(ry, 60, 0), chg(sp, 5, 1), chg(sp, 60, 1), rel(vx, 250), rel(gp, 365)]
    if a == "btc":
        f = ser("b_btc_funding_8h_v", fl("funding_rate_8h")); L += [np.c_[f[20:, 0], np.convolve(f[:, 1], np.ones(21) / 21, "valid")], chg(ser("y_gold_fut_lh", fl("close")), 20, 1)]
    else: L += [rel(ser("c_gold_cot_legacy_lh", lambda r: (float(r["nc_long"]) - float(r["nc_short"])) / float(r["open_interest"])), 156)]
    t = np.array([s["t0"] for s in sig]); o = []
    for q in L:
        i = np.searchsorted(q[:, 0], t, "right") - 1; o.append(np.where((i >= 0) & (t - q[np.maximum(i, 0), 0] < 45 * DAY), q[np.maximum(i, 0), 1], np.nan))
    return np.array(o).T

def control(q, seed=1):
    """Would the test see a working filter? A made-up clue tied to the outcome, added to the real clues."""
    Z, tr, y, mo = q["Z"], q["tr"], q["y"], q["mo"]; ex = ~tr; O = {}
    for lab, k in (("weak", .25), ("medium", .37)):
        rng = np.random.default_rng(seed); d_, ps = [], 0
        for _ in range(60):
            c = rng.standard_normal(len(y)) + k * (y - y.mean()) / y.std(); X = np.c_[Z, c]; M = LogisticRegression(C=.1, max_iter=500).fit(X[tr], y[tr]); sc = M.predict_proba(X)[:, 1]; b = sc < np.quantile(sc[tr], 1 / 3)
            d, s, t = diff((~y[ex]).astype(float), b[ex], mo[ex]); d_.append(100 * d); ps += d >= .10 and st.norm.sf(t) < .05 / 8
        O[lab] = dict(avg_difference=round(float(np.mean(d_)), 1), seen_pct=round(100 * ps / 60))
    return O

def main():
    S = load(sys.argv[1]); R = {"needed": {"10 points": need(.10), "10 points, 4 tests": need(.10, al=.05 / 4), "20 points": need(.20), "20 points, 4 tests": need(.20, al=.05 / 4)}}; ST = {}; tests = []; ft = []
    for a in ("btc", "gold"):
        sig = [s for r, tf in RULES[a] for s in signals(a, r, tf, S)]; sig = [s for s in sig if not (s["t0"] < SPLIT[a] < s["t1"])]; X = np.array([s["x"] for s in sig]); X = np.c_[X, outside(sig, a)] if T2 else X; tr = np.array([s["t0"] < SPLIT[a] for s in sig])
        ru = np.array([s["rule"] + s["tf"] for s in sig]); y = np.array([s["good"] for s in sig]); res = np.array([s["res"] for s in sig]); mo = np.array([dt.datetime.fromtimestamp(s["t0"], UTC).strftime("%Y%m") for s in sig])
        ec = np.array([max(e for e in ECO[a] if e[0] <= s["t0"])[1] for s in sig]); Z = np.zeros_like(X)
        for q in np.unique(ru):
            m = ru == q; b = m & tr
            for j in range(X.shape[1]):
                g = b & np.isfinite(X[:, j])
                if g.sum() >= 8 and X[g, j].std() > 0: Z[m, j] = np.clip(np.nan_to_num((X[m, j] - X[g, j].mean()) / X[g, j].std()), -4, 4)
        eff = lambda m: (y[m].std() ** 2) / cl_se((y[m] - y[m].mean()) / m.sum(), mo[m]) ** 2
        cnt = lambda m: dict(signals=int(m.sum()), not_overlapping=free([s for s, k in zip(sig, m) if k]), effective=round(eff(m)), faded_pct=round(100 * (1 - y[m].mean()), 1))
        R[a] = dict(all=cnt(tr | True), practice=cnt(tr), exam=cnt(~tr), by_rule={q: cnt(ru == q) | dict(practice=int((tr & (ru == q)).sum())) for q in np.unique(ru)})
        R[a]["control"] = control(dict(Z=Z, tr=tr, y=y, mo=mo))
        for j, nm in enumerate(NAMES + (OUT[a] if T2 else [])):
            if Z[tr, j].std() == 0: continue
            r, t = rho(Z[tr, j], res[tr], mo[tr]); r2, t2 = rho(Z[~tr, j], res[~tr], mo[~tr]) if Z[~tr, j].std() > 0 else (np.nan, np.nan); tests.append(dict(asset=a, clue=nm, practice=round(r, 3), p=2 * st.norm.sf(abs(t)), exam=round(r2, 3), exam_t=round(t2, 2)))
        ST[a] = dict(sig=sig, Z=Z, tr=tr, y=y, res=res, mo=mo, ec=ec, ru=ru)
        for fn, mk in (("F1 logistic", lambda: LogisticRegression(C=.1, max_iter=1000)), ("F2 trees", lambda: GradientBoostingClassifier(max_depth=2, n_estimators=100, learning_rate=.05, min_samples_leaf=40, random_state=0))):
            oof = np.full(len(y), np.nan)
            for e in np.unique(ec[tr]): h = tr & (ec == e); oof[h] = mk().fit(Z[tr & ~h], y[tr & ~h]).predict_proba(Z[h])[:, 1]
            cut = np.quantile(oof[tr], 1 / 3); M = mk().fit(Z[tr], y[tr]); sc = M.predict_proba(Z)[:, 1]; ex = ~tr; bl = sc < cut; fk = (~y).astype(float)
            d, s, t = diff(fk[ex], bl[ex], mo[ex]); dp = diff(fk[tr], (oof < cut)[tr], mo[tr]); top = ex & (res >= np.quantile(res[ex], .9))
            ft.append(dict(asset=a, filter=fn, blocked_pct=100 * bl[ex].mean(), practice_out_of_economy_diff=100 * dp[0], practice_t=dp[2], fake_blocked=100 * fk[ex & bl].mean(), fake_allowed=100 * fk[ex & ~bl].mean(), diff=100 * d, lo=100 * (d - 1.96 * s), hi=100 * (d + 1.96 * s), p=float(st.norm.sf(t)),
                           big_winners_blocked_pct=100 * bl[top].mean(), avg_result_blocked=res[ex & bl].mean(), avg_result_allowed=res[ex & ~bl].mean(), by_economy={e: [round(100 * fk[ex & bl & (ec == e)].mean(), 0) if (ex & bl & (ec == e)).any() else None, round(100 * fk[ex & ~bl & (ec == e)].mean(), 0), int((ex & bl & (ec == e)).sum()), int((ex & (ec == e)).sum())] for _, e in ECO[a] if (ex & (ec == e)).any()},
                           auc=float(st.mannwhitneyu(sc[ex & y], sc[ex & ~y]).statistic / ((ex & y).sum() * (ex & ~y).sum()))))
            ST[a][fn] = bl
    tests.sort(key=lambda q: q["p"]); m = 0
    for i, q in enumerate(tests): m = max(m, min(1, q["p"] * (len(tests) - i))); q["holm"] = round(m, 3); q["p"] = float(f"{q['p']:.2g}")
    for i, q in enumerate(sorted(ft, key=lambda q: q["p"])): q["holm"] = min(1, q["p"] * (4 - i))
    if T2:
        old = json.load(open(f"{HERE}/out/filter1.json"))["filters"]; al = sorted([q["p"] for q in ft + old])
        for q in ft: q["holm_8"] = min(1, q["p"] * (8 - al.index(q["p"])))
    R["clues"], R["filters"] = tests, ft; R["mint_own"] = own(ST)
    json.dump(R, open(f"{HERE}/out/filter1{'_try2' if T2 else ''}.json", "w"), indent=1, default=float); return R

def own(ST):
    """M4: version 1 with the filter on MINT's own daily signals, exam years, real prices, low funding."""
    import final as Z
    V = Z.V; P = {k: v.reshape(1, -1) for k, v in Z.WK["full"].items()}; k0 = next(i for i, d in enumerate(Z.Db.days) if i > 5 and d.weekday() == 0); T = P["rb"].shape[1]; days = Z.Db.days[k0:k0 + T]; tt = np.array([dt.datetime(d.year, d.month, d.day, tzinfo=UTC).timestamp() for d in days])
    base = V.account(P, "A0", 1., Z.LOW, **Z.NEW); O = {}
    px = {"btc": 100 * np.cumprod(1 + P["rb"], 1), "gold": 100 * np.cumprod(1 + P["rg"], 1)}
    for fn in ("F1 logistic", "F2 trees"):
        S0 = V.signal; info = {}
        def sg(rule, a, p):
            s = S0(rule, a, p).copy(); e = np.diff(np.r_[0, s[0]]); st_, en = np.flatnonzero(e == 1), np.r_[np.flatnonzero(e == -1), T]; q = ST[a]; own_ = [(g["t0"], bl) for g, bl, r in zip(q["sig"], q[fn], q["ru"]) if r == ("mom301d" if a == "btc" else "sma1d")]; n = b = 0
            for i in st_:
                if tt[i] < SPLIT[a]: continue
                n += 1; m = [bl for t0, bl in own_ if abs(t0 - tt[i]) <= 1.5 * DAY]
                if m and m[0]: s[0, i:en[en > i][0]] = 0; b += 1
            info[a] = [n, b]; return s
        V.signal = sg; A = V.account(P, "A0", 1., Z.LOW, **Z.NEW); V.signal = S0; O[fn] = {"signals_blocked": info}
        for a, k in (("btc", "b"), ("gold", "g")):
            m = tt >= SPLIT[a]; yr = m.sum() / 365.25; O[fn][a] = dict(base=round(50 * float(base[k][0][m].sum()) / yr, 2), filtered=round(50 * float(A[k][0][m].sum()) / yr, 2))
    return O
if __name__ == "__main__":
    R = main(); print(json.dumps({k: v for k, v in R.items() if k not in ("clues",)}, indent=0, default=lambda o: round(float(o), 3))); [print(*q.values()) for q in R["clues"]]
