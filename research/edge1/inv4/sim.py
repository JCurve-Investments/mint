"""Order simulator on 100 ms best bid/ask and all trades. Prices in ticks of 0.1 dollar; a sell is a buy in mirrored prices."""
import os; os.environ.setdefault("NUMBA_NUM_THREADS", "1")
import json, sys, numpy as np, pandas as pd
from numba import njit
H_ = os.path.dirname(os.path.abspath(__file__)); TK = "/tmp/e8/raw/e1/inv4/ticks"; LAT = 1000
@njit(cache=True)
def take(tb, opp, oppq, t, size):
    """Average price paid by an immediate order that arrives at t; the part above the displayed size pays one tick more per displayed size used up."""
    k = min(max(np.searchsorted(tb, t, side="right") - 1, 0), len(tb) - 1); ex = max(0., size - oppq[k]); return opp[k] + (ex / size) * (1. + .5 * ex / max(oppq[k], 1e-3))
@njit(cache=True)
def rest(tb, own, opp, ownq, oppq, sh, tt, tp, tq, th, t0, W, size, trig, every, cap, theta):
    """returns price paid (average), share filled resting, time of first resting fill, end time. trig/every/cap in ticks/ms/ticks (negative = off), theta: go immediate when own side's share of size passes it."""
    k = max(np.searchsorted(tb, t0, side="right") - 1, 0); j = np.searchsorted(tt, t0, side="right"); arr = own[k]; p = arr; ahead = ownq[k]; live = t0 + LAT; placed = False; seen = 0.; got = 0.; paid = 0.; g0 = 0.; first = -1.; last = t0; end = t0 + W; n = len(tb); m = len(tt); stop = end
    while True:
        k += 1; now = tb[k] if k < n else end + 1; lim = min(now, end)
        if not placed and live <= lim:                                              # arrival: state is the last row before
            q = k - 1
            if opp[q] <= p: p = own[q]; ahead = ownq[q]; live = max(live, tb[q]) + LAT                        # would have crossed: refused, tried again at the best price
            else:
                placed = True; seen = 0.; g0 = got
                if own[q] == p: ahead = ownq[q]
                elif own[q] < p: ahead = 0.                                          # we improve the best price; if the price is above ours keep the size last seen there
        while j < m and tt[j] <= lim:
            if placed and tt[j] >= live:
                f = 0.
                if tp[j] < p: f = size - got
                elif tp[j] == p and th[j]: seen += tq[j]; f = max(g0 + min(max(seen - ahead, 0.), size - g0) - got, 0.)
                if f > 1e-12:
                    if first < 0: first = tt[j]
                    paid += f * p; got += f
                    if got >= size - 1e-9: return paid / size, 1., first, float(tt[j])
            j += 1
        if now > end: break
        if cap >= 0 and own[k] - arr > cap: stop = now; break
        if theta >= 0 and sh[k] > theta: stop = now; break
        if trig >= 0 and placed and own[k] - p > trig and now - last >= every: p = own[k]; ahead = ownq[k]; live = now + LAT; placed = False; last = now
    left = size - got; return (paid + left * take(tb, opp, oppq, stop + LAT, left)) / size, got / size, first, float(stop + LAT)
FEE = dict(deribit=(1.5, 3.5), kraken=(2., 5.), binance=(2., 5.), coinbase_intro=(0., 3.))
def settings():
    S = {"1 immediate": ("now",)}
    for w in (5, 15, 30, 60): S[f"2 patient {w}m"] = ("rest", w, -1, 0, -1, -1)
    for t in (.5, 2, 5):
        for e in (5, 60):
            for c in (5, 15, -1): S[f"3 follow >{t}hp every {e}s cap {c if c > 0 else 'never'}"] = ("rest", 30, t, e, c, -1)
    for n in (4, 6):
        for d in (30, 60):
            for how in ("now", "patient"): S[f"4 split {n} over {d}m {how}"] = ("split", n, d, how)
    for x in (.3, .5, .7): S[f"5 patient if own share<{x}"] = ("if_share", x)
    for x in (1, 3, 10): S[f"5 patient if queue<{x}x minute"] = ("if_queue", x)
    for x in (.8, .9, .95): S[f"5 patient until own share>{x}"] = ("rest", 30, -1, 0, -1, x)
    for w in (5, 15, 30, 60): S[f"6 wait {w}m then patient"] = ("wait", w)
    for w in (30, 60): S[f"6 wait for calm max {w}m"] = ("calm", w)
    return S
SET = settings()
def load(D):
    q, t = pd.read_parquet(f"{TK}/{D}.q.parquet"), pd.read_parquet(f"{TK}/{D}.t.parquet"); return q, t
class Side:
    """one direction's view of a day"""
    def __init__(s, q, t, g):
        s.g = g; s.tb = q.t.values.astype("f8"); b, a, bq, aq = [q[c].values.astype("f8") for c in ("b", "a", "bq", "aq")]; s.own, s.opp, s.oq, s.pq = (b, a, bq, aq) if g > 0 else (-a, -b, aq, bq); s.mid = (s.own + s.opp) / 2; x = s.oq / np.maximum(s.oq + s.pq, 1e-9); c = np.r_[0, np.cumsum(x)]; n = np.arange(1, len(x) + 1); lo = np.maximum(n - 100, 0); s.sh = (c[n] - c[lo]) / (n - lo)       # last 100 rows, about 10 s
        s.tt = t.t.values.astype("f8"); s.tp = g * t.p.values.astype("f8"); s.tq = t.q.values.astype("f8"); s.th = t.sell.values if g > 0 else ~t.sell.values; s.cv = np.r_[0, np.cumsum(s.tq * s.th)]
    def i(s, t): return max(int(np.searchsorted(s.tb, t, side="right")) - 1, 0)
    def rest(s, t0, W, size, trig=-1, every=0, cap=-1, theta=-1): u = abs(s.mid[s.i(t0)]) * 1e-4; return rest(s.tb, s.own, s.opp, s.oq, s.pq, s.sh, s.tt, s.tp, s.tq, s.th, t0, W * 6e4, size, trig * u if trig >= 0 else -1., every * 1e3, cap * u if cap >= 0 else -1., float(theta))
    def now(s, t0, size): return take(s.tb, s.opp, s.pq, t0 + LAT, size), 0., -1., t0 + LAT
    def run(s, how, t0, size):
        k = how[0]
        if k == "now": return s.now(t0, size)
        if k == "rest": return s.rest(t0, *((how[1], size) + tuple(how[2:])))
        if k == "split":
            _, n, d, h = how; w = d / n; R = [s.now(t0 + i * w * 6e4, size / n) if h == "now" else s.rest(t0 + i * w * 6e4, w, size / n) for i in range(n)]; f = [r[2] for r in R if r[2] > 0]; return np.mean([r[0] for r in R]), np.mean([r[1] for r in R]), f[0] if f else -1., R[-1][3]
        i = s.i(t0)
        if k == "if_share": return s.rest(t0, 30, size) if s.sh[i] < how[1] else s.now(t0, size)
        if k == "if_queue": v = s.cv[np.searchsorted(s.tt, t0, side="right")] - s.cv[np.searchsorted(s.tt, t0 - 6e4, side="right")]; return s.rest(t0, 30, size) if s.oq[i] < how[1] * v else s.now(t0, size)
        if k == "wait": return s.rest(t0 + how[1] * 6e4, 30, size)
        if k == "calm":
            for m in range(how[1] + 1):
                t = t0 + m * 6e4; x = s.mid[s.i(t - 3e5):s.i(t) + 1]
                if (x.max() - x.min()) / abs(x[-1]) < 1e-3 or m == how[1]: return s.rest(t, 30, size)
def quality(s, t0, need=97):
    """no hole above 60 s; the 00:01 cases have only one minute of history, so the calm rule sees less there"""
    a, b = s.i(t0 - 3e5), s.i(t0 + need * 6e4); return b > a and s.tb[a] <= t0 - 5.5e4 and s.tb[b] >= t0 + (need - 1) * 6e4 and np.diff(s.tb[a:b + 1]).max() < 6e4
M1 = None
def move24(t0):
    global M1
    if M1 is None: d = pd.read_parquet("/tmp/e8/raw/v2/m1_BTC.parquet", columns=["t", "c"]); M1 = pd.Series(d.c.values, d.t.values)
    m = int(t0 // 60000); return M1.get(m - 1, np.nan) / M1.get(m - 1441, np.nan) - 1                     # closes of the last finished minutes
def cases(D, R, own):
    m = pd.Timestamp(D).value / 1e6; O = []
    if D in R: O += [("H", m + x * 6e4, None) for x in (1, 361, 721, 1081)] + [("R", m + x * 6e4, g) for x in R[D] for g in (1, -1)]
    if D in own: O += [("B", m + 6e4, int(np.sign(own[D])))]
    return O
def one(D, R, own, SETS=None, sizes=(.02, .1, 1.)):
    q, t = load(D); S = {g: Side(q, t, g) for g in (1, -1)}; O = []
    for smp, t0, g in cases(D, R, own):
        if g is None:
            v = move24(t0)
            if not np.isfinite(v) or v == 0: continue
            g = 1 if v > 0 else -1
        s = S[g]
        if not quality(s, t0): O.append(dict(day=D, smp=smp, t0=t0, g=g, name="hole")); continue
        i0 = s.i(t0); mid = s.mid[i0]; u = abs(mid) * 1e-4
        for size in sizes:
            for nm, how in (SETS or SET).items():
                p, f, tf, te = s.run(how, t0, size); aft = (s.mid[s.i(tf + 3e5)] - s.mid[s.i(tf)]) / u if tf > 0 else np.nan
                O.append(dict(day=D, smp=smp, t0=t0, g=g, name=nm, size=size, px=(p - mid) / u, f=f, wait=(te - t0) / 6e4, first=(tf - t0) / 6e4 if tf > 0 else np.nan, after=aft, gap=(s.opp[i0] - s.own[i0]) / 2 / u, queue=s.oq[i0]))
    return O
