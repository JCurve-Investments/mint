"""How good are MINT's present forecasts? One look at the past, up to 30 June 2025, with everything fixed beforehand (STANDARD.md).

  python3 measure.py <btc6h.json> <gold.json>       writes out/past.json

Nothing here is tuned: each capability has one forecast, one baseline and one score. Numbers are descriptions of known years, not proof.
"""
import json, math, os, sys
import numpy as np
import core as C, forecast as F

HERE = os.path.dirname(os.path.abspath(__file__))
LAST = "2025-06-30"
FROM = {"btc": "2018-01-01", "gold": "2005-01-01"}


def load(btc, gold):
    b, g = json.load(open(btc)), json.load(open(gold))
    x = {k[:10]: v[0] if isinstance(v, list) else v for k, v in b.items() if k[11:13] == "00" and k[:10] <= LAST}
    g = {k: v for k, v in g.items() if k <= LAST}
    d = np.arange(np.datetime64(min(x), "D"), np.datetime64(max(x), "D") + np.timedelta64(1, "D"))
    p, last = [], None
    for k in d:                                           # a day without a price repeats the last one
        last = x.get(str(k), last); p.append(last)
    return {"btc": ([str(k) for k in d], np.array(p, float)), "gold": (sorted(g), np.array([g[k] for k in sorted(g)], float))}


def cluster(x, size=None, ids=None):
    """Mean and standard error from blocks of days or from trades; also the number of blocks."""
    ok = np.isfinite(x)
    if ids is None: ids = np.arange(len(x)) // size
    u = np.unique(ids[ok])
    if ids is not None and size is None:
        m = np.array([x[ok & (ids == k)].mean() for k in u])
        return m.mean(), m.std(ddof=1) / math.sqrt(len(m)), len(m)
    tot, n = np.array([x[ok & (ids == k)].sum() for k in u]), np.array([(ok & (ids == k)).sum() for k in u])
    mu = tot.sum() / n.sum()
    return mu, math.sqrt(((tot - mu * n) ** 2).sum()) / n.sum() * math.sqrt(len(u) / (len(u) - 1)), len(u)


def probability(R, keep):
    """Link of what the forecast ADDS to the baseline with what the baseline missed; squared-error skill; calibration gap."""
    y, m, b = (np.where(keep, np.asarray(R[k], float), np.nan) for k in ("y", "mint", "base"))
    ok = np.isfinite(y + m + b)
    a, e = np.where(ok, m - b, np.nan), np.where(ok, y - b, np.nan)
    ids = R.get("trade")
    w = np.ones(len(y))                                   # every trade weighs the same, however many days it lasted
    if ids is not None:
        _, inv = np.unique(ids, return_inverse=True)
        w = 1 / np.maximum(np.bincount(inv, ok), 1)[inv]
    avg = lambda x, k=ok: float((w * x)[k].sum() / w[k].sum())      # noqa: E731
    how = dict(ids=np.asarray(ids)) if ids is not None else dict(size=60)
    sa, se_ = math.sqrt(avg((a - avg(a)) ** 2)), math.sqrt(avg((e - avg(e)) ** 2))
    link = cluster((a - avg(a)) * (e - avg(e)) / (sa * se_ + 1e-18), **how)
    gain = cluster((e ** 2 - (y - m) ** 2) / avg(e ** 2), **how)
    sep = len(np.unique(np.asarray(ids)[ok])) if ids is not None else int(ok.sum() / R["sep"])
    out = dict(link=link[0], link_error=link[1], skill=gain[0], skill_error=gain[1], separate=sep, rate=avg(y))
    s = F.silence(R) & ok
    out["spoke_share"] = float(w[s].sum() / w[ok].sum())
    e2 = (y - b) ** 2 - (y - m) ** 2
    out["gain_when_speaking"] = avg(e2, s) / avg(e ** 2) if s.any() else None
    out["gain_when_silent"] = avg(e2, ok & ~s) / avg(e ** 2) if (ok & ~s).any() else None
    return out, y, np.where(np.isfinite(y), m, np.nan), b


def gap(p, y, w=None, bins=(0, .2, .4, .5, .6, .8, 1.01)):
    """Average distance between what was said and what came, in points of probability, over fixed groups of statements."""
    ok = np.isfinite(p + y)
    p, y = p[ok], y[ok]
    w = np.ones(len(p)) if w is None else w[ok]
    t = 0
    for a, b in zip(bins, bins[1:]):
        k = (p >= a) & (p < b)
        if k.any(): t += w[k].sum() * abs(np.average(p[k], weights=w[k]) - np.average(y[k], weights=w[k]))
    return float(t / w.sum())


def main(btc, gold):
    data, out = load(btc, gold), {}
    for asset, (days, p) in data.items():
        A = F.all_of(asset, days, p)
        d = np.array(days)
        o = out[asset] = {"from": FROM[asset], "to": days[-1]}
        pool = []
        for name in ("direction", "continuation", "false_start", "expected_profit", "risk"):
            R = A[name]
            res, y, m, b = probability(R, d[np.asarray(R["t"], int)] >= FROM[asset])
            o[name] = res
            if name != "expected_profit":
                w = np.ones(len(y))
                if "trade" in R:
                    _, inv, cnt = np.unique(R["trade"], return_inverse=True, return_counts=True); w = 1 / cnt[inv]
                res["said_vs_came_gap"], res["baseline_gap"] = gap(m, y, w), gap(b, y, w)
                ok = np.isfinite(y + m + b); w = w / w[ok].sum()
                pool.append((m, b, y, w))
        o["calibration"] = dict(gap=gap(*[np.concatenate([x[i] for x in pool]) for i in (0, 2, 3)]), baseline_gap=gap(*[np.concatenate([x[i] for x in pool]) for i in (1, 2, 3)]))
        R = A["magnitude"]
        keep = (d >= FROM[asset]) & np.isfinite(R["y"]) & np.isfinite(R["mint"][:, 0]) & np.isfinite(R["base"][:, 0])
        lm, lb = np.where(keep, F.pinball(R["y"], R["mint"]), np.nan), np.where(keep, F.pinball(R["y"], R["base"]), np.nan)
        g = cluster((lb - lm) / np.nanmean(lb), size=60)
        inside = np.where(keep, R["y"] <= R["mint"][:, 1], np.nan)
        c = cluster(inside, size=60)
        c0 = np.nanmean(np.where(keep, R["y"] <= R["base"][:, 1], np.nan))
        step = np.where(keep & (np.arange(len(d)) % 5 == 0), (lb - lm) / np.nanmean(lb), np.nan)
        o["magnitude"] = dict(skill=g[0], skill_error=g[1], inside80=c[0], inside80_error=c[1], baseline_inside80=float(c0), separate=int(keep.sum() / 5), window_sd=float(np.nanstd(step)))
        # what a false-start filter must do to pay, at Best MINT's real sizes
        on, _ = C.trend(asset, days, p)
        s0 = int(np.argmax(d >= FROM[asset]))
        held, cost = C.book(asset, p, on, s0)
        r = C.returns(p)
        T = [x for x in F.trades(asset, days, p) if x["end"] and x["seen"] >= s0]
        lag = 1 if asset == "btc" else 2
        earn = np.zeros(len(p)); earn[lag:] = held[:-lag] * r[lag:]
        earn[lag:] -= cost[1:len(p) - lag + 1] if asset == "btc" else 0
        if asset == "gold": earn[1:] -= cost[1:]
        gain = np.array([earn[x["seen"] + 1:x["end"] + (0 if asset == "btc" else 1)].sum() for x in T])
        years = (len(p) - s0) / C.SPEC[asset]["ppy"]
        big = np.sort(gain)[::-1][:max(1, round(.1 * len(gain)))]
        o["trades"] = dict(n=len(T), a_year=len(T) / years, losing_share=float((gain <= 0).mean()), won_points_a_year=float(100 * gain[gain > 0].sum() / years),
                           lost_points_a_year=float(100 * -gain[gain <= 0].sum() / years), best_tenth_points_a_year=float(100 * big.sum() / years), best_tenth_n=len(big))
    json.dump(out, open(f"{HERE}/out/past.json", "w"), indent=1, default=float)
    for a, o in out.items():
        print("==", a, o["from"], o["to"])
        for k, v in o.items():
            if isinstance(v, dict): print(f"  {k:16s}", {x: round(z, 4) if isinstance(z, float) else z for x, z in v.items()})


if __name__ == "__main__":
    main(*sys.argv[1:3])
