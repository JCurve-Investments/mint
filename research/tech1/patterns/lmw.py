"""TECH-1 family A2: the ten shapes of Lo, Mamaysky and Wang (2000) with kernel smoothing. usage: lmw.py practice | exam
38-day windows; Gaussian kernel, bandwidth .3 x leave-one-out choice; turning points of the smoothed line, then the real extreme within a day; last point on day 35, so it is known at day 38.
Bandwidth is chosen once per window on a grid. Prices are raw (not log) as in the paper. Test: does the distribution of the next result differ from all days (goodness of fit over tenths), months redrawn."""
from study import *
SHP = ["head and shoulders", "inverted head and shoulders", "broadening top", "broadening bottom", "triangle top", "triangle bottom", "rectangle top", "rectangle bottom", "double top", "double bottom"]; W = 38; GRID = np.array([1., 1.5, 2., 3., 4., 6.])
def kern(h): x = np.arange(W); K = np.exp(-.5 * ((x[:, None] - x) / h) ** 2); return K
LOO = [(lambda K: (K - np.eye(W)) / (K - np.eye(W)).sum(1, keepdims=True))(kern(h)) for h in GRID]; SM = [(lambda K: K / K.sum(1, keepdims=True))(kern(.3 * h)) for h in GRID]
@njit(cache=True)
def shapes(S, X, out):
    """S smoothed, X real windows (n x 38). out: n x 10 flags."""
    for w in range(len(X)):
        s, x = S[w], X[w]; e = np.zeros(38); ei = np.zeros(38, np.int64); mx = np.zeros(38, np.bool_); m = 0
        for i in range(1, 37):
            a, b = s[i] - s[i-1], s[i+1] - s[i]
            if a > 0 and b < 0 or a < 0 and b > 0:
                top = a > 0; j = i
                for q in (i - 1, i + 1):
                    if (x[q] > x[j]) if top else (x[q] < x[j]): j = q
                if m and mx[m-1] == top: continue
                e[m] = x[j]; ei[m] = i; mx[m] = top; m += 1
        if m == 0 or ei[m-1] < 33 or ei[m-1] > 34:
            # the last turning point must sit on day 35 (index 34; the day before is allowed for smoothing); later points mean the shape was seen earlier
            z = m
            while z and ei[z-1] > 34: z -= 1
            m = z
            if m == 0 or ei[m-1] != 34: continue
        if ei[m-1] != 34: continue
        if m >= 5:
            a, b, c, d, f = e[m-5], e[m-4], e[m-3], e[m-2], e[m-1]; top = mx[m-5]; av = .5 * (a + f); bv = .5 * (b + d); near = abs(a - av) <= .015 * av and abs(b - bv) <= .015 * bv
            if top:
                out[w, 0] = c > a and c > f and near; out[w, 2] = a < c < f and b > d; out[w, 4] = a > c > f and b < d; t = (a + c + f) / 3; u = bv; out[w, 6] = max(abs(a - t), abs(c - t), abs(f - t)) <= .0075 * t and max(abs(b - u), abs(d - u)) <= .0075 * u and min(a, c, f) > max(b, d)
            else:
                out[w, 1] = c < a and c < f and near; out[w, 3] = a > c > f and b < d; out[w, 5] = a < c < f and b > d; t = (a + c + f) / 3; u = bv; out[w, 7] = max(abs(a - t), abs(c - t), abs(f - t)) <= .0075 * t and max(abs(b - u), abs(d - u)) <= .0075 * u and max(a, c, f) < min(b, d)
        for q in range(m - 1):                                          # double top: first peak against the last one, more than 22 days apart
            if mx[q] == mx[m-1] and ei[m-1] - ei[q] > 22:
                av = .5 * (e[q] + e[m-1]); ok = abs(e[q] - av) <= .015 * av
                for r in range(q + 1, m - 1):
                    if mx[r] == mx[q] and ((e[r] > e[m-1]) if mx[q] else (e[r] < e[m-1])): ok = False
                if ok: out[w, 8 if mx[q] else 9] = True
def go(a):
    (m, seg), i, c = a; x = np.exp(c)
    if len(x) < 300: return None
    X = np.lib.stride_tricks.sliding_window_view(x, W).astype(np.float64); E_ = np.stack([((X - X @ L.T) ** 2).mean(1) for L in LOO]); b = E_.argmin(0); S = np.empty_like(X)
    for k in range(len(GRID)): j = b == k; S[j] = X[j] @ SM[k].T
    o = np.zeros((len(X), 10), np.bool_); shapes(S, np.ascontiguousarray(X), o); w, p = np.nonzero(o); return pd.DataFrame(dict(m=m, seg=seg, i=i[w + W - 1], s=p)) if len(w) else None
def main(which):
    f = f"{R}/lmw.parquet"
    if not os.path.exists(f):
        P = pd.read_parquet(f"{R}/panel.parquet", columns=["m", "seg", "i", "c", "kind"]); J = [(k, g.i.values, g.c.values) for k, g in P.groupby(["m", "seg"])]
        with Pool(4) as p: pd.concat([x for x in p.imap_unordered(go, J, chunksize=8) if x is not None]).to_parquet(f)
    e = pd.read_parquet(f); P = joined(which); P = P[P.liquid]; P["u"] = P.groupby(["kind", P.date.dt.year]).y5x.rank(pct=True); a = e.merge(P, on=["m", "seg", "i"]); O = {}
    for s, n in enumerate(SHP):
        q = a[(a.s == s) & a.u.notna()]; mo = pd.factorize(q.date.dt.strftime("%Y%m"))[0]
        if len(q) < 100: O[n] = dict(n=len(q)); continue
        b = np.minimum((q.u.values * 10).astype(int), 9); C = np.zeros((mo.max() + 1, 10)); np.add.at(C, (mo, b), 1); st = lambda c: (((c / c.sum(-1, keepdims=True)) - .1) ** 2).sum(-1); v = st(C.sum(0)); i = np.random.default_rng(3).integers(0, len(C), (4000, len(C))); M = C[i].sum(1); c0 = C.sum(0) / C.sum(); null = (((M / M.sum(1, keepdims=True)) - c0) ** 2).sum(1)
        O[n] = dict(n=len(q), p=float((null >= v).mean()), tenths=(C.sum(0) / C.sum() * 100).round(1).tolist(), average={h: boot(q[f"y{h}a"].values, q.date.dt.strftime("%Y%m").values, 4000) for h in (5, 10, 20)})
    h = holm({n: O[n]["p"] for n in O if "p" in O[n]})
    for n in h: O[n]["holm"] = h[n]
    save(f"lmw_{which}", O)
    for n, t in O.items(): print(n, t["n"], t.get("p"), t.get("holm"), t.get("tenths"), {h: (round(x["mean"], 3), round(x["se"], 3)) for h, x in t.get("average", {}).items()})
if __name__ == "__main__": main(sys.argv[1])
