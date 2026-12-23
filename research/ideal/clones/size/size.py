"""Bet-size rules on real history. OLD = today's sizing. See PREREG_CLONE2S.md."""
import datetime as dt, math, os, sys
import numpy as np
from numba import njit, prange
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "sim"))
import fast as F, sim, pit
END = dt.date(2025, 6, 30); REF = {"btc": .60, "gold": .16}; CAP, BAND = .85, .2
SPEC = [("lhl", math.log(5), math.log(60), math.log(20)), ("slow", 0, 1, 0), ("range", 0, 1, 0), ("power", 0, 2, 1), ("spk_k", 1.2, 3, 2), ("spk_m", 0, 1, 1),
        ("age0", .2, 1, 1), ("age_n", 2, 40, 10), ("brk_d", .04, .30, .15), ("brk_m", 0, 1, .5)]
NAMES = [s[0] for s in SPEC]; LO, HI, OLD = (np.array([float(s[k]) for s in SPEC]) for k in (1, 2, 3))


def load(a):
    """Calendar-day panel: row d holds the newest close known at 00:00 UTC on day d (closes are labelled with their own day)."""
    nm, s0 = ("y_btc", dt.date(2014, 9, 18)) if a == "btc" else ("y_gold_fut_lh", dt.date(2000, 9, 1)); P = {}
    ir = "y_irx" if a == "btc" else "y_irx_lh"; days, _ = pit.panel([nm], field={nm: "close"}, start=str(s0), end=str(END))
    for f in ("close", "high", "low"): P[f] = np.array([np.nan if v is None else v for v in pit.panel([nm], field={nm: f}, start=str(s0), end=str(END))[1][nm]], float)
    st = pit.panel([nm], field={nm: "close"}, start=str(s0), end=str(END), stamp=True)[1][nm]
    r_ = np.array([np.nan if v is None else v for v in pit.panel([ir], field={ir: "close"}, start=str(s0), end=str(END))[1][ir]], float)
    k = int(np.argmax(np.isfinite(P["close"]))); days = days[k:]; P = {f: v[k:] for f, v in P.items()}; st = st[k:]; r_ = np.nan_to_num(r_[k:])
    dec = np.array([i > 0 and st[i] != st[i - 1] for i in range(len(days))]); assert days[-1] <= END
    fund = np.zeros(len(days))
    if a == "btc":
        D = sim.Data("btc"); m = dict(zip(D.days, D.funding_daily)); fund = np.array([m[d] for d in days]); dv = np.array(days) >= dt.date(2020, 1, 1); fund = fund * .03 / (fund[dv].mean() * 365)
    else: fund = r_ / 100 / 365                    # gold bought outright: money tied up forgoes T-bill interest
    return prep(a, P["close"], P["high"], P["low"], dec, fund) | dict(days=np.array(days))


def prep(a, px, hi, lo, dec, fund):
    c = F.CFG[a]; T = len(px); L = c["lag"]; rx = np.zeros(T); j = np.flatnonzero(dec); ret = np.full(T, np.nan); ret[j[1:]] = px[j[1:]] / px[j[:-1]] - 1; book = np.full(T, T)
    for m in range(len(j) - 1 - L): rx[j[m]] = px[j[m + 1 + L]] / px[j[m + L]] - 1; book[j[m]] = j[m + 1 + L]
    for i in range(T - 2, -1, -1):
        if not dec[i]: book[i] = book[i + 1] if i else T   # carry costs on closed days are booked with the next decision
    if a == "btc": sig = np.r_[np.zeros(30, bool), px[30:] / px[:-30] - 1 > 0]
    else:
        cs = np.cumsum(np.r_[0, px]); sm = lambda k: np.r_[np.zeros(k - 1), (cs[k:] - cs[:-k]) / k]; sig = sm(50) > sm(200)
    with np.errstate(all="ignore"): pk = np.log(hi / lo) ** 2 / (4 * math.log(2))
    pk = np.where(np.isfinite(pk) & (pk > 0), pk, np.nan)
    ff = (.0025, .0007) if a == "gold" else (c["fee"], c["slip"])
    return dict(a=a, dec=dec, rx=rx, ret=ret, sig=sig, pk=pk, fund=fund, book=book, L=L, c=np.array([sum(ff), c["vs"], c["ppy"], c["target"], REF[a]]))


@njit(cache=True)
def target(dec, ret, sig, pk, c, th, L, w):
    """Desired share before the brake, for each day."""
    v = f5 = v60 = s = p = np.nan; lam = .5 ** (1 / math.exp(th[0])); l5, l60, l120 = .5 ** (1 / 5), .5 ** (1 / 60), .5 ** (1 / 120); age = 0; cur = 0.0
    for i in range(len(dec)):
        if dec[i] and ret[i] == ret[i]:
            q = ret[i] ** 2
            if v != v: v = f5 = v60 = s = q; p = pk[i] if pk[i] == pk[i] else q
            else:
                v = lam * v + (1 - lam) * q; f5 = l5 * f5 + (1 - l5) * q; v60 = l60 * v60 + (1 - l60) * q; s = l120 * s + (1 - l120) * q
                p = lam * p + (1 - lam) * (pk[i] if pk[i] == pk[i] else q)
            age = age + 1 if sig[i] else 0; cur = 0.0
            if sig[i] and v > 0:
                m = (1 - th[2]) * math.log(v) + th[2] * math.log(max(p, 1e-12)); m = (1 - th[1]) * m + th[1] * math.log(max(s, 1e-12))
                ann = math.sqrt(math.exp(m) * c[2]); x = c[3] / c[4] * (c[4] / ann) ** th[3]
                if f5 > th[4] ** 2 * v60: x *= th[5]
                x *= min(1.0, th[6] + (1 - th[6]) * age / th[7]); cur = x
        w[i] = cur


@njit(cache=True)
def trade(dec, ret, rx, fund, book, c, L, w, lev, bd, bm, cap, band, cm, H, net):
    """Net excess return booked on the day the price move is known."""
    T = len(dec); held = q1 = 0.0; eq = pk = 1.0; v = np.nan; net[:] = 0
    for i in range(T):
        if dec[i] and ret[i] == ret[i]:
            r = ret[i]; eq *= 1 + (held if L == 0 else q1) * r; pk = max(pk, eq); v = r * r if v != v else F_LAM * v + (1 - F_LAM) * r * r; q1 = held
            t = min(min(w[i] * lev, 1.0) * (bm if eq < (1 - bd) * pk else 1.0), cap)
            if abs(t - held) > band or (t == 0 and held > 0):
                x = abs(t - held) * (c[0] + c[1] * math.sqrt(v)) * cm; held = t
            else: x = 0.0
        else: x = 0.0
        H[i] = held; b = book[i]
        if b < T: net[b] += held * rx[i] - x - held * fund[i]
F_LAM = F.LAM


def sizes(Q, th): w = np.zeros(len(Q["dec"])); target(Q["dec"], Q["ret"], Q["sig"], Q["pk"], Q["c"], np.asarray(th, float), Q["L"], w); return w
def go(Q, w, lev=1.0, bd=.15, bm=.5, cm=1.0, cap=CAP, band=BAND):
    H, n = np.zeros(len(w)), np.zeros(len(w)); trade(Q["dec"], Q["ret"], Q["rx"], Q["fund"], Q["book"], Q["c"], Q["L"], w, lev, bd, bm, cap, band, cm, H, n); return H, n


@njit(cache=True)
def _score(dec, ret, sig, pk, rx, fund, book, c, L, th, era, tr, sb, vb, cap, band):
    """Equal-risk gain per training era; the level is set to today's volatility on the training eras."""
    T = len(dec); w = np.zeros(T); H = np.zeros(T); n = np.zeros(T); target(dec, ret, sig, pk, c, th, L, w); m = np.zeros(T, np.bool_)
    for i in range(T): m[i] = era[i] >= 0 and tr[era[i]]
    tv = 0.0; lev = 1.0; K = len(tr); g = np.full(K, np.nan)
    for e in range(K):
        if tr[e]: tv += vb[e] ** 2
    tv = math.sqrt(tv / tr.sum())
    for _ in range(4):
        trade(dec, ret, rx, fund, book, c, L, w, lev, th[8], th[9], cap, band, 1.0, H, n); sd = n[m].std() * math.sqrt(365)
        if sd <= 1e-6: return g, lev
        lev = min(max(lev * tv / sd, .1), 10.0)
    trade(dec, ret, rx, fund, book, c, L, w, lev, th[8], th[9], cap, band, 1.0, H, n)
    for e in range(K):
        x = n[era == e]; sd = x.std()
        g[e] = (x.mean() / sd * math.sqrt(365) - sb[e]) * vb[e] if sd > 1e-9 else -sb[e] * vb[e]
    return g, lev


@njit(parallel=True, cache=True)
def many(dec, ret, sig, pk, rx, fund, book, c, L, X, era, tr, sb, vb, cap, band):
    G = np.full((len(X), len(tr)), np.nan)
    for j in prange(len(X)): G[j] = _score(dec, ret, sig, pk, rx, fund, book, c, L, X[j], era, tr, sb, vb, cap, band)[0]
    return G


def eras(Q):
    s, n, mo = (2015, 7, 18) if Q["a"] == "btc" else (None, 8, 36); m0 = 2015 * 12 if s else 2001 * 12 + 6
    k = np.array([(d.year * 12 + d.month - 1 - m0) // mo for d in Q["days"]]); return np.where((k >= 0) & (k < n), k, -1), n
