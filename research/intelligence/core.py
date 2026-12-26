"""Prices in, readings and Best MINT's own decisions out. Pure functions: no files, no clock, no network.

Best MINT's rule (signal, volatility, size, brake, band) is copied from FWD-V1, research/ideal/forward/v14/live.py on
branch claude/project-thread-1hg7pr, and tests/test_all.py checks that both give the same decisions.
"""
import math
import numpy as np
from scipy.signal import lfilter

SPEC = {"btc": dict(target=.40, ppy=365, fee=.0005, slip=.0003), "gold": dict(target=.12, ppy=252, fee=.0025, slip=.0007)}
BAND, CAP, BRAKE = .2, .85, .85
LAM = .5 ** (1 / 20)


def returns(p):
    r = np.zeros(len(p))
    r[1:] = np.diff(p) / p[:-1]
    return r


def volatility(p):
    """One-day volatility with a 20-day half-life, for every day. Day 0 has none."""
    r2 = returns(p)[1:] ** 2
    v = np.full(len(p), np.nan)
    if len(r2):
        v[1:] = np.sqrt(lfilter([1 - LAM], [1, -LAM], r2, zi=[LAM * r2[0]])[0])
    return v


def mean_last(x, n):
    c = np.cumsum(np.r_[0., x])
    out = np.full(len(x), np.nan)
    out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


def calendar_averages(days, p):
    """Gold's 50 and 200 day averages over CALENDAR days (a closed day repeats the last close), read on session days."""
    d = np.array(days, "datetime64[D]")
    every = np.arange(d[0], d[-1] + np.timedelta64(1, "D"))
    q = p[np.searchsorted(d, every, side="right") - 1]
    at = np.searchsorted(every, d)
    return mean_last(q, 50)[at], mean_last(q, 200)[at]


def trend(asset, days, p):
    """(is the trend on, its strength in units of the asset's own swing). Not known in the warm-up: off, nan."""
    v = volatility(p)
    if asset == "btc":
        m = np.full(len(p), np.nan)
        m[30:] = p[30:] / p[:-30] - 1
        s = m / (v * math.sqrt(30))
    else:
        a, b = calendar_averages(days, p)
        m = a / b - 1
        s = m / (v * math.sqrt(100))
    return np.nan_to_num(m, nan=-1.) > 0, s


def book(asset, p, on, start):
    """Best MINT's decisions for one book from day `start`: weight held AFTER the decision at each close, and its trade cost."""
    s, v, n = SPEC[asset], volatility(p), len(p)
    held, cost = np.zeros(n), np.zeros(n)
    w = 0.
    eq = pk = 1.
    for i in range(start, n):
        if i > start:
            # gold is filled one close later, so its book earns the weight decided one close earlier
            x = held[i - 1] if asset == "btc" else held[i - 2] if i - 2 >= start else 0.
            eq *= 1 + x * (p[i] / p[i - 1] - 1)
            pk = max(pk, eq)
        want = min(on[i] * min(s["target"] / (v[i] * math.sqrt(s["ppy"])), 1) * (.5 if eq < BRAKE * pk else 1), CAP)
        new = want if abs(want - w) > BAND or (want == 0 and w > 0) else w
        cost[i] = abs(new - w) * (s["fee"] + s["slip"] + .02 * v[i])
        held[i] = w = new
    return held, cost


def median_before(x, look):
    """Median of the last `look` known values up to and including each day."""
    out = np.full(len(x), np.nan)
    for i in range(len(x)):
        w = x[max(0, i - look + 1):i + 1]
        w = w[np.isfinite(w)]
        if len(w) >= 100:
            out[i] = np.median(w)
    return out


def age(on):
    """Days since the trend switched on (1 on the first day), 0 when off."""
    out = np.zeros(len(on), int)
    for i in range(len(on)):
        out[i] = 0 if not on[i] else 1 + (out[i - 1] if i else 0)
    return out


CONDITIONS = {
    "stormy": "Bitcoin or gold swings more than its own middle value of the last 500 days",
    "young": "the trend is at most 10 days old",
    "weak": "the trend is weaker than its own middle value of the last 500 trend days",
    "losing": "following the trend has lost money over the last 120 days",
    "always": "at any time while MINT holds the asset",
}


def conditions(asset, days, p):
    """The five situations a lesson can be about, each known at the close of its day. Only readings MINT already has."""
    on, s = trend(asset, days, p)
    v, r = volatility(p), returns(p)
    follow = np.zeros(len(p))
    follow[1:] = on[:-1] * r[1:]
    strong = np.full(len(p), np.nan)
    known = np.flatnonzero(on & np.isfinite(s))
    strong[known] = median_before(s[known], 500)
    with np.errstate(invalid="ignore"):
        return {"stormy": v > median_before(v, 500), "young": (age(on) > 0) & (age(on) <= 10), "weak": on & (s < strong),
                "losing": np.nan_to_num(mean_last(follow, 120)) < 0, "always": np.ones(len(p), bool)}


def market_state(p):
    """calm / normal / stormy: 20-day-half-life swing against the middle value of the last 500 days, with a dead zone so that it does not flicker."""
    v = volatility(p)
    with np.errstate(invalid="ignore", divide="ignore"):
        q = v / median_before(v, 500)
    out, s = [], "normal"
    for x in q:
        if np.isfinite(x):
            if x > 1.4: s = "stormy"
            elif x < .6: s = "calm"
            elif .75 < x < 1.25: s = "normal"
        out.append(s)
    return out
