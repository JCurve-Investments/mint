"""REVIEW-A: dollar ledger of the whole account, written from words only (step 1, blind)."""
import sys, json, os, numpy as np, pandas as pd
sys.path.insert(0, "/home/user/mint/research/refine/bench")
import dd
from numba import njit
CUT = pd.Timestamp("2025-07-01"); OUT = "/home/user/mint/research/refine/review/a/out"
W = {"2020": ("2020-01-01", "2025-06-26"), "2022": ("2022-01-01", "2025-06-26")}

@njit(cache=False)
def run(p, wb, sb, f6, pg, wg, sg, dec, ir, coinfee, perpfee, sa, sv, slip_all, goldfee, gslip, ter, band, pair, dead, bspread, earn, upkeep, disc, nband=-1.):
    """dead: share of the account earning nothing. disc: yearly loss on dollars held (stablecoin). Returns end-of-day equity, 6-hour state, yearly cost buckets."""
    n = len(pg); eq = np.zeros(n); st = np.zeros((4 * n, 5)); B = np.zeros((n, 8))   # buckets: coin fee, perp fee, slippage, gold trade, gold ter, interest, funding, borrow
    zb = band if nband < 0 else nband   # added after step 1: own zone for net Bitcoin (checked once a day) and gold; default unchanged
    K = 1.; C = 0.; S = 0.; G = 0.; last = -1.; traded = np.zeros(4)
    for t in range(4 * n):
        d = t // 4; E = K + C - 0. + G; tc = .5 * pair * E; tn = .5 * wb[t] * E; net = C - S; dC = 0.
        if abs(C - tc) > band * E or t == 0: dC = tc - C
        sl = sa + sv * sb[t]; trend = wb[t] != last; newnet = net
        if trend or (abs(net - tn) > zb * E and (nband < 0 or t % 4 == 0)): newnet = tn
        nS = C + dC - newnet; dS = nS - S; c1 = abs(dC) * coinfee; c2 = abs(dS) * perpfee
        c3 = (abs(newnet - net) if trend else 0.) * sl
        if slip_all: c3 = (abs(dS) + abs(dC)) * sl
        K -= dC + c1 + c2 + c3; C += dC; S = nS; last = wb[t]; B[d, 0] -= c1 / E; B[d, 1] -= c2 / E; B[d, 2] -= c3 / E; traded[0] += abs(dC) / E; traded[1] += abs(dS) / E
        st[t, 0] = C; st[t, 1] = S; st[t, 2] = G; st[t, 3] = K; st[t, 4] = K + C + G
        r = p[t + 1] / p[t] - 1; fu = S * f6[t] - .5 * E * upkeep / 1460; K += -S * r + fu; C *= 1 + r; S *= 1 + r; B[d, 6] += fu / E
        if t % 4 == 3:
            if d: G *= pg[d] / pg[d - 1]
            E = K + C + G; fee = G * ter / 365; G -= fee; ec = K - dead * E
            i = (ec * max(ir[d], 0.) * earn if ec > 0 else 0.) - (0. if K > 0 else -K * (max(ir[d], 0.) + bspread / 365)) - max(K, 0.) * disc / 365
            K += i; B[d, 4] -= fee / E; B[d, 5] += i / E; tg = .5 * wg[d] * E; tr = d > 0 and wg[d] != wg[d - 1]
            if dec[d] and (tr or abs(G - tg) > zb * E):
                q = abs(tg - G); c = q * goldfee + (q * (sa + sv * sg[d]) if (gslip and (tr or slip_all)) else 0.); K -= tg - G + c; G = tg; B[d, 3] -= c / E; traded[2] += q / E
            eq[d] = K + C + G
    return eq, st, B, traded

BASE = dict(coinfee=.001, perpfee=.0005, sa=.0003, sv=.02, slip_all=False, goldfee=.0005, gslip=True, ter=.001, band=.02, pair=.75, dead=.025, bspread=.015, earn=1., upkeep=0., disc=0., nband=-1.)
OWN = dict(dead=.125)
def refined(M, c, mult=1., **k):
    a = {**BASE, **k}
    for x in ("coinfee", "perpfee", "sa", "sv", "goldfee"): a[x] *= mult
    sb = np.nan_to_num(dd.btc_vol(M), nan=.04); sg = np.nan_to_num(dd.gold_vol(M), nan=.01)
    eq, st, B, tr = run(M.p6, np.asarray(c["wb"], float), sb, np.repeat(M.fund, 4) / 1460, M.pg, np.asarray(c["wg"], float), sg, M.dec, M.ir, **a)
    r = pd.Series(np.r_[eq[0], eq[1:] / eq[:-1]] - 1, M.days); return r, st, pd.DataFrame(B, M.days, columns="coinfee perpfee slip goldtrade goldfee interest funding x".split())
def mint200(M):
    """Each book's size times .5 while its price is under the average of its own last 200 daily prices (that day included); no halving before 200 prices exist."""
    p = M.p6[:-1]; o = np.ones(len(p))
    for h in range(4): q = p[h::4]; m = pd.Series(q).rolling(200).mean().values; o[h::4] = np.where(q < m, .5, 1.)
    want = dd.btc_sig(M) * np.nan_to_num(np.minimum(.4 / (dd.btc_vol(M) * 365 ** .5), 1)); X = np.zeros((4, len(p)))
    for h in range(4): w = book2(p[h::4], want[h::4], o[h::4]); X[h] = np.repeat(np.r_[0., w], 4)[4 - h:][:len(p)]
    return dict(wb=X.mean(0), wg=dd.gold_hold(M))
@njit
def book2(px, want, ma):
    """MINT's book; a change of the 200-day state trades at once whatever the band."""
    w = np.zeros(len(px)); eq = pk = 1.; h = 0.
    for i in range(len(px)):
        if i: eq *= 1 + h * (px[i] / px[i - 1] - 1); pk = max(pk, eq)
        t = min(want[i] * ma[i] * (.5 if eq < .85 * pk else 1.), .85)
        if abs(t - h) > .2 or (t == 0 and h > 0) or (i and ma[i] != ma[i - 1] and t > 0): h = t
        w[i] = h
    return w
def se(x, L=91, B=4000, seed=5):
    x = np.asarray(x); n = len(x); i = np.random.default_rng(seed).integers(0, n - L + 1, (B, int(np.ceil(n / L)))); cs = np.r_[0, np.cumsum(x)]; return 36500 * float(((cs[i + L] - cs[i]).sum(1) / (i.shape[1] * L)).std())
def growth(r): return 100 * float((np.prod(1 + r)) ** (365 / len(r)) - 1)
def fall(r): e = np.cumprod(1 + np.asarray(r)); return 100 * float(1 - (e / np.maximum.accumulate(np.r_[1, e])[1:]).min())
def pair(a, b):
    o = {}
    for w, (s, e) in W.items(): x, y = a[s:e].values, b[s:e].values; o[w] = dict(growth=growth(x), fall=fall(x), base_growth=growth(y), base_fall=fall(y), gain=36500 * float((x - y).mean()), err=se(x - y), growth_gain=growth(x) - growth(y))
    return o
def markets(): return {"3%": dd.real(), "real": dd.real("actual")}
def rnd(o): return {k: rnd(v) for k, v in o.items()} if isinstance(o, dict) else [rnd(v) for v in o] if isinstance(o, list) else round(float(o), 3) if isinstance(o, (float, np.floating)) else o
def save(n, o): json.dump(rnd(o), open(f"{OUT}/{n}.json", "w"), indent=1)
