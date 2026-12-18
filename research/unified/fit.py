#!/usr/bin/env python3
"""Unified strategy, step 1: derive decision weights from evidence, walk-forward, and say honestly what survives.

Input: the gate study's decision journal (paper/validation/gates/opportunities.json): EVERY MINT forecast with the
features known at decision time and the outcome of the same standard paper trade, whether or not anyone traded it.
Learning from all of them (not only taken trades) avoids learning from a filtered, survivor sample.

Model: ridge regression of the trade's net % on standardised features (a linear 'score' = weighted sum of evidence).
Ridge pulls every weight toward zero unless the data insist: a weight is 'evidence' only if it survives that pull AND
its 95% episode-bootstrap range excludes zero. The penalty is chosen by time-ordered cross-validation inside the
training data only.

Walk-forward: for each week, fit on all EARLIER weeks only, then score that week's forecasts and 'take' those with a
predicted net above zero. Compare the taken set with taking everything and with random subsets of the same size.
Outcomes are judged in aggregate only: a single win does not validate a weight, a single loss does not remove it.

Research only; never changes a live rule. Usage: python research/unified/fit.py <opportunities.json> [out.json]
"""
import json, math, random, statistics as st, sys
from datetime import datetime
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.model_selection import TimeSeriesSplit

FEATS = ["log_news_age", "done_fraction", "forecast_vs_noise", "probability", "sources", "trend_with_side", "alerted", "relevant", "gold", "short"]


def rows(path):
    J = json.load(open(path))
    out = []
    for r in J["items"].values():
        f, t = r["features"], r["trade"]
        side = 1 if r["direction"] == "up" else -1
        out.append({"id": r["id"], "asset": r["asset"], "made": r["made"], "y": t["net_pct"],
                    "x": [math.log1p(max(f["news_age_min"], 0)), f["done_before_pct"] / r["forecast_pct"] if r["forecast_pct"] else 0,
                          f["forecast_vs_noise"] or 0, r["probability"], min(r["sources"], 5),
                          side * f["trend_24h_pct"] / f["sigma_daily_pct"] if f["sigma_daily_pct"] else 0,
                          1.0 if r["state"] == "alerted" else 0.0, 1.0 if r["gates"]["relevant"] else 0.0,
                          1.0 if r["asset"] == "Gold" else 0.0, 1.0 if side < 0 else 0.0]})
    out.sort(key=lambda r: r["made"])
    ep, last = {}, {}
    for r in out:                                   # independent episodes: same asset within 2 h
        t = datetime.fromisoformat(r["made"]).timestamp()
        k = last.get(r["asset"])
        if not k or t - k[1] > 7200:
            k = (r["id"], t)
        last[r["asset"]] = (k[0], t)
        r["ep"] = k[0]
    return out


def fit(X, y):
    """Standardise, choose the ridge penalty by time-ordered CV on this data only, fit. Returns (model, mu, sd, alpha)."""
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = (X - mu) / sd
    best, alpha = None, 10.0
    for a in (1, 10, 100, 1000):
        errs = []
        for tr, te in TimeSeriesSplit(n_splits=4).split(Z):
            m = Ridge(alpha=a).fit(Z[tr], y[tr])
            errs.append(np.mean((m.predict(Z[te]) - y[te]) ** 2))
        e = np.mean(errs)
        if best is None or e < best:
            best, alpha = e, a
    return Ridge(alpha=alpha).fit(Z, y), mu, sd, alpha


def main(path, out_path=None):
    R = rows(path)
    X, y = np.array([r["x"] for r in R]), np.array([r["y"] for r in R])
    res = {"n": len(R), "episodes": len({r["ep"] for r in R}), "features": FEATS}
    # 1. full-sample weights with episode bootstrap ranges (descriptive; the walk-forward below is the real test)
    m, mu, sd, alpha = fit(X, y)
    eps = sorted({r["ep"] for r in R}); idx = {e: [i for i, r in enumerate(R) if r["ep"] == e] for e in eps}
    rng, B = np.random.default_rng(5), []
    for _ in range(400):
        ii = [i for e in rng.choice(eps, len(eps)) for i in idx[e]]
        Z = (X[ii] - mu) / sd
        B.append(Ridge(alpha=alpha).fit(Z, y[ii]).coef_)
    B = np.array(B)
    res["weights"] = {f: {"weight": round(float(w), 4), "ci95": [round(float(np.percentile(B[:, j], 2.5)), 4), round(float(np.percentile(B[:, j], 97.5)), 4)],
                          "evidence": bool(np.percentile(B[:, j], 2.5) > 0 or np.percentile(B[:, j], 97.5) < 0)}
                      for j, (f, w) in enumerate(zip(FEATS, m.coef_))}
    res["ridge_alpha"] = alpha
    # 2. walk-forward by week: fit on earlier weeks only, decide this week
    wk = [datetime.fromisoformat(r["made"]).isocalendar()[:2] for r in R]
    weeks, taken, allw, per = sorted(set(wk)), [], [], []
    for w in weeks:
        tr = [i for i, k in enumerate(wk) if k < w]; te = [i for i, k in enumerate(wk) if k == w]
        if len(tr) < 60 or not te:
            continue
        m2, mu2, sd2, _ = fit(X[tr], y[tr])
        pred = m2.predict((X[te] - mu2) / sd2)
        tk = [te[j] for j in range(len(te)) if pred[j] > 0]
        taken += tk; allw += te
        per.append({"week": f"{w[0]}-W{w[1]:02d}", "forecasts": len(te), "taken": len(tk),
                    "taken_mean_net": round(float(np.mean(y[tk])), 3) if tk else None, "all_mean_net": round(float(np.mean(y[te])), 3)})
    rnd = random.Random(9)
    vals = [float(y[i]) for i in allw]
    obs = float(np.mean(y[taken])) if taken else None
    p = (1 + sum(st.mean(rnd.sample(vals, len(taken))) >= obs for _ in range(4000))) / 4001 if taken and len(taken) < len(vals) else None
    res["walk_forward"] = {"weeks": per, "tested_forecasts": len(allw), "taken": len(taken),
                           "taken_mean_net_pct": round(obs, 3) if obs is not None else None,
                           "all_mean_net_pct": round(float(np.mean(vals)), 3) if vals else None,
                           "p_vs_random_subsets": round(p, 4) if p else None}
    print(json.dumps(res, indent=1))
    if out_path:
        json.dump(res, open(out_path, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
