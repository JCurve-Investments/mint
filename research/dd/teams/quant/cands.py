"""Team quant: five rules from the professional literature. See PLAN.md."""
import sys; sys.path.insert(0, "/home/user/mint/research/dd")
from dd import *
from dd import _book

# ------------------------------------------------------------ Barroso & Santa-Clara: own-return volatility
def bsc_mult(own, win, lo=.25, hi=2.):
    """own: the rule's own returns; value at i uses returns up to and including i."""
    v = pd.Series(own).rolling(win).std().values; m = pd.Series(v).expanding().median().values
    with np.errstate(all="ignore"): k = np.where(np.isfinite(v), np.clip(m / np.maximum(v, 1e-9), lo, hi), 1.)
    return k
def _btc_day_own(M, wb):
    """Return of the Bitcoin half per calendar day (held weights, before costs); known at 00:00 of the next day."""
    return np.add.reduceat(wb * M.r6, np.arange(0, 4 * M.n, 4))
def _b_size(M): return np.minimum(.4 / (btc_vol(M) * 365 ** .5), 1)
def _g_size(M): return np.minimum(.12 / (gold_vol(M) * 252 ** .5), 1)
def _g_own(M, wg): return np.r_[0., wg[:-1]] * np.r_[0., M.pg[1:] / M.pg[:-1] - 1]     # day d's return, known at d's close
def bsc(M, wins=(182, 126), hi=2.):
    kb = np.r_[1., bsc_mult(_btc_day_own(M, btc_hold(M)), wins[0], hi=hi)[:-1]]
    i = np.flatnonzero(M.dec); own = np.add.reduceat(_g_own(M, gold_hold(M)), np.r_[0, i[:-1] + 1]); kg = np.ones(M.n); kg[i] = bsc_mult(own, wins[1], hi=hi)
    return dict(wb=btc_hold(M, size=_b_size(M) * np.repeat(kb, 4)), wg=gold_hold(M, size=_g_size(M) * kg))
def bsc_panel(win=(182, 126), hi=2.):
    def f(p, ppy, kind):
        sg, sz = panel_base(p, ppy, kind); w = _book(np.asarray(p, float), np.nan_to_num(sg * sz), .2, .85, .15, .5); lag = 0 if kind == "coin" else 1; w = np.r_[np.zeros(lag + 1), w][:len(p)]
        return sg * sz * bsc_mult(w * np.r_[0., p[1:] / p[:-1] - 1], win[0 if kind == "coin" else 1], hi=hi)
    return f

# ------------------------------------------------------------ response that falls when a trend is stretched
def resp(x, pk=2 ** .5): x = np.nan_to_num(np.asarray(x, float)); return np.where(x <= pk, 1., x / pk * np.exp(.5 - x ** 2 / (2 * pk ** 2)))
def width(a, b): k = np.arange(b); return float(np.sqrt(((np.maximum(1 - k / a, 0) - (1 - k / b)) ** 2).sum()))   # sd of (average a - average b) of a random walk, in daily sds
def stretch(M, pk=2 ** .5, gold=True):
    p = M.p6[:-1]; z = np.zeros(len(p)); z[120:] = (p[120:] / p[:-120] - 1) / (btc_vol(M)[120:] * 30 ** .5); g = _g_size(M)
    if gold:
        q = pd.Series(M.pg, M.days)
        if M.name == "real": L = gold_long().px; q = pd.concat([L[L.index < M.days[0]], q])
        d = (q.rolling(50).mean() / q.rolling(200).mean() - 1).reindex(M.days).values; g = g * resp(d / (gold_vol(M) * (252 / 365) ** .5 * width(50, 200)), pk)
    return dict(wb=btc_hold(M, size=_b_size(M) * resp(z, pk)), wg=gold_hold(M, size=g))
def stretch_panel(pk=2 ** .5):
    def f(p, ppy, kind):
        s = pd.Series(np.asarray(p, float)); sg, sz = panel_base(p, ppy, kind); v = np.maximum(ewsd(s.pct_change().values), 1e-6)
        z = (s / s.shift(30) - 1) / (v * 30 ** .5) if kind == "coin" else (s.rolling(35).mean() / s.rolling(140).mean() - 1) / (v * width(35, 140)); return sg * sz * resp(z, pk)
    return f

# ------------------------------------------------------------ trade to the edge of the no-trade zone
@njit(cache=True)
def _edge(px, want, band, cap, dd, cut):
    n = len(px); w = np.zeros(n); eq = pk = 1.; h = 0.
    for i in range(n):
        if i: eq *= 1 + h * (px[i] / px[i - 1] - 1); pk = max(pk, eq)
        t = min(want[i] * (cut if eq < (1 - dd) * pk else 1.), cap) if want[i] == want[i] else 0.
        if t == 0 or h == 0: h = t
        elif t > h + band: h = t - band
        elif t < h - band: h = t + band
        w[i] = h
    return w
def buffer(M, band=.2):
    p = M.p6[:-1]; want = np.nan_to_num(btc_sig(M) * _b_size(M)); W = np.zeros((4, len(p)))
    for h in range(4): w = _edge(p[h::4], want[h::4], band, .85, .15, .5); W[h] = np.repeat(np.r_[0., w], 4)[4 - h:][:len(p)]
    i = np.flatnonzero(M.dec); w = _edge(M.pg[i], np.nan_to_num(gold_sig(M) * _g_size(M))[i], band, .85, .15, .5); o = np.full(M.n, np.nan); o[i] = np.r_[0., w[:-1]]; o[0] = np.nan_to_num(o[0])
    return dict(wb=W.mean(0), wg=pd.Series(o).ffill().values)
def buffer_panel(band=.2):
    def f(p, ppy, kind): sg, sz = panel_base(p, ppy, kind); return dict(want=_edge(np.asarray(p, float), np.nan_to_num(sg * sz), band, .85, .15, .5), band=0., brake=(9., 1.))
    return f

# ------------------------------------------------------------ money between the two halves by cushion
@njit(cache=True)
def _share(ra, rb, floor, contra, gap):
    """Share of half a for the NEXT day after seeing day i's returns."""
    n = len(ra); o = np.full(n, .5); ea = eb = pa = pb = 1.; s = .5
    for i in range(n):
        ea *= 1 + ra[i]; eb *= 1 + rb[i]; pa = max(pa, ea); pb = max(pb, eb); a = max(1 - floor * pa / ea, .02); b = max(1 - floor * pb / eb, .02); t = b / (a + b) if contra else a / (a + b)
        if abs(t - s) > gap: s = t
        o[i] = s
    return o
def cushion(M, floor=.8, contra=False):
    """Bitcoin's share changes at 00:00 of the next day; gold's one close later (gold needs a session to trade)."""
    m = mint(M); s = _share(_btc_day_own(M, m["wb"]), _g_own(M, m["wg"]), floor, contra, .05); sb = np.r_[.5, s[:-1]]
    i = np.flatnonzero(M.dec); g = np.full(M.n, np.nan); g[i] = np.r_[.5, s[i][:-1]]; g[0] = .5; sg = 1 - pd.Series(g).ffill().values
    return dict(wb=m["wb"] * np.repeat(2 * sb, 4), wg=m["wg"] * 2 * sg)
def pair_test(contra, floor=.8, B=300, L=91):
    P = panel(); names = np.random.default_rng(11).permutation(list(P)); A, Q = {}, {}
    for x, y in zip(names[::2], names[1::2]):
        d = {}
        for k in (x, y):
            s, ppy, kind = P[k]; sg, sz = panel_base(s.values, ppy, kind); w = _book(s.values.astype(float), np.nan_to_num(sg * sz), .2, .85, .15, .5); lag = 0 if kind == "coin" else 1; d[k] = pd.DataFrame(dict(w=np.r_[np.zeros(lag + 1), w][:len(w)], r=s.pct_change().fillna(0).values), s.index), (.0015 if kind == "coin" else .0005)
        ix = d[x][0].index.intersection(d[y][0].index)
        if len(ix) < 1500: continue
        (a, ca), (b, cb) = d[x], d[y]; a, b = a.loc[ix], b.loc[ix]; s = _share((a.w * a.r).values, (b.w * b.r).values, floor, contra, .05); s = np.r_[.5, .5, s[:-2]]   # one session to trade
        f = lambda u, v: u * a.r.values + v * b.r.values - np.abs(np.diff(u, prepend=0)) * ca - np.abs(np.diff(v, prepend=0)) * cb
        A[x + "/" + y] = pd.Series(f(s * a.w.values, (1 - s) * b.w.values), ix); Q[x + "/" + y] = pd.Series(f(.5 * a.w.values, .5 * b.w.values), ix)
    A, Q = (pd.DataFrame(z).sort_index().fillna(0) for z in (A, Q)); sa = A.std(); A = A * (Q.std() / sa.where(sa > 0)).fillna(0)
    f = lambda X: X.mean(0) * 252 / np.maximum(mdd(X.T), .02); fa, fb = f(A.values), f(Q.values); z = np.array([(f(A.values[i]) - f(Q.values[i])).mean() for i in boot(len(A), B, L)])
    return dict(pairs=dict(markets=A.shape[1], rpf_gain=float((fa - fb).mean()), se=float(z.std()), p=float((z <= 0).mean()), better_share=float((fa > fb).mean()), equal_vol_gain_pts=25200 * float((A - Q).values.mean())))

CANDS = {"BSC": bsc, "STRETCH": stretch, "BUFFER": buffer, "CUSHION": cushion, "CONTRA": lambda M: cushion(M, contra=True)}
NEIGH = {"BSC": {"3 months": lambda M: bsc(M, (91, 63)), "12 months": lambda M: bsc(M, (365, 252)), "only cuts": lambda M: bsc(M, hi=1.)},
  "STRETCH": {"peak 1": lambda M: stretch(M, 1.), "peak 2": lambda M: stretch(M, 2.), "Bitcoin only": lambda M: stretch(M, gold=False)},
  "BUFFER": {"band .1": lambda M: buffer(M, .1), "band .3": lambda M: buffer(M, .3)},
  "CUSHION": {"floor .7": lambda M: cushion(M, .7), "floor .9": lambda M: cushion(M, .9)},
  "CONTRA": {"floor .7": lambda M: cushion(M, .7, True), "floor .9": lambda M: cushion(M, .9, True)}}
PANEL = {"BSC": bsc_panel(), "STRETCH": stretch_panel(), "BUFFER": buffer_panel()}
