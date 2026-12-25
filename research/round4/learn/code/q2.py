"""Q2: resting orders far below the open, every coin every day; does a pulled memory per coin and state pay? q2.py A | B | plant"""
from pan import *
mode = sys.argv[1] if len(sys.argv) > 1 else "x"
def events(T, k):
    o, l, c, r, q = (T[x][k] for x in ("o", "l", "c", "r", "qv")); s = vol(r).shift(1); d = (3 * s).clip(.10, .30); b = T["c"]["ETHUSDT"]; mk = pd.read_parquet(f"{RAW}/dd/btc6.parquet").px; mk = mk[mk.index.hour == 0].reindex(r.index); up = (mk > mk.shift(30)).astype(int)
    qv = q.rolling(30, min_periods=5).mean().shift(1); live = s.notna() & o.notna() & qv.gt(1e5) & (r.notna().cumsum() > 30); fill = live & (l <= o * (1 - d) * .999); ret = (c / (o * (1 - d)) - 1 - .003).where(fill); assert (T["r"].index < END).all()
    t = lambda x: x.rank(axis=1, pct=True).mul(2.999).fillna(0).clip(0, 2.99).astype(int); st = (t(s) * 6 + t(qv) * 2 + up.values[:, None]).values; return live.values, ret.values, st, qv.values, r.index
def learn(live, ret, st, ts, tc, half, step=1):
    """day-level evidence: a state's fills of one day are one observation, so are the market's"""
    T, N = ret.shape; W = np.ones((T, N)); dk = 1. if half is None else .5 ** (1 / 365 / half); Sm = Cm = 0.; Ss, Cs = np.zeros(18), np.zeros(18); Sc, Cc = np.zeros(N), np.zeros(N); v = .09 ** 2; f = np.isfinite(ret)
    for t in range(T):
        mu = (Sm / v + .0 / .03 ** 2) / (Cm / v + 1 / .03 ** 2); ps = (Ss / v + mu / ts ** 2) / (Cs / v + 1 / ts ** 2); a = ps[st[t]]; pc = ((Sc + a * 0) / v + a / tc ** 2) / (Cc / v + 1 / tc ** 2); W[t] = np.maximum(pc, 0) if Cm > 30 else 1.
        Sm *= dk; Cm *= dk; Ss *= dk; Cs *= dk; Sc *= dk; Cc *= dk; i = np.flatnonzero(f[t])
        if len(i):
            x = np.clip(ret[t, i], -.5, .5); Sm += x.mean(); Cm += 1; u = st[t, i]
            for z in np.unique(u): Ss[z] += x[u == z].mean(); Cs[z] += 1
            w = 1 / len(i) ** .5; Sc[i] += x * w; Cc[i] += w                 # crowded days count less for a coin
    return W
def income(W, live, ret):
    w = np.where(live, W, 0.); n = live.sum(1, keepdims=True); s = w.sum(1, keepdims=True); w = np.where(s > 0, w / np.where(s > 0, s, 1), 0); return (w * np.nan_to_num(ret)).sum(1)
GR = [(ts, tc, h) for ts in (.01, .03) for tc in (.005, .02) for h in (1., None)]
def go(T, k, ch=None, plant=0., cost=0.):
    live, ret, st, qv, ix = events(T, k); ret = ret - cost
    if plant: g = np.random.default_rng(1); ret = ret + plant * g.standard_normal(ret.shape[1])[None]
    S = np.asarray(ix >= "2018-07-01"); one = income(np.ones_like(ret), live, ret)[S]; O = {"grid": {}}
    for z in (GR if ch is None else [ch]): W = learn(live, ret, st, *z); x = income(W, live, ret)[S]; O["grid"][str(z)] = eq(x, one, 365)
    O["fills"] = int(np.isfinite(ret).sum()); O["days with fills"] = int(np.isfinite(ret).any(1).sum()); O["coins"] = ret.shape[1]; O["mean per fill %"] = 100 * float(np.nanmean(ret)); dm = np.nanmean(np.where(np.isfinite(ret), ret, np.nan)[np.isfinite(ret).any(1)], 1); O["mean per fill day %, t"] = [100 * float(dm.mean()), float(dm.mean() / dm.std() * len(dm) ** .5)]; O["sharpe equal, learner"] = [sh(one, 365), sh(x, 365)]
    if ch is not None:
        O["main"] = O["grid"][str(ch)]; yr = pd.Series(one).rolling(365, min_periods=180).sum().shift(1); cash = np.where(np.nan_to_num(yr, nan=1.) < 0, 0, one); O["learner less cash rule"] = eq(x, cash, 365); lv = income(np.where(np.isfinite(qv), qv, 0) ** .5, live, ret)[S]; O["learner less volume weights"] = eq(x, lv, 365); O["volume weights less equal"] = eq(lv, one, 365)
        g = np.random.default_rng(2); z = [income(W[:, g.permutation(W.shape[1])], live, ret)[S] for _ in range(15)]; O["wrong coins less equal"] = dict(d=float(np.mean([eq(v, one, 365, B=100)["d"] for v in z])), se=0.); O["learner less wrong coins"] = eq(x, np.mean(z, 0), 365)
        for nm, (a, b) in {"states only": (ch[0], 1e-6), "coin only": (1e-6, ch[1])}.items(): O[nm + " less equal"] = eq(income(learn(live, ret, st, a, b, ch[2]), live, ret)[S], one, 365)
        h = len(x) // 2; O["first half"], O["second half"] = eq(x[:h], one[:h], 365), eq(x[h:], one[h:], 365)
        # does a coin's own earlier profit per fill (net of its day) tell the later one?
        dd_ = ret - np.nanmean(ret, 1, keepdims=True); a, b = [], []; mid = np.flatnonzero(ix >= "2022-01-01")[0]
        for j in range(ret.shape[1]):
            u, w = dd_[:mid, j], dd_[mid:, j]; u, w = u[np.isfinite(u)], w[np.isfinite(w)]
            if len(u) >= 8 and len(w) >= 8: a.append(u.mean()); b.append(w.mean())
        O["coin's past against later profit: link, coins"] = [float(pd.Series(a).corr(pd.Series(b), "spearman")), len(a)]
        # true spread between coins by odd and even fill days
        u, w = np.nanmean(dd_[::2], 0), np.nanmean(dd_[1::2], 0); ok = (np.isfinite(dd_[::2]).sum(0) >= 5) & (np.isfinite(dd_[1::2]).sum(0) >= 5); O["true spread between coins, % a fill"] = float(np.sign(c_ := np.cov(u[ok], w[ok])[0, 1]) * 100 * abs(c_) ** .5)
    return O
if __name__ == "__main__":
    T = coins(); a, b = halves(T["r"].columns)
    if mode == "A": O = go(T, a); k = max(O["grid"], key=lambda z: O["grid"][z]["d"]); O["chosen"] = k
    else:
        ch = eval(json.load(open(OUT + "/q2_A.json"))["chosen"])
        if mode == "plant": O = {str(p): go(T, a, ch, p) for p in (.02, .05)}
        else: O = go(T, b, ch); O["double cost"] = go(T, b, ch, cost=.003)["main"]
    save("q2_" + mode, O)
    def show_(O, i=""):
        for k, v in O.items():
            if isinstance(v, dict) and "p" in v: print(i, k, fmt(v))
            elif isinstance(v, dict): print(i, k); show_(v, i + "  ")
            else: print(i, k, clean(v))
    show_(O)
