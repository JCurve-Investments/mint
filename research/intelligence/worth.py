"""What would each forecast be worth to MINT, and how strong must it be? Made-up forecasts of a chosen strength on MINT's real past trades.

  python3 worth.py <btc6h.json> <gold.json>         writes out/worth.json

A forecast with link L is L x (what really came) + noise, with the noise as slow as the forecast's own window. MINT's size is
multiplied by 1 + S x forecast, between 0 and 1.5, one day after the forecast, and renewed once per window; S is the best of six
strengths (0.05 to 1) for that link, because weak knowledge should be used gently. Value = points a year for the whole of MINT (each asset is
half of it), at the SAME yearly swing as the unchanged book, after costs. This is the only use of future prices, and it is on purpose.

UNITS. The planted link is not the link that measure.py reports: that one is scored on yes or no answers, against the past share, with every trade
counted once. So each planted forecast is also scored exactly as measure.py scores a real one ("scored"), and the pass mark is read there.
"""
import json, math, os, sys
import numpy as np
import core as C, forecast as F, measure as M

LINKS = (.05, .1, .15, .2, .3, .5, 1.)
USE = (.05, .1, .2, .35, .6, 1.)
HERE = os.path.dirname(os.path.abspath(__file__))


def norm(x, k):
    z = np.zeros(len(x)); z[k] = (x[k] - x[k].mean()) / x[k].std(); return np.clip(z, -3, 3)


def main(btc, gold, draws=150):
    out, rng = {}, np.random.default_rng(1)
    for asset, (days, p) in M.load(btc, gold).items():
        s0 = int(np.argmax(np.array(days) >= M.FROM[asset])); n = len(p); ppy = C.SPEC[asset]["ppy"]
        on, _ = C.trend(asset, days, p); held, _ = C.book(asset, p, on, s0); r = C.returns(p); v = C.volatility(p)
        lag = 1 if asset == "btc" else 2
        w = np.zeros(n); w[lag:] = held[:-lag]                    # weight that earns the move into close i
        unit = C.SPEC[asset]["fee"] + C.SPEC[asset]["slip"] + .02 * np.nan_to_num(v)
        def account(m):                                           # m: multiplier for the move into close i
            x = np.minimum(w * m, 1.2); return (x * r - np.abs(np.diff(x, prepend=0)) * unit)[s0:]
        base = account(np.ones(n))
        r5, _ = F.windows(p, F.H_DIR); _, low = F.windows(p, F.H_RISK)
        T = F.trades(asset, days, p)
        rest, entry, first = (np.full(n, np.nan) for _ in range(3))
        for x in T:
            if x["end"]:
                for t in range(x["seen"], x["end"] - 1): rest[t] = (p[x["end"]] / p[t + 1] - 1) / v[t]
                entry[x["seen"]:x["end"] - 1] = x["net"] / x["vol"]
                first[x["seen"]:x["end"] - 1] = -float(x["net"] <= 0)
        targets = {"direction": (r5 / v, F.H_DIR, 0), "continuation": (rest, 20, 0), "false_start": (first, 1, 1), "expected_profit": (entry, 1, 1), "risk": (-(low <= -F.FALL[asset]).astype(float), F.H_RISK, 0)}
        ids = np.zeros(n, int)
        for k, x in enumerate(T): ids[x["seen"]:x["end"] or n] = k + 1
        o = out[asset] = {}; real = F.all_of(asset, days, p)
        t_ = {k: np.asarray(R["t"], int) for k, R in real.items()}
        sign = {"direction": 1, "continuation": 1, "false_start": -1, "expected_profit": 1, "risk": -1}
        for name, (y, slow, by_trade) in targets.items():
            R = real[name]; t = t_[name]; b0 = np.asarray(R["base"], float); y0 = np.asarray(R["y"], float); keep = on[t] & (t >= s0) & np.isfinite(y0 + b0); scored = {}
            ok = np.isfinite(y) & on & (np.arange(n) >= s0)
            z = norm(np.nan_to_num(y), ok); o[name] = {}
            for L in LINKS:
                G, H = [], []
                for _ in range(draws if L < 1 else 1):
                    e = rng.standard_normal(n + slow)
                    c = np.cumsum(np.r_[0, e]); e = (c[slow:] - c[:-slow])[:n] / math.sqrt(slow)
                    if by_trade: e = rng.standard_normal(len(T) + 1)[ids]
                    f = np.where(ok, L * z + math.sqrt(1 - L * L) * e, 0)
                    if len(H) < 40: H.append(M.probability(dict(R, mint=b0 + sign[name] * .05 * f[t]), keep, quick=True)[0]["link"])
                    if not by_trade: f = f[np.arange(n) // slow * slow]
                    row = []
                    for S in USE:
                        m = np.ones(n); m[2:] = np.clip(1 + S * f[:-2], 0, 1.5)
                        x = account(m); row.append((x.mean() / x.std() - base.mean() / base.std()) * base.std() * ppy * 100 / 2)
                    G.append(row)
                g = np.array(G)[:, np.mean(G, 0).argmax()]
                scored[L] = float(np.mean(H)); o[name][str(L)] = [round(float(np.mean(g)), 2), round(float(np.std(g)), 2)]
            q = [0.] + [o[name][str(L)][0] for L in LINKS]; o[name]["none"] = None
            xs = (0,) + LINKS; need = next((xs[i - 1] + (1 - q[i - 1]) / (q[i] - q[i - 1]) * (xs[i] - xs[i - 1]) for i in range(1, len(q)) if q[i] >= 1 > q[i - 1]), None)
            del o[name]["none"]; o[name]["planted_link_for_one_point"] = need and round(need, 3)
            o[name]["scored"] = {str(L): round(v, 3) for L, v in scored.items()}
            o[name]["link_for_one_point"] = need and round(float(np.interp(need, xs, [0.] + [scored[L] for L in LINKS])), 3)
            print(asset, name, o[name])
    json.dump(out, open(f"{HERE}/out/worth.json", "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:3])
