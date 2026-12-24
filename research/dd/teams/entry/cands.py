"""Team entry: 8 entry and exit rules. Every rule is a function M -> dict(wb, wg); panel twins are in PANEL. See PLAN.md. Prices up to the decision mark only."""
import sys; sys.path.insert(0, "/home/user/mint/research/dd")
from functools import partial
from dd import *
from dd import _book

@njit(cache=True)
def sbook(px, want, mult, band, cap, dd, cut):
    """As dd._book, but a change of the rule's own state (mult) always trades."""
    n = len(px); w = np.zeros(n); eq = pk = 1.; h = 0.; last = 1.
    for i in range(n):
        if i: eq *= 1 + h * (px[i] / px[i - 1] - 1); pk = max(pk, eq)
        t = min(want[i] * mult[i] * (cut if eq < (1 - dd) * pk else 1.), cap) if want[i] == want[i] else 0.
        if abs(t - h) > band or (t == 0 and h > 0) or (mult[i] != last and want[i] > 0): h = t
        last = mult[i]; w[i] = h
    return w
def vol60(p):
    r = pd.Series(p).pct_change(); return r.rolling(60, min_periods=20).std().fillna(pd.Series(ewsd(r.values))).fillna(.04).values * 10 ** .5
@njit(cache=True)
def m_asym(p, s, M, arm, k, low):
    n = len(p); o = np.ones(n); on = False; e = m = 1.; armed = cutn = False
    for i in range(n):
        if not s[i] > 0: on = False; continue
        if not on: on = True; e, m, armed, cutn = p[i], M[i], False, False
        if np.log(p[i] / e) >= arm * m: armed = True
        if i >= k:
            if armed and not cutn and p[i] < p[i - k:i].min(): cutn = True
            elif cutn and p[i] > p[i - k:i].max(): cutn = False
        if cutn: o[i] = low
    return o
@njit(cache=True)
def m_cool(p, s, M, k, start, whole):
    n = len(p); o = np.ones(n); on = False; run = 0; e = m = 1.; small = False
    for i in range(n):
        if s[i] > 0:
            if not on: on = True; e, m, small = p[i], M[i], run >= k
            if small and not whole and np.log(p[i] / e) >= m: small = False
            if small: o[i] = start
        elif on: on = False; run = 0 if p[i] > e else run + 1
    return o
@njit(cache=True)
def m_scale(p, s, M, kind):
    """kind 0: thirds with stop, 1: thirds without stop, 2: half until 1 M ahead, 3: half while behind."""
    n = len(p); o = np.ones(n); on = out = False; e = m = 1.; st = 0
    for i in range(n):
        if not s[i] > 0: on = out = False; continue
        if not on or (out and p[i] > e): on, out, e, m, st = True, False, p[i], M[i], 0
        x = np.log(p[i] / e)
        if kind == 3: o[i] = .5 if x < 0 else 1.; continue
        if kind == 2:
            if x >= m: st = 2
            o[i] = 1. if st == 2 else .5; continue
        if not out:
            if kind == 0 and ((st < 2 and x <= -.5 * m) or (st == 2 and x <= 0 )): out = True
            elif x >= m: st = 2
            elif x >= .5 * m: st = max(st, 1)
        o[i] = 0. if out else (st + 1) / 3
    return o
@njit(cache=True)
def gate(p, w, sd, lag, k, stay, low):
    """Flat (low) once p is k volatilities (known lag marks ago) below the best of the last lag+1 marks; back at the exit price or after `stay` marks."""
    n = len(p); o = np.ones(n); off = False; e = 0.; t = 0
    for i in range(lag, n):
        if off and (p[i] >= e or i - t >= stay): off = False
        elif not off and w[i] > 0 and p[i] < p[i - lag:i + 1].max() * (1 - k * sd[i - lag]): off, e, t = True, p[i], i
        if off: o[i] = low
    return o
@njit(cache=True)
def hyst(z, up, dn):
    s = np.zeros(len(z)); h = 0.
    for i in range(len(z)):
        if z[i] > up: h = 1.
        elif z[i] < dn: h = 0.
        s[i] = h
    return s

# ---- Bitcoin
def bsig(M, l): return btc_sig(M, int(l)) if l == int(l) else _sig4(M, round(4 * l))
def _sig4(M, k): p = M.p6[:-1]; s = np.zeros(len(p)); s[k:] = p[k:] > p[:-k]; return s
def bsize(M): return np.minimum(.4 / (btc_vol(M) * 365 ** .5), 1)
def books(M, fm):
    """Four books with a state rule fm(prices, signal) -> multiplier, run on each book's own daily marks."""
    p = M.p6[:-1]; s = btc_sig(M); want = np.nan_to_num(s * bsize(M)); W = np.zeros((4, len(p)))
    for h in range(4): q = p[h::4]; w = sbook(q, want[h::4], fm(q, s[h::4]), .2, .85, .15, .5); W[h] = np.repeat(np.r_[0., w], 4)[4 - h:][:len(p)]
    return W.mean(0)
def gbook(M, fm):
    i = np.flatnonzero(M.dec); s = gold_sig(M); q = M.pg[i]; w = sbook(q, np.nan_to_num(s * np.minimum(.12 / (gold_vol(M) * 252 ** .5), 1))[i], fm(q, s[i]), .2, .85, .15, .5)
    o = np.full(M.n, np.nan); o[i] = np.r_[0., w[:-1]]; o[0] = np.nan_to_num(o[0]); return pd.Series(o).ffill().values
def zmove(p, k, sd, scale=None): q = np.full(len(p), np.nan); q[k:] = np.log(p[k:] / p[:-k]); return q / (sd * (scale or k) ** .5)
def ramp(z, a, b, low): return np.where(np.isfinite(z), 1 - (1 - low) * np.clip((z - a) / (b - a), 0, 1), 1.)

BL, GP = (20, 25, 30, 35, 40), ((40, 160), (45, 180), (50, 200), (55, 220), (60, 240))
def spread(M, looks=BL, pairs=GP): return dict(wb=np.mean([btc_hold(M, bsig(M, l)) for l in looks], 0), wg=np.mean([gold_hold(M, gold_sig(M, a, b)) for a, b in pairs], 0))
def deadzone(M, up=.25, dn=.25): z = zmove(M.p6[:-1], 120, btc_vol(M), 30); return dict(wb=btc_hold(M, hyst(np.nan_to_num(z, nan=-9.), up, -dn)), wg=gold_hold(M))
def stretch(M, a=1.5, b=2.5, low=.5, gold=True):
    wb = btc_hold(M, btc_sig(M) * ramp(zmove(M.p6[:-1], 120, btc_vol(M), 30), a, b, low))
    return dict(wb=wb, wg=gold_hold(M, gold_sig(M) * ramp(zmove(M.pg, 50, gold_vol(M), 50 * 252 / 365), a, b, low)) if gold else gold_hold(M))
def asym(M, arm=2., k=10, low=.5, gold=False): f = lambda p, s: m_asym(p, s, vol60(p), arm, k, low); return dict(wb=books(M, f), wg=gbook(M, f) if gold else gold_hold(M))
def crash(M, k=3., stay=20, low=0.): w = btc_hold(M); return dict(wb=w * gate(M.p6[:-1], w, np.nan_to_num(btc_vol(M), nan=.04), 4, k, stay, low), wg=gold_hold(M))
def cool(M, k=3, start=.5, whole=False): return dict(wb=books(M, lambda p, s: m_cool(p, s, vol60(p), k, start, whole)), wg=gold_hold(M))
def lstate(p, n, low): a = pd.Series(p).rolling(n).mean().values; return np.where(p < a, low, 1.)
def longstate(M, n=200, low=.5, gold=False):
    wb = books(M, lambda p, s: lstate(p, n, low)); return dict(wb=wb, wg=gbook(M, lambda p, s: lstate(p, round(n * 252 / 365), low)) if gold else gold_hold(M))
def scalein(M, kind=0): return dict(wb=books(M, lambda p, s: m_scale(p, s, vol60(p), kind)), wg=gold_hold(M))

# ---- other markets: finished holdings, so nothing is banded or braked twice
done = lambda w: dict(want=w, band=0., cap=1., brake=(9., 1.))
def pstate(fm): 
    def f(p, ppy, kind): s, z = panel_base(p, ppy, kind); p = np.asarray(p, float); return done(sbook(p, np.nan_to_num(s * z), fm(p, s, kind), .2, .85, .15, .5))
    return f
def p_spread(p, ppy, kind, looks=BL, pairs=GP):
    x = pd.Series(np.asarray(p, float)); z = np.nan_to_num(panel_base(p, ppy, kind)[1]); r = lambda a: round(a * .7)
    S = [(x > x.shift(l)) for l in looks] if kind == "coin" else [x.rolling(r(a)).mean() > x.rolling(r(b)).mean() for a, b in pairs]; return done(np.mean([_book(x.values, s.values * z, .2, .85, .15, .5) for s in S], 0))
def pz(p, kind): k = 30 if kind == "coin" else 35; p = np.asarray(p, float); return zmove(p, k, np.maximum(ewsd(pd.Series(p).pct_change().values), 1e-6))
def p_dead(p, ppy, kind, up=.25, dn=.25):
    s, z = panel_base(p, ppy, kind)
    if kind == "coin": return hyst(np.nan_to_num(pz(p, kind), nan=-9.), up, -dn) * z
    x = pd.Series(np.asarray(p, float)); g = np.log(x.rolling(35).mean() / x.rolling(140).mean()).values / (np.maximum(ewsd(x.pct_change().values), 1e-6) * 35 ** .5); return hyst(np.nan_to_num(g, nan=-9.), up, -dn) * z
def p_stretch(p, ppy, kind, a=1.5, b=2.5, low=.5): s, z = panel_base(p, ppy, kind); return s * z * ramp(pz(p, kind), a, b, low)
def p_crash(p, ppy, kind, k=3., stay=5, low=0.):
    s, z = panel_base(p, ppy, kind); p = np.asarray(p, float); w = _book(p, np.nan_to_num(s * z), .2, .85, .15, .5); return done(w * gate(p, w, np.nan_to_num(ewsd(pd.Series(p).pct_change().values), nan=.04), 1, k, stay, low))

CANDS = dict(SPREAD=spread, DEADZONE=deadzone, STRETCH=stretch, ASYM=asym, CRASH=crash, COOL=cool, LONGSTATE=longstate)
CANDS["SCALE2-RE"] = scalein
PANEL = {"SPREAD": p_spread, "DEADZONE": p_dead, "STRETCH": p_stretch, "CRASH": p_crash, "ASYM": pstate(lambda p, s, k: m_asym(p, s, vol60(p), 2., 10, .5)), "COOL": pstate(lambda p, s, k: m_cool(p, s, vol60(p), 3, .5, False)),
         "LONGSTATE": pstate(lambda p, s, k: lstate(p, 200 if k == "coin" else 140, .5)), "SCALE2-RE": pstate(lambda p, s, k: m_scale(p, s, vol60(p), 0))}
P = partial
NEIGH = {"SPREAD": {"25 to 35 days": P(spread, looks=(25, 27.5, 30, 32.5, 35), pairs=GP[1:4]), "15 to 45 days": P(spread, looks=(15, 22.5, 30, 37.5, 45), pairs=((30, 120), (40, 160), (50, 200), (60, 240))), "9 looks": P(spread, looks=tuple(np.arange(20, 41, 2.5))), "Bitcoin only": P(spread, pairs=((50, 200),)), "gold only": P(spread, looks=(30,))},
         "DEADZONE": {".125": P(deadzone, up=.125, dn=.125), ".5": P(deadzone, up=.5, dn=.5), "on buys only": P(deadzone, dn=0.), "on sales only": P(deadzone, up=0.)},
         "STRETCH": {"1 to 2": P(stretch, a=1., b=2.), "2 to 3": P(stretch, a=2., b=3.), "to zero": P(stretch, low=0.), "Bitcoin only": P(stretch, gold=False)},
         "ASYM": {"5 days": P(asym, k=5), "20 days": P(asym, k=20), "armed at 1 M": P(asym, arm=1.), "armed at 3 M": P(asym, arm=3.), "to zero": P(asym, low=0.), "gold too": P(asym, gold=True)},
         "CRASH": {"2 volatilities": P(crash, k=2.), "4 volatilities": P(crash, k=4.), "half": P(crash, low=.5), "back after 2 days": P(crash, stay=8), "back after 10 days": P(crash, stay=40)},
         "COOL": {"2 losses": P(cool, k=2), "4 losses": P(cool, k=4), "start at zero": P(cool, start=0.), "half for the whole trade": P(cool, whole=True)},
         "LONGSTATE": {"100 days": P(longstate, n=100), "150 days": P(longstate, n=150), "300 days": P(longstate, n=300), "to zero": P(longstate, low=0.), "gold too": P(longstate, gold=True)},
         "SCALE2-RE": {"thirds, no stop": P(scalein, kind=1), "half until 1 M ahead (SCALE1-PROOF)": P(scalein, kind=2), "half while behind (BEHIND-HALF)": P(scalein, kind=3)}}
