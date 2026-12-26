"""Investigation 6: does learning beat a frozen model? usage: learn.py sims | real. Task: value of holding ten more days (y); control task: size of the move. Everything runs on monthly sums, so a learner is a way of weighting months."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{HERE}/..")
import numpy as np, pandas as pd
from common import *
C = "vol_ratio r7 r30 r90 r200 above200 from_high bench90 group last_result age openp giveback".split(); K = len(C) + 1; FM = ["shares", "money", "goods", "coin", "btc", "gold"]; M0 = 2000 * 12 + 7; NM = 2025 * 12 + 6 - M0; F0 = 2008 * 12 - M0; TEST = np.arange(NM) >= F0; PENL = 1000.; YR = (np.arange(NM) + M0) // 12; JAN = (np.arange(NM) + M0) % 12 == 0
def data(target):
    H = pd.read_parquet(f"{RAW}/predict/held.parquet"); H = H[H.t >= "2000-08-01"].sort_values("t", kind="stable").reset_index(drop=True); o = (H.t < "2008-01-01").values; X = H[C].values.astype(float); m, s = np.nanmean(X[o], 0), np.nanstd(X[o], 0); X = np.c_[np.ones(len(H)), np.nan_to_num(np.clip((X - m) / s, -3, 3))]; y = H[target].values.astype(float); f = pd.Categorical(H.fam, FM).codes; mo = np.minimum((H.t.dt.year * 12 + H.t.dt.month - 1).values - M0, NM - 1)
    for i in range(6): j = f == i; y[j] = (y[j] - y[j & (o | (i in (3, 4)))].mean()) if target == "size" else y[j]
    return X, y, f, mo
def sums(X, y, f, mo):
    k = mo * 6 + f; n = NM * 6; A = np.zeros((n, K, K)); c = np.zeros((n, K))
    for i in range(K):
        c[:, i] = np.bincount(k, X[:, i] * y, n)
        for j in range(i, K): A[:, i, j] = A[:, j, i] = np.bincount(k, X[:, i] * X[:, j], n)
    return A.reshape(NM, 6, K, K), c.reshape(NM, 6, K), np.bincount(k, y * y, n).reshape(NM, 6)
def cross(X, y, f, mo): k = mo * 6 + f; return np.stack([np.bincount(k, X[:, i] * y, NM * 6) for i in range(K)], 1).reshape(NM, 6, K)
def solve(A, c, pen, free=1.): P = np.eye(K) * pen; P[0, 0] = free; return np.linalg.solve(A + P, c)
def learners(A, c, yy, sh=(0, 1, 2, 3), first=F0, pen=PENL, own=(4, 5), only=None):
    """Weights used in month t come from months up to t-2 (outcomes take ten days). sh: families the shared model learns from. Returns weights [month, family, clue] by learner."""
    sh = list(sh); a, b = A[:, sh].sum(1), c[:, sh].sum(1); n = a[:, 0, 0]; Ca, Cb = np.cumsum(a, 0), np.cumsum(b, 0); W = {}; add = lambda k, w: W.__setitem__(k, np.broadcast_to(w[:, None], (NM, 6, K)).copy() if w.ndim == 2 else w); w0 = solve(Ca[first - 2], Cb[first - 2], pen); Z = lambda: np.tile(w0, (NM, 1)); want = lambda k: only is None or k in only
    add("frozen", Z()); y1 = Z(); cur = w0
    for t in range(first, NM):
        if JAN[t]: cur = solve(Ca[t - 2], Cb[t - 2], pen)
        y1[t] = cur
    add("yearly refit", y1)
    for nm, lr in (("online fast", .10), ("online slow", .01)):
        if want(nm):
            w = Z(); u = w0.copy()
            for t in range(first, NM): s = t - 2; u = u + lr * (b[s] - a[s] @ u) / max(n[s], 1); w[t] = u
            add(nm, w)
    if want("forgetting"):
        d = .5 ** (1 / 36); w = Z(); ea = np.zeros((K, K)); eb = np.zeros(K)
        for s in range(NM - 2):
            ea = d * ea + a[s]; eb = d * eb + b[s]
            if s + 2 >= first: w[s + 2] = solve(ea, eb, pen)
        add("forgetting (half-life 3 years)", w)
    if want("change"):
        w = Z(); st0 = 0; g = np.zeros(NM); alarms = []; cur = w0; lo = 0.; hist = []
        for t in range(first, NM):
            s = t - 2
            if s >= first: v = w[s, 1:] @ b[s, 1:] / max(n[s], 1); hist.append(v); q = np.array(hist[:-12]) if len(hist) > 24 else None
            if len(hist) > 24 and t - (alarms[-1] if alarms else -99) > 24 and np.mean(hist[-12:]) < q.mean() - 2.5 * q.std() / 12 ** .5: alarms.append(t); st0 = t - 12; hist = hist[-12:]
            if JAN[t] or (alarms and (t - alarms[-1]) % 3 == 0): cur = solve(Ca[s] - (Ca[st0 - 1] if st0 else 0), Cb[s] - (Cb[st0 - 1] if st0 else 0), pen)
            w[t] = cur
        add("change-detecting", w); W["_alarms"] = alarms
    if want("switch"):
        w = y1.copy()
        for t in range(first + 0, NM): s = t - 2; r = Cb[s] - (Cb[s - 36] if s >= 36 else 0); bad = y1[t] * (r - r[0] * (Ca[s, 0] - (Ca[s - 36, 0] if s >= 36 else 0)) / max(Ca[s, 0, 0] - (Ca[s - 36, 0, 0] if s >= 36 else 0), 1)) < 0; bad[0] = False; w[t, bad] = 0
        add("switching off bad clues", w)
    if want("risk"):
        w = Z()
        for t in range(first, NM): s = t - 2; q = max(s - 36, 0); a3, b3 = Ca[s] - Ca[q], Cb[s] - Cb[q]; u = w0.copy(); u[0] = 0; m = a3[0] / max(a3[0, 0], 1); cv = u @ (b3 - b3[0] * m); vr = u @ (a3 - a3[0, 0] * np.outer(m, m)) @ u; w[t] = w0 * np.clip(cv / max(vr, 1e-9), 0, 1.5)
        add("risk-only (learns only how much to trust itself)", w)
    if want("hier"):
        w = np.broadcast_to(y1[:, None], (NM, 6, K)).copy(); CA, CB = np.cumsum(A, 0), np.cumsum(c, 0)
        for t in range(first, NM):
            w[t] = w[t - 1] if not JAN[t] and t > first else np.stack([cur_ + solve(CA[t - 2, f], CB[t - 2, f] - CA[t - 2, f] @ cur_, 5 * pen, 5 * pen) for f in range(6) for cur_ in (y1[t],)])
        add("shared with shrunk own part", w)
    if want("own"):
        w = np.broadcast_to(w0, (NM, 6, K)).copy(); CA, CB = np.cumsum(A, 0), np.cumsum(c, 0)
        for t in range(first, NM):
            for f in own:
                if CA[t - 2, f, 0, 0] > 400: w[t, f] = w[t - 1, f] if not JAN[t] else solve(CA[t - 2, f], CB[t - 2, f], pen)
        add("Bitcoin and gold each alone", w)
    return W
def parts(w, A, c, yy): return np.stack([np.einsum("tfk,tfk->tf", w, c), np.einsum("tfi,tfij,tfj->tf", w, A, w), yy, np.einsum("tfk,tfk->tf", w, A[:, :, 0]), c[:, :, 0], A[:, :, 0, 0]])   # yp, pp, yy, sum p, sum y, n
def link(P, fams): q = P[:, :, fams] if P.ndim == 3 else P[:, fams]; q = q.sum(1) if P.ndim == 3 else q; n = np.maximum(q[5], 1); cv = (q[0] - q[3] * q[4] / n).sum(0); return cv / np.sqrt(np.maximum((q[1] - q[3] ** 2 / n).sum(0) * (q[2] - q[4] ** 2 / n).sum(0), 1e-12))
def linkb(q): n = np.maximum(q[5], 1); return (q[0] - q[3] * q[4] / n).sum(0) / np.sqrt((q[1] - q[3] ** 2 / n).sum(0) * (q[2] - q[4] ** 2 / n).sum(0) + 1e-12)   # the same, for (sum, family, draw)
def slope(P, fams): q = P[:, :, fams].sum(1); n = np.maximum(q[5], 1); return float((q[0] - q[3] * q[4] / n).sum() / max((q[1] - q[3] ** 2 / n).sum(), 1e-12))
def boot(PA, PB, fams, B=3000, seed=11):
    """Difference in link, months resampled in blocks of three."""
    a, b = PA[:, :, fams], PB[:, :, fams]; n = a.shape[1]; k = n // 3; g = np.random.default_rng(seed); W = np.stack([np.bincount((s[:, None] + np.arange(3)).ravel(), minlength=n) for s in g.integers(0, n - 2, (B, k))], 1).astype(float); f = lambda x: linkb(np.einsum("ptf,tb->pfb", x, W)); la, lb = f(a), f(b); v = link(PA, fams) - link(PB, fams); d = lb * 0 + la - lb; return dict(diff=float(v), se=float(d.std()), p=float((d - d.mean() >= v).mean()), link_se=float(la.std()))
ALLF = [0, 1, 2, 3]
def real():
    O = {}
    for tg in ("y", "size"):
        X, y, f, mo = data(tg); A, c, yy = sums(X, y, f, mo); W = learners(A, c, yy); al = W.pop("_alarms"); P = {k: parts(w, A, c, yy)[:, TEST] for k, w in W.items()}; vr = np.nan_to_num(A[:, ALLF, 0, 1].sum(1) / A[:, ALLF, 0, 0].sum(1))[TEST]; hv = vr > np.median(vr); yr = YR[TEST]; r = {}
        for k, p in P.items():
            r[k] = dict(link=link(p, ALLF), **{q: v for q, v in boot(p, P["frozen"], ALLF).items()}, btc=link(p, [4]), gold=link(p, [5]), calibration=slope(p, ALLF), calibration_by_period=[slope(p[:, (yr >= a) & (yr < b)], ALLF) for a, b in ((2008, 2012), (2012, 2017), (2017, 2021), (2021, 2026))], link_by_period=[float(link(p[:, (yr >= a) & (yr < b)], ALLF)) for a, b in ((2008, 2012), (2012, 2017), (2017, 2021), (2021, 2026))], rising_vol=link(p[:, hv], ALLF), calm=link(p[:, ~hv], ALLF))
            if "forgetting" not in k: r[k].pop("p")
        r["alarms"] = [f"{(a + M0) // 12}-{(a + M0) % 12 + 1:02d}" for a in al]; r["btc own minus frozen"] = boot(P["Bitcoin and gold each alone"], P["frozen"], [4]); r["gold own minus frozen"] = boot(P["Bitcoin and gold each alone"], P["frozen"], [5])
        for q in ("btc own minus frozen", "gold own minus frozen"): r[q].pop("p")
        if tg == "y": r["penalty"] = {pn: {k: float(link(parts(w, A, c, yy)[:, TEST], ALLF)) for k, w in learners(A, c, yy, pen=pn, only=["hier"]).items() if k[0] != "_"} for pn in (300., 5000.)}
        for k in r:
            if isinstance(r[k], dict) and tg == "size": r[k].pop("p", None)                      # the control task is not an exam
        O[tg] = r; save(HERE, f"learn_{tg}", r)
def world(n, seed, X, f, mo, y):
    """n re-dealt outcome sets: each family's outcomes moved in time by a random large step."""
    g = np.random.default_rng(seed); O = []
    for _ in range(n):
        z = y.copy()
        for i in range(6): j = np.flatnonzero(f == i); z[j] = np.roll(y[j], int(len(j) * g.uniform(.15, .85)))
        O.append(cross(X, z, f, mo))
    return O
def sims():
    X, y, f, mo = data("y"); y = (y - y.mean()) / y.std(); A, _, yy = sums(X, y, f, mo); N = 24; cs = world(N, 5, X, f, mo, y); O = {}; T_ = np.arange(NM); at = lambda Y: Y * 12 - M0; k = 1 + C.index("from_high"); sd = np.sqrt(A[:, :, k, k].sum() / A[:, :, 0, 0].sum() - (A[:, :, 0, k].sum() / A[:, :, 0, 0].sum()) ** 2)
    g = np.random.default_rng(8)
    def drift(hl=36):
        r = .5 ** (1 / hl); z = np.zeros(NM); z[0] = g.normal()
        for t in range(1, NM): z[t] = r * z[t - 1] + g.normal() * (1 - r * r) ** .5
        return z
    path = {"never changes": lambda: np.ones(NM), "dies in 2014": lambda: (T_ < at(2014)) * 1., "turns round in 2014": lambda: np.where(T_ < at(2014), 1., -1.), "born in 2010": lambda: (T_ >= at(2010)) * 1., "dies 2012, returns 2018": lambda: ((T_ < at(2012)) | (T_ >= at(2018))) * 1., "drifts (half-life 3 years)": drift, "nothing": lambda: np.zeros(NM)}
    per = dict(before=(at(2008), at(2012)), y2014_15=(at(2014), at(2016)), y2016_25=(at(2016), NM), first_year_of_return=(at(2018), at(2019)), all=(at(2008), NM))
    for nm, pf in path.items():
        O[nm] = {}
        for b in (.05, .10):
            R = {}; AD = {}; TR_ = []
            for c0 in cs:
                pt = pf() * b / sd; c = c0 + pt[:, None, None] * A[:, :, k]; Y = yy + 2 * pt[:, None] * c0[:, :, k] + (pt ** 2)[:, None] * A[:, :, k, k]; W = learners(A, c, Y); al = W.pop("_alarms"); TR_.append(sum(a >= at(2014) for a in al[:3]) > 0)
                for q, w in W.items():
                    P = parts(w, A, c, Y); R.setdefault(q, []).append([float(link(P[:, u:v], ALLF)) for u, v in per.values()])
                    if nm in ("dies in 2014", "turns round in 2014"): u = w[:, 0, k]; h = np.flatnonzero(u[at(2014):] < .5 * u[at(2014) - 1]); AD.setdefault(q, []).append(h[0] if len(h) else 999)
                    if nm == "born in 2010": u = w[:, 0, k] * sd; h = np.flatnonzero(u[at(2010):] > .5 * b); AD.setdefault(q, []).append(h[0] if len(h) else 999)
            O[nm][b] = {q: dict(link={p: round(float(np.mean([x[i] for x in v])), 4) for i, p in enumerate(per)}, beats_frozen=float(np.mean([x[4] > z[4] for x, z in zip(v, R["frozen"])])), **({"months_to_half": float(np.median(AD[q]))} if q in AD else {})) for q, v in R.items()}
            if nm == "nothing": break
    save(HERE, "learn_worlds", O); E = {}
    # how strong must a link be before learning beats frozen, and with how much data
    SP = dict(all_markets=(ALLF, F0), bitcoin_only=([4], at(2019)), gold_only=([5], at(2011)))
    for sp, (fm, first) in SP.items():
        E[sp] = {}
        for nm in ("never changes", "drifts (half-life 3 years)", "turns round in 2014"):
            E[sp][nm] = {}; pf = path[nm] if not (sp == "bitcoin_only" and "2014" in nm) else (lambda: np.where(T_ < at(2021), 1., -1.))
            for b in (0., .02, .05, .10, .20, .30):
                v = {"yearly refit": [], "forgetting (half-life 3 years)": [], **({"shared with shrunk own part": []} if sp == "all_markets" else {})}; se = {q: [] for q in v}; vis = {q: [] for q in v}; fr = []
                for i, c0 in enumerate(cs):
                    pt = pf() * b / sd; c = c0 + pt[:, None, None] * A[:, :, k]; Y = yy + 2 * pt[:, None] * c0[:, :, k] + (pt ** 2)[:, None] * A[:, :, k, k]; W = learners(A, c, Y, sh=fm, first=first, pen=PENL if sp == "all_markets" else 200., only=["forgetting", "hier"]); P = {q: parts(W[q], A, c, Y)[:, first:] for q in [*v, "frozen"]}; fr.append(float(link(P["frozen"], fm)))
                    for q in v: z = boot(P[q], P["frozen"], fm, 400); v[q].append(z["diff"]); se[q].append(z["se"]); vis[q].append(z["p"] < .05)
                E[sp][nm][b] = dict(frozen_link=np.mean(fr), **{q: dict(gain=np.mean(v[q]), better_in=np.mean(np.array(v[q]) > 0), visible=np.mean(vis[q]), stated_error=np.mean(se[q])) for q in v})
    save(HERE, "learn_breakeven", E)
if __name__ == "__main__": globals()[sys.argv[1]]()
