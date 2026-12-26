"""The forecasts MINT can make today for each capability, beside a simple baseline. Used for the past and for new days alike.

Every forecast is made at the close of day t from closes up to t. What it is about starts at the NEXT close, t + 1, so
the answer cannot be known, or half known, when the forecast is written down. An outcome teaches later forecasts only
after its window is over.

MINT row      = the reading MINT already has (trend on or off, trend strength, its 20-day swing).
baseline row  = the plain past frequency or average, or for sizes the 365-day swing. No reading of the present at all.
"""
import numpy as np
import core as C

H_DIR, H_RISK = 5, 10
FALL = {"btc": .10, "gold": .04}
PRIOR = 20                                  # past cases of the plain frequency mixed into every group: pulls small groups to the average
Q = (.5, .8, .95)
MIN_WINDOWS, MIN_TRADES = 100, 20           # separate past cases before MINT says anything at all


def allowed(teach, t, end):
    """May the outcome of a decision at row t, known at row end, teach later forecasts? teach = (last row before the locked months, first new row) or None."""
    t, end = np.asarray(t), np.asarray(end)
    return np.ones(len(t), bool) if teach is None else (end <= teach[0]) | (t >= teach[1])


def trades(asset, days, p):
    """Every trend trade: seen at close t, bought at t + 1, sold one close after the trend goes off. Net of costs, weight one."""
    on, _ = C.trend(asset, days, p)
    s, v, out, i = C.SPEC[asset], C.volatility(p), [], 1
    while i < len(p):
        if on[i] and not on[i - 1]:
            j = i
            while j < len(p) and on[j]: j += 1
            if j + 1 < len(p):
                c = 2 * (s["fee"] + s["slip"]) + .02 * (v[i] + v[j])
                out.append(dict(seen=i, start=i + 1, end=j + 1, net=p[j + 1] / p[i + 1] - 1 - c, vol=v[i]))
            else:
                out.append(dict(seen=i, start=i + 1, end=None, net=None, vol=v[i]))
            i = j
        else:
            i += 1
    return out


def grouped(y, group, end, t_all, weight, base_only=False):
    """Expanding frequency (or mean) of y in the forecast's own group, pulled to the overall one. weight = cases one row is worth."""
    n = len(y)
    p, b, seen = np.full(n, np.nan), np.full(n, np.nan), np.zeros(n)
    order = np.argsort(end, kind="stable")
    tot = [0., 0.]
    g = {}
    k = 0
    for i in range(n):                                    # rows are in order of decision
        while k < n and end[order[k]] <= t_all[i]:
            j = order[k]
            if np.isfinite(y[j]):
                w = weight[j]
                tot[0] += w; tot[1] += w * y[j]
                a = g.setdefault(group[j], [0., 0.]); a[0] += w; a[1] += w * y[j]
            k += 1
        seen[i] = tot[0]
        if tot[0] > 0:
            b[i] = tot[1] / tot[0]
            a = g.get(group[i], [0., 0.])
            p[i] = (a[1] + PRIOR * b[i]) / (a[0] + PRIOR)
    return p, b, seen


def windows(p, h):
    """For a decision at t: return from close t+1 to close t+1+h and worst close on the way. nan when not over."""
    n = len(p)
    r, low = np.full(n, np.nan), np.full(n, np.nan)
    for t in range(n - 1 - h):
        q = p[t + 1:t + 2 + h] / p[t + 1] - 1
        r[t], low[t] = q[-1], q.min()
    return r, low


def direction(asset, days, p, teach):
    """1. Is the price higher 5 days on?"""
    on, _ = C.trend(asset, days, p)
    r, _ = windows(p, H_DIR)
    y = np.where(np.isfinite(r), r > 0, np.nan)
    t = np.arange(len(p))
    ok = allowed(teach, t, t + 1 + H_DIR)
    m, b, n = grouped(np.where(ok, y, np.nan), on.astype(int), t + 1 + H_DIR, t, np.full(len(p), 1 / H_DIR))
    return dict(t=t, y=y, mint=m, base=b, seen=n, value=r, on=on, need=MIN_WINDOWS, sep=H_DIR, ok=ok)


def magnitude(asset, days, p, teach, min_past=300):
    """2. How large is the move over 5 days? Middle, 80% and 95% size, from past sizes in units of the swing known then."""
    r, _ = windows(p, H_DIR)
    a, n = np.abs(r), len(p)
    v = C.volatility(p)
    ok = allowed(teach, np.arange(n), np.arange(n) + 1 + H_DIR)
    x = C.returns(p)
    slow = np.sqrt(np.maximum(C.mean_last(x * x, 365), 1e-12))
    out = {}
    for name, s in (("mint", v), ("base", slow)):
        z = np.where(ok, a / s, np.nan)
        q = np.full((n, len(Q)), np.nan)
        for t in range(n):
            if t % 5 and t < n - 1:
                continue                                  # past sizes change slowly: the table is renewed every 5th day and on the last
            z0 = z[:max(0, t - H_DIR)]
            z0 = z0[np.isfinite(z0)]
            if len(z0) >= min_past:
                q[t] = np.quantile(z0, Q)
        for t in range(1, n):
            if not np.isfinite(q[t, 0]): q[t] = q[t - 1]
        out[name] = q * s[:, None]
    return dict(t=np.arange(n), y=a, sep=H_DIR, **out)


def pinball(y, q):
    d = y[:, None] - q
    return np.mean(np.maximum(np.array(Q) * d, (np.array(Q) - 1) * d), axis=1)


def continuation(asset, days, p, teach):
    """3. The trend is on: is waiting for the rule's own exit better than leaving at the next close?"""
    _, s = C.trend(asset, days, p)
    T = trades(asset, days, p)
    v, sp = C.volatility(p), C.SPEC[asset]
    med = np.full(len(p), np.nan)
    on, _ = C.trend(asset, days, p)
    known = np.flatnonzero(on & np.isfinite(s))
    med[known] = C.median_before(s[known], 500)
    R = []
    for k, x in enumerate(T):
        last = (x["end"] - 1) if x["end"] else len(p)
        for t in range(x["seen"], last):
            y = np.nan if x["end"] is None else float(p[x["end"]] / p[min(t + 1, len(p) - 1)] - 1 > 0)
            R.append((t, y, x["end"] if x["end"] else 10 ** 9, int(np.nan_to_num(s[t]) > np.nan_to_num(med[t])), k, 1 / (last - x["seen"])))
    t, y, end, g, k, w = (np.array(z) for z in zip(*R))
    ok = allowed(teach, t, end)
    m, b, n = grouped(np.where(ok, y.astype(float), np.nan), g, end, t, w)      # one trade counts as one case, however long
    return dict(t=t, y=y.astype(float), mint=m, base=b, seen=n, trade=k, need=MIN_TRADES, sep=None, ok=ok)


def entries(asset, days, p, teach):
    """4 and 5. A trend has just switched on: will this trade lose after costs, and what will it earn per unit of swing?"""
    T = trades(asset, days, p)
    med = C.median_before(C.volatility(p), 500)
    t = np.array([x["seen"] for x in T])
    end = np.array([x["end"] or 10 ** 9 for x in T])
    net = np.array([np.nan if x["net"] is None else x["net"] for x in T], float)
    vol = np.array([x["vol"] for x in T])
    g = (vol > np.nan_to_num(med[t], nan=1e9)).astype(int)
    one = np.ones(len(T))
    lose = np.where(np.isfinite(net), net <= 0, np.nan)
    ok = allowed(teach, t, end)
    m, b, n = grouped(np.where(ok, lose, np.nan), g, end, t, one)
    m2, b2, _ = grouped(np.where(ok, net / vol, np.nan), g, end, t, one)
    k = np.arange(len(T))
    return (dict(t=t, y=lose, mint=m, base=b, seen=n, trade=k, need=MIN_TRADES, sep=None, net=net, ok=ok),
            dict(t=t, y=net / vol, mint=m2, base=b2, seen=n, trade=k, need=MIN_TRADES, sep=None, net=net, ok=ok))


def risk(asset, days, p, teach):
    """6. Will the price stand 10% (gold 4%) lower at some close of the next 10 days?"""
    _, low = windows(p, H_RISK)
    v, n = C.volatility(p), len(p)
    y = np.where(np.isfinite(low), low <= -FALL[asset], np.nan)
    good = allowed(teach, np.arange(n), np.arange(n) + 1 + H_RISK)
    z, y0 = np.where(good, low / v, np.nan), np.where(good, y, np.nan)
    m, b, seen = (np.full(n, np.nan) for _ in range(3))
    for t in range(n):
        u = z[:max(0, t - H_RISK)]
        ok = np.isfinite(u)
        if ok.sum() >= 100 and np.isfinite(v[t]):
            k = ok.sum() / H_RISK
            b[t] = np.nanmean(y0[:t - H_RISK])
            m[t] = (np.mean(u[ok] <= -FALL[asset] / v[t]) * k + PRIOR * b[t]) / (k + PRIOR)
            seen[t] = k
    return dict(t=np.arange(n), y=y, mint=m, base=b, seen=seen, need=MIN_WINDOWS, sep=H_RISK, ok=good)


def silence(F):
    """8. Speak only when the forecast has beaten the plain frequency so far by more than chance; otherwise 'no reliable prediction'.

    The running gain is the squared-error gain on cases already finished; days that share a window count as one case.
    """
    y, m, b = (np.asarray(F[k], float) for k in ("y", "mint", "base"))
    gain = np.where(F["ok"], (y - b) ** 2 - (y - m) ** 2, np.nan)
    speak = np.zeros(len(y), bool)
    if F["sep"]:                                          # one row a day
        ok = np.isfinite(gain)
        g = np.where(ok, gain, 0)
        c, c2, n = np.cumsum(g), np.cumsum(g * g), np.cumsum(ok)
        for i in range(F["sep"] + 1, len(y)):
            j = i - 1 - F["sep"]
            if n[j] < 2: continue
            mu = c[j] / n[j]
            sd = np.sqrt(max(c2[j] / n[j] - mu * mu, 1e-18))
            speak[i] = F["seen"][i] >= F["need"] and mu > 1.645 * sd / np.sqrt(n[j] / F["sep"])
        return speak
    done, tr, now = [], F["trade"].astype(int), False     # one or more rows a trade: a trade counts once, when it is over
    for i in range(len(y)):
        if i and tr[i] != tr[i - 1]:
            x = gain[tr == tr[i - 1]]
            if np.isfinite(x).any(): done.append(np.nanmean(x))
            now = len(done) >= 10 and np.mean(done) > 1.645 * (np.std(done, ddof=1) / np.sqrt(len(done)) + 1e-18)
        speak[i] = now and F["seen"][i] >= F["need"]
    return speak


def all_of(asset, days, p, teach=None):
    """teach: see allowed(). The locked months are left out this way."""
    fb, ep = entries(asset, days, p, teach)
    return dict(direction=direction(asset, days, p, teach), magnitude=magnitude(asset, days, p, teach), continuation=continuation(asset, days, p, teach),
                false_start=fb, expected_profit=ep, risk=risk(asset, days, p, teach))
