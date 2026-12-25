#!/usr/bin/env python3
"""REFINED MINT, GROWTH, CORE: replay of REFINED_SPEC.md on past prices. It cannot trade: no network, no keys, no orders, no log.
Written from the specification alone (plain loops; it imports neither dd.py nor costlib nor safelib).
Usage: proto.py [folder with hourly prices, default /tmp/ext] [output.json]      GROWTH and CORE need the side incomes, read as given daily series."""
import sys, os, json, math, numpy as np, pandas as pd
X = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ext"; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../guard"); from priceguard import Guard
T = pd.Timestamp; CUT = T("2025-07-01"); H = pd.Timedelta("1h"); L = .5 ** (1 / 20)
P = dict(pair=.75, coins_ex=.16, ex_tol=.30, trigger=.05, zone=.02, pair_band=.0375, fee_perp=.0005, slip=.0003, slip_vol=.02, both=.0002, fee_coin=.0005, coin_fund=.0025, gold_side=.0005, gold_fund=.001, idle_cut=.0025, minus=.05, borrow=.015, hair=.95, mm=.01)

# ---------------------------------------------------------------- prices, all cut on load
def csv(f, c): d = pd.read_csv(f, index_col=0, parse_dates=True); d = d[d.index < CUT]; assert d.index.max() < CUT; return d[c].astype(float)
def load():
    cb, bn = (pd.read_csv(f"{X}/{n}", index_col=0, parse_dates=True) for n in ("coinbase_btcusd_1h.csv", "binance_btcusdt_1h.csv")); cb, bn = cb[cb.index < CUT], bn[bn.index < CUT]; h = pd.concat([cb[cb.index < bn.index[0]], bn]).astype(float); h.index += H
    g = pd.date_range("2015-07-21", CUT, freq="h"); c = h.close.reindex(h.index.union(g)).ffill().reindex(g); hi = h.high.reindex(g).fillna(c); f = csv(f"{X}/binance_btcusdt_funding.csv", "last_funding_rate"); f = f.groupby(f.index.normalize()).sum() * 365
    return c.values, np.maximum(hi.values, c.values), g, csv(f"{X}/gold_gcf_daily.csv", "close"), csv(f"{X}/dtb3.csv", "DTB3") / 100, f
def ewsd(p):
    v = math.nan; o = [math.nan]
    for a, b in zip(p, p[1:]): r = (b / a - 1) ** 2; v = r if v != v else L * v + (1 - L) * r; o.append(math.sqrt(v))
    return o
def book(p, on, vol, target, ppy, below=None):
    """rules A3 to A6 (and B1): size after each decision"""
    h = 0.; ix = pk = 1.; o = []; was = False
    for i in range(len(p)):
        if i: ix *= 1 + h * (p[i] / p[i - 1] - 1); pk = max(pk, ix)
        lo = bool(below[i]) if below is not None else False; w = 0.
        if on[i] and vol[i] == vol[i]: w = min(min(target / (vol[i] * math.sqrt(ppy)), 1) * (.5 if ix < .85 * pk else 1) * (.5 if lo else 1), .85)
        if abs(w - h) > .20 or (w == 0 and h > 0) or (lo != was and w != h): h = w
        was = lo; o.append(h)
    return o
def btc(c, long200=False):
    """four books, one per decision hour, on the 6-hour marks; returns average size and each mark's volatility"""
    q = c[::6]; n = len(q) - 1; W = np.zeros((4, n)); V = np.full(n, .04)
    for k in range(4):
        p = q[k:n:4]; v = ewsd(p); on = [i >= 30 and p[i] > p[i - 30] for i in range(len(p))]; m = pd.Series(p).rolling(200).mean().values; w = book(p, on, v, .40, 365, (p < m) if long200 else None)
        for i, x in enumerate(w): W[k, k + 4 * i:k + 4 * i + 4] = x
        V[k::4] = [x if x == x else .04 for x in v]
    return W.mean(0), V
def gold(g, days):
    cal = g.reindex(pd.date_range(g.index[0], days[-1])).ffill(); s = (cal.rolling(50).mean() > cal.rolling(200).mean()).reindex(g.index); v = ewsd(g.values); i = g.index.searchsorted(days[0]); w = book(list(g.values[i:]), list(s.values[i:]), v[i:], .12, 252)
    return pd.Series([0.] + w[:-1], g.index[i:]).reindex(days).ffill().fillna(0.).values       # decided at one session, held from the next one's close

# ---------------------------------------------------------------- the account of section C
def account(c, hi, wb, vol, wg, g, days, bill, fund, crash=None, check_hour=0):
    p = P; E = 1.; S = Q = U = K = G = 0.; pw = pg = -1.; R = []; closed = 0; ex = []; moves = 0; px = g.reindex(days).ffill().values; ses = days.isin(g.index); tol = lambda a, b: abs(a - b)
    for d in range(len(days)):
        E0 = E; ir = max(bill[d] - p["idle_cut"], 0.) / 365
        for s in range(4):
            i = 4 * d + s; j = 6 * i; want = .5 * wb[i] * E; dx = 0.
            if wb[i] != pw or (s == 0 and tol(S + Q, want) > p["zone"] * E): dx = want - S - Q
            ds = .5 * p["pair"] * E - S if i == 0 or tol(S, .5 * p["pair"] * E) > p["pair_band"] * E else 0.
            dq = dx - ds; two = min(abs(ds), abs(dq)) if ds * dq < 0 else 0.
            E -= abs(dx) * (p["slip"] + p["slip_vol"] * vol[i]) + abs(dq) * p["fee_perp"] + abs(ds) * p["fee_coin"] + two * p["both"]; S += ds; Q += dq; pw = wb[i]
            if i == 0: K = min(p["coins_ex"] * E, S)
            elif ds: y = max(ds, -K); K += y; U -= y                                        # C4: corrections of the pair are settled at the exchange
            if K > S or (ds and K < (1 - p["ex_tol"]) * min(p["coins_ex"] * E, S)): K = min(p["coins_ex"] * E, S)
            for h in range(6):
                if (j + h) % 24 == check_hour:                                              # C5: the daily check
                    if abs(U) > p["trigger"] * E: U = 0.; moves += 1
                    if tol(K, min(p["coins_ex"] * E, S)) > p["ex_tol"] * min(p["coins_ex"] * E, S): K = min(p["coins_ex"] * E, S); moves += 1
                a, b = c[j + h], c[j + h + 1]; q = hi[j + h + 1] / a
                if Q < 0 and U + K * q * p["hair"] + Q * (q - 1) < p["mm"] * -Q * q: closed += 1
                r = b / a - 1; f = -Q * fund[d] / 8760 - max(-U, 0.) * p["minus"] / 8760; idle = E - S - G - U
                E += (S + Q) * r + f + idle * (ir if idle > 0 else ir + p["borrow"] / 365) / 24 - S * p["coin_fund"] / 8760 - G * p["gold_fund"] / 8760; U += Q * r + f; S *= 1 + r; Q *= 1 + r; K = min(K * (1 + r), S)
        x = G * (px[d] / px[d - 1] - 1) if d else 0.; G += x; E += x + (crash[d] * E0 if crash is not None else 0.)
        t = .5 * wg[d] * E
        if wg[d] != pg or (ses[d] and tol(G, t) > p["zone"] * E): E -= abs(t - G) * p["gold_side"]; G = t
        pg = wg[d]; R.append(E / E0 - 1); ex.append((K + max(U, 0.)) / E)
    return pd.Series(R, days), dict(forced=closed, at_exchanges=100 * float(np.mean(ex)), moves_a_year=moves / len(days) * 365)

# ---------------------------------------------------------------- CORE: section E
def core(days, bill, side):
    u = pd.read_csv(f"{X}/coinbase_btcusd_1h.csv", index_col=0, parse_dates=True).close; u.index += H; u = u[u.index <= CUT]                    # a dollar market, because the fund is priced in dollars
    ny = pd.DatetimeIndex(days).tz_localize("America/New_York"); at = lambda h: u.reindex((ny + pd.Timedelta(hours=h)).tz_convert("UTC").tz_localize(None), method="ffill").values
    f = pd.read_csv("/tmp/e8/raw/b1/GLD.csv", parse_dates=["date"]).set_index("date").close; f = f[f.index < CUT]; ses = days.isin(f.index); s, p = at(15), at(16); v = ewsd(s); vp = [x if x == x else .04 for x in ewsd(p)]; m = pd.Series(s).rolling(200).mean().values; h = 0.; ix = pk = 1.; W = []; was = False
    for i in range(len(days)):
        if i: ix *= 1 + h * (p[i] / p[i - 1] - 1); pk = max(pk, ix)
        if ses[i] and i >= 30:
            lo = s[i] < m[i]; w = min(min(1, .4 / (v[i] * 365 ** .5)) * (.5 if lo else 1) * (.5 if ix < .85 * pk else 1), .85) if s[i] > s[i - 30] else 0.
            if (w == 0 and h > 0) or abs(w - h) > .2 or (lo != was and w != h): h = w
            was = lo
        W.append(h)
    cal = f.reindex(pd.date_range(f.index[0], days[-1])).ffill(); on = (cal.rolling(50).mean() > cal.rolling(200).mean()).reindex(f.index); k = f.index.searchsorted(T("2015-07-21")); wg = book(list(f.values[k:]), list(on.values[k:]), ewsd(f.values)[k:], .12, 252); wg = pd.Series([0.] + wg[:-1], f.index[k:]).reindex(days).ffill().fillna(0).values; gp = f.reindex(days, method="ffill").values
    E = 1.; S = G = 0.; R = []
    for i in range(len(days)):
        E0 = E; rb = p[i] / p[i - 1] - 1 if i else 0.; rg = gp[i] / gp[i - 1] - 1 if i else 0.; ib, ig = .5 * E - S, .5 * E - G; a, b = S * rb, G * rg; fee = S * .0025 / 365 - G * .003 / 365; S += a; G += b      # the fund's own .40% is in its price; .30 back = a .10% fund
        E += a + b - fee + ib * side.reserve.get(days[i], 0.) + ig * max(bill[i - 1] / 365 - .0025 / 365 if i else 0., 0.)
        t = .5 * W[i] * E; u = .5 * wg[i] * E
        if i == 0 or W[i] != W[i - 1] or abs(S - t) > .02 * E: E -= abs(t - S) * (.0005 + .02 * vp[i]); S = t
        if i == 0 or wg[i] != wg[i - 1] or abs(G - u) > .02 * E: E -= abs(u - G) * .0005; G = u
        R.append(E / E0 - 1)
    return pd.Series(R, days)
def stat(r, a="2020-01-01", b="2025-06-26"): x = r[a:b].values; e = np.cumprod(1 + x); return dict(ret=100 * (e[-1] ** (365 / len(x)) - 1), fall=100 * float((1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max()))
def guarded(c, grid):
    """the same prices through the guard, from the day all three sources exist"""
    q = pd.DataFrame({n: pd.read_csv(f"{X}/{f}", index_col=0, parse_dates=True).close for n, f in (("a", "coinbase_btcusd_1h.csv"), ("b", "binance_btcusdt_1h.csv"))}); q.index += H; q["c"] = pd.read_parquet("/tmp/e8/raw/refine_safe/deribit_perp_1h.parquet").c.reindex(q.index); m = grid[::6]; q = q[q.index <= CUT].reindex(m); o = c.copy(); g = Guard(); holds = 0
    for j, t in enumerate(m):
        if t < T("2018-08-15"): continue
        r = g.update(t, {k: (None if v != v else float(v)) for k, v in q.loc[t].items()}); holds += not r.ok; o[6 * j] = r.price
    return o, holds
if __name__ == "__main__":
    c, hi, grid, g, tb, f = load(); days = grid[:-1:24]; bill = tb.reindex(pd.date_range(tb.index[0], days[-1])).ffill().reindex(days).values; three = np.full(len(days), .03); real = f.reindex(days).fillna(.03).values; wg = gold(g, days); w, v = btc(c); w2, v2 = btc(c, True); O = {}
    for n, z in (("3%", three), ("real funding", real)):
        r, i = account(c, hi, w, v, wg, g, days, bill, z); O[f"MINT refined, {n}"] = dict(since2020=stat(r), since2022=stat(r, "2022-01-01"), since2015=stat(r, "2015-10-01", "2025-06-30")) | i
        if n == "3%": MINT = r
        r2, i2 = account(c, hi, w2, v2, wg, g, days, bill, z); O[f"MINT + 200-day refined, {n}"] = dict(since2020=stat(r2), since2015=stat(r2, "2015-10-01", "2025-06-30")) | i2
        if n == "3%": M200 = r2
    c2, holds = guarded(c, grid); wq, vq = btc(c2); r3, _ = account(c, hi, wq, vq, wg, g, days, bill, three); O["MINT refined, decided on the guarded price"] = dict(since2020=stat(r3), holds=int(holds))
    F = HERE + "/../../../grand3/portfolio/out/daily.csv"
    if os.path.exists(F):
        s = pd.read_csv(F, index_col=0, parse_dates=True); s = s[s.index < CUT]; side = pd.DataFrame(dict(crash=s["crash orders cautious"], reserve=s["fund reserve cautious"], cat=s["SHRIX cautious"]))
        O["GROWTH refined"] = stat((.9 * M200 + side.crash)["2020":]); cd = pd.date_range("2017-12-12", "2025-06-30"); bl = tb.reindex(pd.date_range(tb.index[0], cd[-1])).ffill().reindex(cd).values; CO = (.6 * core(cd, bl, side) + .2 * side.reserve + .1 * side.cat + side.crash)["2020":]; O["CORE refined"] = stat(CO)
        K = f"{HERE}/candidates_safe_daily.csv"
        if os.path.exists(K):
            k = pd.read_csv(K, index_col=0, parse_dates=True); cmp = {"MINT refined (two funds)": MINT, "MINT + 200-day refined": M200, "GROWTH refined": .9 * M200 + side.crash, "CORE refined": CO}
            O["against candidates_safe_daily.csv: ledger figure, gap in points a year, largest gap on one day"] = {n: [stat(k[n]), 36500 * float((x - k[n])["2020":"2025-06-26"].mean()), 100 * float((x - k[n])["2020":"2025-06-26"].abs().max())] for n, x in cmp.items()}
    D = json.dumps(O, indent=1, default=float); print(D)
    if len(sys.argv) > 2: open(sys.argv[2], "w").write(D)
