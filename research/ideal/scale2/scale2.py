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


def steps(px, m, days=10, stop=True):
    """Share of full size (0, 1/3, 2/3, 1) at each close; m = one-day move known at that close."""
    on = base("A0", "btc", px[None])[0] > 0; f = np.zeros(len(px)); st = 0; p0 = M = np.nan; wait = np.nan; ev = dict(starts=0, stops=0, full=0)
    for i, p in enumerate(px):
        if not on[i]: st, wait = 0, np.nan
        elif st == 0:
            if wait != wait or p > wait: st, p0, M, wait = 1, p, m[i] * days ** .5, np.nan; ev["starts"] += 1
        else:
            r = math.log(p / p0)
            if stop and r <= (0 if st == 3 else -.5 * M): st, wait = 0, p0; ev["stops"] += 1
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
            r = np.log(q).diff(); m = r.rolling(60).std() if kind == "hv" else move.reindex(q.index.normalize()).set_axis(q.index); ew = np.sqrt((r ** 2).ewm(halflife=20, adjust=False).mean()); f, E[h] = steps(q.values, m.fillna(ew).fillna(.03).values, *((1, False) if kind == "iv_day" else ())); V.signal = lambda rule, asset, px, f=f: f[None]; ch = True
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
        x = np.array([100.] * 31 + [101, 106, 111, 130, 100.5, 99, 102, 101.5, 90, 89]); print(steps(x, np.full(len(x), .03))); print(steps(x, np.full(len(x), .03), 1, False)); sys.exit()
    a, D0, H0, _ = books(p, move, None); a = a[A:B]; x = a.values; yr = a.index.year.values; T, L = len(x), 91; J = [(r[:, None] + np.arange(L)).ravel()[:T] for r in np.random.default_rng(95).integers(0, T - L, (10000, T // L + 1))]; an = lambda z: round(100 * float(np.prod(1 + z) ** (365 / len(z)) - 1), 1); out = {}; S = {"base": a}
    held = lambda H: float(np.mean([H[h][A:B].mean() for h in HOURS]))
    for name, kind in (("SCALE-2", "iv"), ("SCALE-3", "iv_day"), ("SCALE-2 with past volatility (control)", "hv")):
        s, D1, H1, E = books(p, move, kind); s = s[A:B]; y = s.values; S[name] = s; G = P1.gain(x, y); Y = {int(t): round(float(P1.gain(x[yr == t], y[yr == t])), 2) for t in np.unique(yr)}; best = max(Y, key=Y.get); bo = np.array([P1.gain(x[j], y[j]) for j in J]); keep, why = best5(p, D0, D1); up = sum(v > 0 for v in Y.values()); k = held(H1) / held(H0)
        R = dict(gain=round(float(G), 2), se=round(float(bo.std()), 2), p=round(float((bo - bo.mean() >= G).mean()), 4), smallest_reliable=round(2.5 * float(bo.std()), 2), years=Y, without_best_year=round(float(P1.gain(x[yr != best], y[yr != best])), 2), best_five_kept_pct=keep, why=why, per_year=dict(base=an(x), new=an(y), base_same_exposure=an(k * x)), exposure_share=round(k, 2), worst_fall=dict(base=P1.dd(x), new=P1.dd(y), base_same_exposure=P1.dd(k * x)), sharpe=[round(float(P1.sharpe(z)), 2) for z in (x, y)], events_midnight_book=E[0])
        R |= dict(G1=R["gain"] >= 1, G2=bool(up >= .6 * len(Y) and R["without_best_year"] > 0), G3=keep >= 90, G4=R["worst_fall"]["new"] >= R["worst_fall"]["base"]); R["GO"] = all(R[g] for g in ("G1", "G2", "G3", "G4")); R["PROVEN"] = bool(R["GO"] and R["p"] < .025); out[name] = R
    json.dump(out, open(f"{HERE}/out/scale2.json", "w"), indent=1, default=bool); iv.round(4).to_csv(f"{HERE}/out/implied_1d.csv", header=["iv"]); pd.DataFrame(S).rename(columns={"SCALE-2": "options"}).to_csv(f"{HERE}/out/daily.csv", float_format="%.8f"); print(json.dumps(out, default=bool))
