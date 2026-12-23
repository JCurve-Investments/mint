"""SCALE-2 (PREREG_SCALE2.md). Needs ENGINE_ROOT and TRY=3. usage: scale2.py <raw folder from fetch_iv.py> <dir with Binance hourly zips> [check]"""
import json, math, os, sys
import numpy as np, pandas as pd
from scipy.stats import norm
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "split"))
import split1 as P1
V, F, HOURS, ann = P1.V, P1.F, P1.HOURS, P1.ann; A, B = pd.Timestamp("2020-06-01"), pd.Timestamp("2025-06-30"); base = V.signal


def iv1(price, S, K, T, cp):
    lo, hi = 1e-3, 8.0; f = lambda s: (lambda a: cp * (S * norm.cdf(cp * a) - K * norm.cdf(cp * (a - s * T ** .5))))((math.log(S / K) + s * s * T / 2) / (s * T ** .5))
    if not f(lo) < price < f(hi): return np.nan
    for _ in range(50):
        m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) < price else (lo, m)
    return (lo + hi) / 2


def implied(raw):
    """Implied volatility (yearly) known at 00:00 UTC of each day."""
    S = pd.read_csv(f"{raw}/btc_hourly.csv", index_col=0, parse_dates=True).iloc[:, 0]; R = {}
    for l in open(f"{raw}/iv_raw.jsonl"):
        d, n, x = json.loads(l); _, e, k, cp = n.split("-"); exp = pd.Timestamp(pd.to_datetime(e, format="%d%b%y")) + pd.Timedelta(hours=8); assert exp < pd.Timestamp("2025-07-01") and pd.Timestamp(d) <= B
        for t, c, v in x:
            u = pd.Timestamp(t, unit="ms") + pd.Timedelta(hours=1)                      # price at the end of that hour, never later than 00:00
            assert u <= pd.Timestamp(d)
            if u in S.index: R.setdefault(d, []).append((iv1(c * S[u], S[u], float(k), (exp - u) / pd.Timedelta(days=365), 1 if cp == "C" else -1), v))
    out = {}
    for d, q in R.items():
        q = sorted(x for x in q if x[0] == x[0])
        if q: w = np.cumsum([b for _, b in q]); out[pd.Timestamp(d)] = q[int(np.searchsorted(w, w[-1] / 2))][0]
    return pd.Series(out).sort_index()


def steps(px, m):
    """Share of full size (0, 1/3, 2/3, 1) at each close; m = one-day move known at that close."""
    on = base("A0", "btc", px[None])[0] > 0; f = np.zeros(len(px)); st = 0; p0 = M = np.nan; wait = np.nan; ev = dict(starts=0, stops=0, full=0)
    for i, p in enumerate(px):
        if not on[i]: st, wait = 0, np.nan
        elif st == 0:
            if wait != wait or p > wait: st, p0, M, wait = 1, p, m[i] * 10 ** .5, np.nan; ev["starts"] += 1
        else:
            r = math.log(p / p0)
            if r <= (0 if st == 3 else -.5 * M): st, wait = 0, p0; ev["stops"] += 1
            else:
                s = max(st, 3 if r >= M else 2 if r >= .5 * M else 1); ev["full"] += s == 3 and st < 3; st = s
        f[i] = st / 3
    return f, ev


def books(p, move, kind):
    """Average of the four books, daily; kind None = version 1 with SPLIT-1."""
    D, H, E = {}, {}, {}
    for h in HOURS:
        q = p[p.index.hour == h]
        if kind is None: V.signal = base; ch = False
        else:
            r = np.log(q).diff(); m = r.rolling(60).std() if kind == "hv" else move.reindex(q.index.normalize()).set_axis(q.index); ew = np.sqrt((r ** 2).ewm(halflife=20, adjust=False).mean()); f, E[h] = steps(q.values, m.fillna(ew).fillna(.03).values); V.signal = lambda rule, asset, px, f=f: f[None]; ch = True
        old = V.leg; V.leg = (lambda *a, **k: old(*a, on_change=ch, **k)); D[h], H[h], _ = P1.book(p, h); H[h] = pd.Series(H[h], q.index); V.leg = old; V.signal = base
    d = pd.DataFrame(D); d = d.groupby((d.index - pd.Timedelta(seconds=1)).normalize()).sum(); return d.mean(axis=1), D, H, E


def best5(p, D0, D1):
    """Profit in the base's five best trades (book by book, signal on to signal off), new against base."""
    T = []
    for h in HOURS:
        q = p[p.index.hour == h]; on = base("A0", "btc", q.values[None])[0] > 0; c = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); a, b = D0[h].cumsum(), D1[h].cumsum()
        for s, e in zip(c[::2], c[1::2]):
            u, v = q.index[s], q.index[min(e, len(q) - 1)]
            if u >= A: T.append((h, a[v] - a[u], b[v] - b[u]))
    T = pd.DataFrame(T, columns=["h", "base", "new"]); k = T.sort_values("base", ascending=False).groupby("h").head(5); lose = T.base <= 0; y = (B - A).days / 365.25 * 4
    return round(100 * k.new.sum() / k.base.sum(), 1), dict(trades=len(T) / 4, saved_on_losers=round(100 * (T.new - T.base)[lose].sum() / y, 2), given_up_on_winners=round(100 * (T.base - T.new)[~lose].sum() / y, 2))


if __name__ == "__main__":
    raw, zips = sys.argv[1:3]; p = P1.hourly(zips); iv = implied(raw); days = pd.date_range(A, B); have = iv.reindex(days).notna(); print("days with an option price:", f"{have.sum()} of {len(days)}", have.groupby(have.index.year).mean().round(2).to_dict(), "| implied vol quartiles", iv[A:].quantile([.25, .5, .75]).round(2).tolist())
    move = (iv / 365 ** .5).reindex(pd.date_range(iv.index[0], B)).ffill(limit=3)
    if "check" in sys.argv:
        x = np.array([100.] * 31 + [101, 106, 111, 130, 100.5, 99, 102, 101.5, 90, 89]); print(steps(x, np.full(len(x), .03))); sys.exit()
    a, D0, _, _ = books(p, move, None); s, D1, _, E = books(p, move, "iv"); c, D2, _, Ec = books(p, move, "hv"); a, s, c = (z[A:B] for z in (a, s, c)); x, y = a.values, s.values; G = P1.gain(x, y); yr = a.index.year.values; Y = {int(t): round(float(P1.gain(x[yr == t], y[yr == t])), 2) for t in np.unique(yr)}; best = max(Y, key=Y.get)
    T, L = len(x), 91; bo = []
    for r in np.random.default_rng(95).integers(0, T - L, (10000, T // L + 1)): j = (r[:, None] + np.arange(L)).ravel()[:T]; bo.append(P1.gain(x[j], y[j]))
    bo = np.array(bo); an = lambda z: round(100 * float(np.prod(1 + z) ** (365 / len(z)) - 1), 1); keep, why = best5(p, D0, D1); up = sum(v > 0 for v in Y.values()); n = {"base": x, "options": y, "past_vol_control": c.values}
    R = dict(gain=round(float(G), 2), se=round(float(bo.std()), 2), p=round(float((bo - bo.mean() >= G).mean()), 4), smallest_reliable=round(2.5 * float(bo.std()), 2), control_gain=round(float(P1.gain(x, c.values)), 2), years=Y, without_best_year=round(float(P1.gain(x[yr != best], y[yr != best])), 2), best_five_kept_pct=keep, why=why,
             per_year={k: an(z) for k, z in n.items()}, worst_fall={k: P1.dd(z) for k, z in n.items()}, sharpe={k: round(float(P1.sharpe(z)), 2) for k, z in n.items()}, events=E[0])
    R |= dict(G1=R["gain"] >= 1, G2=bool(up >= .6 * len(Y) and R["without_best_year"] > 0), G3=keep >= 90, G4=R["worst_fall"]["options"] >= R["worst_fall"]["base"]); R["GO"] = R["G1"] and R["G2"] and R["G3"] and R["G4"]; R["PROVEN"] = bool(R["GO"] and R["p"] < .05); json.dump(R, open(f"{HERE}/out/scale2.json", "w"), indent=1); iv.round(4).to_csv(f"{HERE}/out/implied_1d.csv", header=["iv"]); print(json.dumps(R))
