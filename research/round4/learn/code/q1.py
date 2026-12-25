"""Q1: pulled estimates of each market's trend reward as weights of a wide trend book. q1.py A | B | plant"""
from pan import *
from dd import _book
mode = sys.argv[1] if len(sys.argv) > 1 else "x"
def trend_books(R, ppy, coin):
    """holding in force per unit of a 1% daily risk target; MINT's rule with band, cap, brake"""
    H = {}
    for k in R:
        r = R[k].dropna(); p = np.r_[1., np.cumprod(1 + r.values)][1:]; kd = "coin" if coin else "other"; sg, sz = panel_base(p, ppy, kd); w = _book(p, np.nan_to_num(sg * sz), .2, .85, .15, .5); lag = 0 if coin else 1; w = np.r_[np.zeros(lag + 1), w][:len(p)]; w[:60 if coin else 200] = 0; H[k] = pd.Series(w, r.index)
    H = pd.DataFrame(H).reindex(R.index); act = pd.DataFrame({k: (R[k].notna()).cumsum() > (60 if coin else 200) for k in R}) & R.notna(); return (H / ((.4 if coin else .12) / ppy ** .5)).fillna(0) * .01, act
def book(W, H, R, act, c):
    """W weights in force (day x market), rows scaled to sum 1 over live markets"""
    w = np.where(act, W, 0.); s = w.sum(1, keepdims=True); w = np.where(s > 0, w / np.where(s > 0, s, 1), 0) * H.values; r = np.nan_to_num(R.values); return (w * r).sum(1) - c * np.abs(np.diff(w, axis=0, prepend=w[:1] * 0)).sum(1)
def beliefs(X, act, ppy, step, tau, half, gsd=.3, g0=.3):
    """X daily net per unit risk. Returns weights in force: decided at the end of each month from days up to then, used from the next day"""
    T, N = X.shape; x = np.where(act, X, 0.) / .01; a = act.astype(float); dk = 1. if half is None else .5 ** (step / ppy / half); S = np.zeros(N); C = np.zeros(N); Q = np.zeros(N); GS = GC = GQ = 0.; W = np.ones((T, N)); P = np.full((T // step + 1, N), np.nan)
    for m in range(T // step):
        i = slice(m * step, (m + 1) * step); S = S * dk + x[i].sum(0); C = C * dk + a[i].sum(0); Q = Q * dk + (x[i] ** 2).sum(0); live = a[i].sum(1); bk = np.where(live > 0, x[i].sum(1) / np.maximum(live, 1), 0); GS = GS * dk + bk.sum(); GC = GC * dk + (live > 0).sum(); GQ = GQ * dk + (bk ** 2).sum()
        sd = (Q / np.maximum(C, 1)) ** .5; sd = np.where(sd > 0, sd, .6); y = ppy ** .5; mi = S / np.maximum(C, 1) * y / sd; se = (ppy / np.maximum(C, 1)) ** .5; gm = GS / max(GC, 1) * y / np.mean(sd); gse = max((GQ / max(GC, 1)) ** .5 / np.mean(sd) * (ppy / max(GC, 1)) ** .5, 1e-3); mu = (gm / gse ** 2 + g0 / gsd ** 2) / (1 / gse ** 2 + 1 / gsd ** 2); post = np.where(C > 0, (mi / se ** 2 + mu / tau ** 2) / (1 / se ** 2 + 1 / tau ** 2), mu); P[m] = post; W[(m + 1) * step:] = np.maximum(post, 0)
    return W, P
GRID = [(t, h) for t in (.1, .3, 1.) for h in (1., 3., None)]
def load(h):
    c = coins(); a, b = halves(c["r"].columns); k = a if h == "A" else b; o = others(["fund", "etf", "future", "futures", "index", "currency", "fx", "bench", "commodity"]) if 0 else None; G = {"coin": (c["r"][k], c["qv"][k], 365, 30, .0015)}
    y = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["m", "kind"]).drop_duplicates(); KD = [x for x in y.kind.unique()]; ns = [x for x in KD if x != "share"]
    for nm, kd in (("other", ns), ("share", ["share"])):
        o = others(kd); a, b = halves(o["r"].columns); k = a if h == "A" else b; G[nm] = (o["r"][k]["1995":], o["qv"][k]["1995":], 252, 21, .0005)
    return G
def group(R, V, ppy, step, c, tau=None, half=None, full=True, plant=0., seed=0):
    H, act = trend_books(R, ppy, ppy == 365); act = act.values
    if plant: g = np.random.default_rng(seed); R = R + plant * g.standard_normal(R.shape[1])[None] * vol(R).shift(1).fillna(0).values / ppy ** .5
    r = np.nan_to_num(R.values); h = H.values; X = h * r - c * np.abs(np.diff(h, axis=0, prepend=h[:1] * 0)); T, N = r.shape; first = step * 12; S = slice(first, None); O = {}; f = lambda W, m=1.: book(W, H, R, act, c * m)[S]; one = np.ones((T, N)); base = f(one); ix = R.index[S]
    best = None
    for t_, h_ in GRID: W, P = beliefs(X, act, ppy, step, t_, h_); O[f"tau {t_} memory {h_}"] = eq(f(W), base, ppy)
    if tau is None: return O, base
    W, P = beliefs(X, act, ppy, step, tau, half); x = f(W); O["main"] = eq(x, base, ppy); O["double cost"] = eq(f(W, 2.), f(one, 2.), ppy); yr = pd.Series(base).rolling(ppy).sum().shift(1).values; cash = np.where(np.nan_to_num(yr, nan=1.) < 0, 0, base); O["learner less cash rule"] = eq(x, cash, ppy); O["cash rule less equal"] = eq(cash, base, ppy)
    q = V.rolling(30, min_periods=5).mean().shift(1).values; vw = np.where(np.isfinite(q), q, 0) ** .5; vw = np.where(vw.sum(1, keepdims=True) > 0, vw, 1); O["learner less volume weights"] = eq(x, f(vw), ppy); O["volume weights less equal"] = eq(f(vw), base, ppy)
    C = pd.DataFrame(np.where(act, X, np.nan)[: T // 3 if ppy == 252 else T // 2]).corr(min_periods=100).values; C = np.nanmean(C, 1); iw = 1 / np.maximum(np.where(np.isfinite(C), C, np.nanmean(C)), .05); O["fixed inverse link less equal"] = eq(f(np.repeat(iw[None], T, 0)), base, ppy)
    g = np.random.default_rng(3); z = []
    for _ in range(12): p = g.permutation(N); z.append(f(W[:, p])); 
    O["dealt to wrong markets less equal"] = {k: float(np.mean([eq(v, base, ppy, B=200)[k] for v in z])) for k in ("d", "se")}; O["learner less wrong markets"] = eq(x, np.mean(z, 0), ppy)
    z = []
    for i in range(8):                                                # days redrawn: nothing lasts except each market's level, which is removed too
        j = np.random.default_rng([4, i]).permutation(T); xs = X[j]; ac = act; m = np.where(act, X, np.nan); xs = np.where(act[j], X[j] - np.nanmean(m, 0), 0) + np.nanmean(m); Wq, _ = beliefs(xs, act[j], ppy, step, tau, half); u = lambda W: (lambda w: (np.where(w.sum(1, keepdims=True) > 0, w / np.maximum(w.sum(1, keepdims=True), 1e-9), 0) * xs).sum(1)[S])(np.where(act[j], W, 0)); z.append(eq(u(Wq), u(one), ppy, B=50)["d"])
    O["shuffled days, no differences"] = dict(d=float(np.mean(z)), se=float(np.std(z) / len(z) ** .5))
    half_ = len(ix) // 2; O["first half"] = eq(x[:half_], base[:half_], ppy); O["second half"] = eq(x[half_:], base[half_:], ppy); O["sharpe"] = [sh(base, ppy), sh(x, ppy), sh(cash, ppy)]; O["markets"] = N; O["swing of beliefs"] = float(np.nanmean(np.nanstd(P, 1))); O["years"] = len(ix) / ppy
    # does belief rank next year's reward?
    lk = []; sy = max(12, 1)
    for m in range(12, P.shape[0] - 13, 12):
        a = np.nansum(np.where(act, X, np.nan)[(m + 1) * step:(m + 13) * step], 0); l = act[(m + 1) * step:(m + 13) * step].mean(0) > .8
        if l.sum() > 10: lk.append(float(pd.Series(P[m][l]).corr(pd.Series(a[l]), "spearman")))
    O["link of belief with next year"] = [float(np.mean(lk)), float(np.std(lk) / max(len(lk) ** .5, 1)), len(lk)]; return O, base
if __name__ == "__main__":
    G = load("A" if mode in ("A", "plant") else "B"); RES = {}
    if mode == "A":
        for n, (R, V, p, s, c) in G.items(): O, b = group(R, V, p, s, c); RES[n] = O; print(n, R.shape, "equal book Sharpe", round(sh(b, p), 2)); [print("  ", k, fmt(v)) for k, v in O.items()]
        sc = {f"tau {t} memory {h}": (RES["coin"][f"tau {t} memory {h}"]["d"] + RES["other"][f"tau {t} memory {h}"]["d"]) / 2 for t, h in GRID}; k = max(sc, key=sc.get); RES["chosen"] = k; print("chosen", k, sc)
    elif mode == "plant":
        ch = json.load(open(OUT + "/q1_A.json"))["chosen"].split(); t, h = float(ch[1]), None if ch[3] == "None" else float(ch[3])
        for n in ("coin", "other"):
            for pl in (0.5, 1.):
                z = [group(*G[n], plant=pl, seed=i)[0][f"tau {t} memory {h}"] for i in range(4)]; RES[f"{n} spread {pl}"] = dict(d=float(np.mean([v["d"] for v in z])), se=float(np.mean([v["se"] for v in z]))); print(n, pl, RES[f"{n} spread {pl}"])
    else:
        ch = json.load(open(OUT + "/q1_A.json"))["chosen"].split(); t, h = float(ch[1]), None if ch[3] == "None" else float(ch[3])
        for n, (R, V, p, s, c) in G.items():
            O, b = group(R, V, p, s, c, t, h); RES[n] = O; print("##", n, R.shape)
            for k, v in O.items(): print("  ", k, fmt(v) if isinstance(v, dict) and "p" in v else clean(v))
        RES["both"] = join(RES["coin"]["main"], RES["other"]["main"]); RES["both double cost"] = join(RES["coin"]["double cost"], RES["other"]["double cost"]); print("MAIN", fmt(RES["both"]), "x2", fmt(RES["both double cost"]))
    save("q1_" + mode, RES)
