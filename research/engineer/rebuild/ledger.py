"""Second-person ledger of the MINT candidates, written from the written rules only (see PLAN.md).
Every place of money and every income/cost line is booked apart; nothing is netted silently."""
import os, numpy as np, pandas as pd
from numba import njit
CUT = pd.Timestamp('2025-07-01')
R = '/home/user/mint/research/'
PLACES = ['bills', 'exch_dollars', 'exch_coins', 'fund_coins', 'gold', 'crash_dollars', 'reserve']
LINES = ['Bitcoin price', 'gold price', 'funding', 'T-bill interest', 'crash orders', 'reserve', 'trading fee Bitcoin',
         'slippage Bitcoin', 'gold trading', 'coin fund fee', 'gold fund fee', 'interest owed', 'pair upkeep', 'shock losses']
NP, NL = len(PLACES), len(LINES)


# ---------------------------------------------------------------- data
def load():
    def hourly(f):
        x = pd.read_csv(f, parse_dates=['open_time'], index_col=0); x = x[x.index < CUT]; assert x.index.max() < CUT; return x
    cb, bi = hourly('/tmp/ext/coinbase_btcusd_1h.csv'), hourly('/tmp/ext/binance_btcusdt_1h.csv')
    return cb, bi


def world(source='splice', gold_signal='raw'):
    cb, bi = load()
    x = pd.concat([cb[cb.index < bi.index[0]], bi]) if source == 'splice' else cb
    idx = pd.date_range('2015-07-20', '2025-06-30 23:00', freq='h')
    x = x[~x.index.duplicated()].reindex(idx)
    close = x.close.ffill()
    low = x.low.where(x.low > .5 * close).fillna(close).clip(upper=close)
    # mark t = value at the END of the candle opened at t-1h
    W = dict(t=idx + pd.Timedelta('1h'), P=close.values, L=low.values)
    W['P'] = np.r_[close.iloc[0], close.values]; W['L'] = np.r_[close.iloc[0], low.values]
    W['t'] = pd.date_range('2015-07-20', '2025-07-01', freq='h')
    g = pd.read_csv('/tmp/e8/raw/y_GLD.csv', parse_dates=['date'], index_col=0).close; g = g[g.index < CUT]
    W['gold'] = g
    yy = pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet', columns=['date', 'm', 'l']); yy = yy[(yy.m == 'GLD')].set_index('date').l
    W['glow'] = yy[yy.index < CUT].reindex(g.index).fillna(g)
    r = pd.read_csv('/tmp/ext/dtb3.csv', parse_dates=['date'], index_col=0).DTB3; r = r[r.index < CUT].dropna()
    days = pd.date_range('2015-07-20', '2025-07-01', freq='D')
    W['days'] = days
    W['rate'] = r.reindex(pd.date_range(r.index[0], days[-1])).ffill().shift(1).reindex(days).values / 100  # last rate dated BEFORE the day
    d = pd.read_csv(R + 'grand3/portfolio/out/daily.csv', parse_dates=['date'], index_col=0); d = d[d.index < CUT]
    assert not d.index.duplicated().any()
    W['crash'] = d['crash orders cautious'].reindex(days).fillna(0).values      # share of the ACCOUNT per .10 of dollars, on day d
    W['reserve'] = d['fund reserve cautious'].reindex(days).fillna(0).values    # return on own money, day d
    m = pd.read_csv(R + 'round4/fulltrend/out/crash_days.csv', parse_dates=['day'], index_col=0).worst_mark
    assert m.index.max() < CUT and not m.index.duplicated().any()
    W['mark'] = m.reindex(days).fillna(0).values / 100
    f = pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv', parse_dates=['time'], index_col=0).last_funding_rate; f = f[f.index < CUT]
    W['realfund'] = f.groupby(f.index.round('h')).sum().reindex(W['t']).fillna(0).values
    W['gold_signal'] = gold_signal
    return W


# ---------------------------------------------------------------- books
@njit(cache=True)
def ewvol(p):
    n = len(p); o = np.full(n, np.nan); L = .5 ** (1 / 20); v = -1.
    for i in range(1, n):
        r = p[i] / p[i - 1] - 1
        v = r * r if v < 0 else L * v + (1 - L) * r * r
        o[i] = np.sqrt(v)
    return o


@njit(cache=True)
def book(p, sig, vol, target, ann, half2, event, late, fillp, can, band, brake):
    """One book. sig 0/1, vol daily, half2 0/1 = 200-day halving in force. late=1: filled at the next step.
    fillp: price for the profit index; can: 0/1 trading allowed at this step.
    Returns size held AFTER step i, wish, brake flag, pending size."""
    n = len(p); held = np.zeros(n); wish = np.zeros(n); br = np.zeros(n); pend = np.full(n, -1.)
    s = 0.; idx = 1.; pk = 1.; next_ = -1.; pb = 0.; ph = 0.
    for i in range(n):
        if i > 0: idx *= 1 + s * (fillp[i] / fillp[i - 1] - 1)
        pk = max(pk, idx)
        if late and next_ >= 0: s = next_; next_ = -1.
        b = 1. if (idx < .85 * pk and brake) else 0.
        w = 0.
        if vol[i] > 0 or np.isnan(vol[i]):
            if not np.isnan(vol[i]):
                w = sig[i] * min(target / (vol[i] * np.sqrt(ann)), 1.)
        w *= (.5 if b else 1.) * (.5 if half2[i] else 1.)
        w = min(w, .85)
        go = abs(w - s) > band or (w == 0 and s > 0)
        if half2[i] != ph and w > 0: go = True
        if event and ((s == 0 and w > 0) or (b != pb and w > 0)): go = True
        if can[i]:
            if go and w != s:
                if late: next_ = w
                else: s = w
            pb = b; ph = half2[i]
        held[i] = s; wish[i] = w; br[i] = b; pend[i] = next_
    return held, wish, br, pend


def btc_books(P, use200, event, hours=(0, 6, 12, 18), brake=True):
    """P hourly marks starting at a midnight. Returns per-hour w (mean size) and slippage vol, plus the four books."""
    n = len(P); sizes = np.full((4, n), np.nan); vols = np.full((4, n), np.nan); raw = {}
    for k, h in enumerate(hours):
        p = P[h::24]
        sig = np.zeros(len(p)); sig[30:] = p[30:] > p[:-30]
        c = np.cumsum(np.r_[0., p]); half = np.zeros(len(p))
        if use200: half[199:] = p[199:] < (c[200:] - c[:-200]) / 200
        v = ewvol(p)
        s, w, b, _ = book(p, sig, v, .40, 365., half, event, False, p, np.ones(len(p)), .20, brake)
        sizes[k, h::24] = s; vols[k, h::24] = v; raw[h] = dict(p=p, size=s, wish=w, brake=b, half=half, sig=sig, vol=v)
    s = pd.DataFrame(sizes.T).ffill().fillna(0).values.mean(1)
    v = pd.DataFrame(vols.T).bfill(axis=1).iloc[:, 0].ffill().fillna(0).values  # vol of the deciding book
    return s, v, raw


def gold_book(g, event, adj=None):
    """g closes by session. Averages over calendar days, filled forward. Size after the fill at that close, and the pending one."""
    c = g.reindex(pd.date_range(g.index[0], g.index[-1])).ffill()
    sig = (c.rolling(50).mean() > c.rolling(200).mean()).reindex(g.index).values.astype(float)
    v = ewvol(g.values)
    s, w, b, pend = book(g.values, sig, v, .12, 252., np.zeros(len(g)), event, True, g.values, np.ones(len(g)), .20, True)
    return pd.DataFrame(dict(size=s, wish=w, brake=b, pend=pend, sig=sig, vol=v, p=g.values), index=g.index)


def gold_days(W, G, fee_back=.004):
    """Gold on 00:00 marks: day mark D carries the session of D-1."""
    days = W['days']; one = pd.Timedelta('1D')
    raw = W['gold']; yrs = (raw.index - pd.Timestamp('2015-01-01')).days / 365
    adj = raw * np.exp(fee_back * yrs)
    at = lambda s: s.set_axis(s.index + one)
    return dict(gp=at(adj).reindex(pd.date_range(raw.index[0] + one, days[-1])).ffill().reindex(days).values,
                gs=at(G['size']).reindex(pd.date_range(raw.index[0] + one, days[-1])).ffill().reindex(days).values,
                gpend=at(G['pend']).reindex(pd.date_range(raw.index[0] + one, days[-1])).ffill().reindex(days).values,
                gsess=pd.Series(1., raw.index + one).reindex(days).fillna(0).values,
                gvol=at(G['vol']).reindex(pd.date_range(raw.index[0] + one, days[-1])).ffill().reindex(days).values,
                glowr=(W['glow'] / raw.shift(1)).clip(upper=1).reindex(days).fillna(1).values)   # low of day d against the last close held


# ---------------------------------------------------------------- hourly ledger, version 2 form
@njit(cache=True)
def run_v2(P, w, vol, fund, rate, gp, gs, gpend, gsess, crash, i0, i1, h, kshare, hit, cut_k, fail, x0, coin, exch, floor, start):
    """h = size of the trend form (1 or .9); kshare = crash dollars wanted. hit = hour of a shock (or -1), cut_k = share of crash
    dollars lost there, fail = 1 if exchange 1 fails then. Amounts in money. start = money at i0."""
    n = len(P); pl = np.zeros((n, 7)); inc = np.zeros((n, 14)); con = np.zeros(n); flag = np.zeros((n, 4))
    B = start; D = 0.; X = exch * h * start; F = (coin - exch) * h * start; G = 0.; K = kshare * start; Q = -coin * h * start
    B -= X + F + K
    I = np.zeros(14); order = -1; korder = -1; block = 0; redo = 0; single = 0
    pl[i0, :6] = np.array([B, D, X, F, G, K]); con[i0] = Q
    for t in range(i0 + 1, i1 + 1):
        d = t // 24 - (1 if t % 24 == 0 else 0)            # day on which the hour just ended lies
        r = P[t] / P[t - 1] - 1
        # income of the hour
        a = (X + F) * r; I[0] += a + Q * r; D += Q * r
        a = -Q * fund[t]; I[2] += a; D += a
        X *= 1 + r; F *= 1 + r; Q *= 1 + r
        rb = max(rate[d] - .0025, 0.)
        a = B * rb / 8760; I[3] += a; B += a
        if D < 0: a = D * (rate[d] + .05) / 8760; I[11] += a; D += a
        a = F * .0025 / 8760; I[9] -= a; F -= a
        a = G * .001 / 8760; I[10] -= a; G -= a
        if t == hit:
            a = K * cut_k; I[13] -= a; K -= a
            if fail:
                a = .5 * (X + D); I[13] -= a; X *= .5; D *= .5; Q *= .5
                a = K / 3; I[13] -= a; K -= a
                block = 1; redo = 1; order = t + 24; single = 1
        E = B + D + X + F + G + K; s200 = .0003 + .02 * vol[t]
        if t % 24 == 0:
            j = t // 24
            a = G * (gp[j] / gp[j - 1] - 1); I[1] += a; G += a
            a = K * crash[d] / .10; I[4] += a; K += a
            E = B + D + X + F + G + K
            if gsess[j]:
                tg = .5 * gs[j] * h * E
                if gs[j] != gs[j - 1] or abs(tg - G) > .02 * h * E:
                    z = tg - G; c = abs(z) * .0005; G += z; B -= z + c; I[8] -= c
        # arrival of a move (sized now)
        if order == t:
            order = -1; hE = h * E
            if X < floor * hE or X > .312 * hE:
                z = exch * hE - X
                if z > 0: z = min(z, F)
                c = abs(z) * .0015; X += z; F -= z; B -= c; I[6] -= c
                if block and X < exch * hE * .999:            # fund shares did not suffice: T-bill money buys the rest
                    z = exch * hE - X; c = z * .0015; X += z; B -= z + c; I[6] -= c; Q -= z
            if abs(D) > .05 * hE: B += D; D = 0.
            block = 0
        if t % 24 == 0:
            # correction of coins; R1: too many -> fund shares first; too few -> exchange dollars first, rest in funds from T-bills
            hE = h * E; z = coin * hE - (X + F)
            if abs(z) > .0375 * hE and not block:
                if z < 0:
                    f = min(F, -z); e = -z - f
                    F -= f; B += f - f * .0005; X -= e; D += e - e * .001; I[6] -= f * .0005 + e * .001
                else:
                    e = min(max(D, 0.), z); f = z - e
                    X += e; D -= e * 1.001; F += f; B -= f * 1.0005; I[6] -= f * .0005 + e * .001
                Q -= z; c = abs(z) * .0005; D -= c; I[6] -= c; c = abs(z) * .0002; D -= c; I[7] -= c
            # crash dollars
            if kshare > 0:
                j = t // 24; gb = 0.
                if gpend[j] >= 0: gb = max(0., .5 * gpend[j] * h * E - G)
                tk = max(0., min(kshare * E, B + K + min(D, 0.) - .01 * E - gb))
                if K - tk > .01 * E: B += K - tk; K = tk; korder = -1
                elif korder == t:
                    if tk > K: B -= tk - K; K = tk
                    korder = -1
                elif tk - K > .01 * E and korder < 0: korder = t + 24
        # Bitcoin orders
        if t % 6 == 0 or (redo and t > hit):
            if not (single == 1 and redo and t == hit):
                E = B + D + X + F + G + K; want = .5 * w[t] * h * E; off = want - (X + F + Q)
                if w[t] != w[t - 1] or redo or (t % 24 == 0 and abs(off) > .02 * h * E):
                    c = abs(off) * .0005; D -= c; I[6] -= c; c = abs(off) * s200; D -= c; I[7] -= c; Q += off; redo = 0
        if t % 24 == 0 and order < 0:
            hE = h * E
            if X < floor * hE or X > .312 * hE or abs(D) > .05 * hE: order = t + 24
        pl[t, 0] = B; pl[t, 1] = D; pl[t, 2] = X; pl[t, 3] = F; pl[t, 4] = G; pl[t, 5] = K; con[t] = Q
        inc[t] = I
        flag[t, 0] = B < 0; flag[t, 1] = (D + .95 * X) < .01 * abs(Q); flag[t, 2] = X < 0 or F < 0; flag[t, 3] = K < 0
    return pl, inc, con, flag


# ---------------------------------------------------------------- the record (candidate 1)
@njit(cache=True)
def run_rec(P, w, vol, fund, rate, gp, gs, gvol, gsess, i0, i1, hit, fail, start):
    n = len(P); pl = np.zeros((n, 7)); inc = np.zeros((n, 14)); con = np.zeros(n); flag = np.zeros((n, 4)); I = np.zeros(14)
    X = .375 * start; D = .125 * start; B = .5 * start; G = 0.; Q = -X
    pl[i0, :6] = np.array([B, D, X, 0., G, 0.]); con[i0] = Q
    for t in range(i0 + 1, i1 + 1):
        d = t // 24 - (1 if t % 24 == 0 else 0); r = P[t] / P[t - 1] - 1
        I[0] += (X + Q) * r; D += Q * r; a = -Q * fund[t]; I[2] += a; D += a; X *= 1 + r; Q *= 1 + r
        a = B * max(rate[d] - .0025, 0.) / 8760; I[3] += a; B += a
        a = (X + D) * .01 / 8760; I[12] -= a; D -= a
        a = G * .004 / 8760; I[10] -= a; G -= a
        if t == hit and fail: I[13] -= X + D; X = 0.; D = 0.; Q = 0.
        dead = hit >= 0 and t >= hit and fail
        if t % 24 == 0:
            j = t // 24; a = G * (gp[j] / gp[j - 1] - 1); I[1] += a; G += a
            E = B + D + X + G
            if dead: half = 0.
            else: half = .5 * E
            net = X + Q; Gh = E - half
            if gsess[j]:
                z = gs[j] * (.5 * E) - G; c = abs(z) * (.0032 + .02 * gvol[j]); G += z; B -= z + c; I[8] -= c; Gh -= c
            B = Gh - G; X = .75 * half; D = half - X; Q = net - X
        if t % 6 == 0 and not dead:
            E = B + D + X + G; want = .5 * w[t] * E; off = want - (X + Q)
            if w[t] != w[t - 1] or t % 24 == 0:
                c = abs(off) * .0005; D -= c; I[6] -= c; c = abs(off) * (.0003 + .02 * vol[t]); D -= c; I[7] -= c; Q += off
        pl[t, 0] = B; pl[t, 1] = D; pl[t, 2] = X; pl[t, 4] = G; con[t] = Q; inc[t] = I; flag[t, 0] = B < 0
    return pl, inc, con, flag


# ---------------------------------------------------------------- CORE, 16:00 New York
def core_grid(W, P=None):
    P = W['P'] if P is None else P
    s = pd.Series(P, W['t'].tz_localize('UTC'))
    d = W['days'][:-1]
    ny = lambda h: s.reindex((d + pd.Timedelta(hours=h)).tz_localize('America/New_York').tz_convert('UTC')).values
    return d, ny(15), ny(16)


def run_core(W, P=None, gold=None, brake_event=False, hit_day=None, cut_k=0., fail=0, weekends=True, start='2015-10-01', trend=.60, res=.20, kk=.10,
             btc_fee=.0005, slip=.0003, use200=True):
    d, p15, p16 = core_grid(W, P); g = W['gold'] if gold is None else gold
    sess = d.isin(g.index).astype(float)
    sig = np.zeros(len(d)); sig[30:] = p15[30:] > p15[:-30]
    c = np.cumsum(np.r_[0., p15]); half = np.zeros(len(d))
    if use200: half[199:] = p15[199:] < (c[200:] - c[:-200]) / 200
    v = ewvol(p15); s, wi, b, _ = book(p15, sig, v, .40, 365., half, brake_event, False, p16, sess, .20, True)
    GB = gold_book(g, brake_event); gd = GB['size'].reindex(d).ffill().fillna(0).values
    adj = (g * np.exp(.004 * (g.index - pd.Timestamp('2015-01-01')).days / 365)).reindex(pd.date_range(g.index[0], d[-1])).ffill().reindex(d).values
    n = len(d); pl = np.zeros((n, 7)); inc = np.zeros((n, 14)); I = np.zeros(14)
    i0 = d.get_loc(pd.Timestamp(start)); B = 1 - res - kk; F = G = 0.; K = kk; Rv = res
    pl[i0] = [B, 0, 0, F, G, K, Rv]; oldw = 0.; oldg = 0.
    for i in range(i0 + 1, n):
        a = F * (p16[i] / p16[i - 1] - 1); I[0] += a; F += a
        a = G * (adj[i] / adj[i - 1] - 1); I[1] += a; G += a
        a = B * max(W['rate'][i] - .0025, 0) / 365; I[3] += a; B += a
        a = K * W['crash'][i] / .10; I[4] += a; K += a
        a = Rv * W['reserve'][i]; I[5] += a; Rv += a
        a = F * .0025 / 365; F -= a; I[9] -= a
        a = G * .001 / 365; G -= a; I[10] -= a
        if hit_day is not None and i == hit_day:
            a = K * cut_k; K -= a; I[13] -= a
            if fail: a = K / 3; K -= a; I[13] -= a
        E = B + F + G + K + Rv
        B += K - kk * E + Rv - res * E; K = kk * E; Rv = res * E
        if sess[i]:
            z = .5 * s[i] * trend * E - F
            if s[i] != oldw or abs(z) > .02 * trend * E:
                fe = abs(z) * btc_fee; sl = abs(z) * (slip + .02 * v[i]); F += z; B -= z + fe + sl; I[6] -= fe; I[7] -= sl
            z = .5 * gd[i] * trend * E - G
            if gd[i] != oldg or abs(z) > .02 * trend * E: c_ = abs(z) * .0005; G += z; B -= z + c_; I[8] -= c_
            oldw = s[i]; oldg = gd[i]
        pl[i] = [B, 0, 0, F, G, K, Rv]; inc[i] = I
    return d, pl, inc, dict(size=s, brake=b, half=half, gold=gd, p16=p16)


# ---------------------------------------------------------------- candidates and measures
CAND = {1: ('Best MINT original', 0, 0, 0), 2: ('Refined MINT', 1., 0., 0), 4: ('Refined GROWTH', .9, .1, 0),
        5: ('Full trend + crash orders', 1., .1, 0), 6: ('Full trend, corrected brake', 1., .1, 1)}


def simulate(W, c, P=None, gold=None, real=False, hit=-1, cut_k=0., fail=0, i0=None, i1=None, coin=.375, exch=.24, floor=.20, start=1., fundrate=.03):
    P = W['P'] if P is None else P; W2 = W if gold is None else dict(W, gold=gold)
    name, h, k, ev = CAND[c]
    w, vol, raw = btc_books(P, c in (4, 5, 6), bool(ev))
    GB = gold_book(W2['gold'], bool(ev)); g = gold_days(W2, GB)
    i0 = list(W['days']).index(pd.Timestamp('2015-10-01')) * 24 if i0 is None else i0; i1 = len(P) - 1 if i1 is None else i1
    fund = W['realfund'] if real else np.full(len(P), fundrate / 8760)
    if c == 1: pl, inc, con, fl = run_rec(P, w, vol, fund, W['rate'], g['gp'], g['gs'], g['gvol'], g['gsess'], i0, i1, hit, fail, start)
    else: pl, inc, con, fl = run_v2(P, w, vol, fund, W['rate'], g['gp'], g['gs'], g['gpend'], g['gsess'], W['crash'], i0, i1, h, k, hit, cut_k, fail, 0, coin, exch, floor, start)
    return dict(pl=pl, inc=inc, con=con, flag=fl, E=pl.sum(1), w=w, books=raw, gold=GB, g=g, i0=i0, i1=i1, name=name)


def fall(E): return 100 * (1 - (E / np.maximum.accumulate(E)).min())


def measure(W, S, a='2020-01-01', b='2025-06-27'):
    t = W['t']; ia, ib = t.get_loc(pd.Timestamp(a)), t.get_loc(pd.Timestamp(b)); E = S['E'][ia:ib + 1]
    day = E[::24]; yrs = (len(day) - 1) / 365.25
    # inside the day
    h = np.arange(ia + 1, ib + 1); d = (h - 1) // 24; pl = S['pl'][h - 1]
    low = S['E'][h - 1] + (pl[:, 2] + pl[:, 3] + S['con'][h - 1]) * (W['L'][h] / W['P'][h - 1] - 1) + pl[:, 4] * (S['g']['glowr'][d] - 1) \
        + pl[:, 5] / .10 * W['mark'][d]
    pk = np.maximum.accumulate(S['E'][ia:ib + 1])[:-1]
    return dict(ret=100 * ((day[-1] / day[0]) ** (1 / yrs) - 1), fall=fall(day), inside=100 * (1 - (np.minimum(low, S['E'][h]) / pk).min()))
