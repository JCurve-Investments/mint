"""Unified strategy: how its weights are learned, proposed and validated. Pure Python (the cloud runner has no numpy).

TRAINING DATA. The gate tracker's journal (paper/gates.py): EVERY MINT forecast with the facts known at decision time and
the result of the same standard paper trade the unified strategy itself uses (MINT's direction, target = forecast move,
stop = the larger of that and one normal swing over the window, 0.18% costs). Taken, skipped and missed forecasts all
count, so the model learns what each kind of forecast is worth, not what happened to the few that were traded.

MODEL. Expected net % of the standard trade = intercept + sum(weight_i * standardised feature_i). Ridge regression
(penalty chosen by time-ordered cross-validation inside the training data). A weight is kept only if its 95% range,
from resampling whole news episodes, excludes zero; every other weight is set to ZERO. Same for the intercept.

DECISIONS ARE NOT OUTCOMES. Weights move only at scheduled checkpoints, from all the evidence up to then: never after
one trade, win or loss.

PROPOSE, THEN VALIDATE ON UNSEEN DATA. At each checkpoint (every CHECKPOINT_DAYS from inception) a CANDIDATE is fitted
on forecasts made before the checkpoint only. It is then scored, side by side with the model in use, on forecasts made
AFTER the checkpoint (data it has never seen). Policy value per forecast = the standard trade's net % if the model would
trade it, else 0. The candidate is VALIDATED only if, after at least MIN_VALID forecasts from MIN_VALID_EPISODES
independent episodes, its value beats the model in use with a 95% episode-bootstrap range above zero, and its own value
is positive. Otherwise it is REJECTED at that point; a rejected candidate is never re-tested on the same data.
A validated candidate is adopted only if its id is listed under "approved" in paper/unified_model.json (your call),
unless "auto_adopt" there is set to true.
"""

import json
import math
import random
import statistics
from datetime import timedelta

from .util import iso, parse_time

FEATURES = ["log_news_age", "done_fraction", "forecast_vs_noise", "probability", "sources", "trend_with_side",
            "alerted", "relevant", "gold", "short"]
ALPHAS = (1.0, 10.0, 100.0, 1000.0)
BOOT = 300
CHECKPOINT_DAYS = 28
MIN_TRAIN_EPISODES = 60
MIN_VALID, MIN_VALID_EPISODES = 60, 30


# ------------------------------------------------------------------ features (same definitions live and in training)
def vector(f):
    """f: dict with news_age_min, done_fraction, forecast_vs_noise, probability, sources, trend_with_side, alerted,
    relevant, asset, direction. Returns the raw feature list in FEATURES order."""
    return [math.log1p(max(f["news_age_min"] or 0.0, 0.0)), f["done_fraction"] or 0.0, f["forecast_vs_noise"] or 0.0,
            f["probability"], float(min(f["sources"] or 1, 5)), f["trend_with_side"] or 0.0, 1.0 if f["alerted"] else 0.0,
            1.0 if f["relevant"] else 0.0, 1.0 if f["asset"] == "Gold" else 0.0, 1.0 if f["direction"] == "down" else 0.0]


def from_journal(r):
    """Feature dict for one gate-journal record (paper/gates.py)."""
    ft, side = r["features"], (1 if r["direction"] == "up" else -1)
    return {"news_age_min": ft["news_age_min"], "done_fraction": ft["done_before_pct"] / r["forecast_pct"] if r["forecast_pct"] else 0.0,
            "forecast_vs_noise": ft["forecast_vs_noise"], "probability": r["probability"], "sources": r["sources"],
            "trend_with_side": side * ft["trend_24h_pct"] / ft["sigma_daily_pct"] if ft["sigma_daily_pct"] else 0.0,
            "alerted": r["state"] == "alerted", "relevant": r["gates"]["relevant"], "asset": r["asset"], "direction": r["direction"]}


def predict(model, x):
    """Expected net % of the standard trade, and each feature's contribution (for the 'why' of every decision)."""
    contrib = {}
    for name, v, mu, sd, w in zip(model["features"], x, model["mu"], model["sd"], model["weights"]):
        if w:
            contrib[name] = round(w * (v - mu) / sd, 4)
    return round(model["intercept"] + sum(contrib.values()), 4), contrib


def decide(model, x):
    p, c = predict(model, x)
    return p > model.get("margin_pct", 0.0), p, c


# ------------------------------------------------------------------ ridge in pure Python
def _solve(A, b):
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        if abs(M[c][c]) < 1e-12:
            continue
        for r in range(n):
            if r != c and M[r][c]:
                k = M[r][c] / M[c][c]
                M[r] = [a - k * bb for a, bb in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] if abs(M[i][i]) > 1e-12 else 0.0 for i in range(n)]


def _ridge(X, y, alpha, mu, sd):
    Z = [[(v - m) / s for v, m, s in zip(row, mu, sd)] for row in X]
    ym = statistics.mean(y)
    k = len(mu)
    A = [[sum(z[i] * z[j] for z in Z) + (alpha if i == j else 0.0) for j in range(k)] for i in range(k)]
    b = [sum(z[i] * (yy - ym) for z, yy in zip(Z, y)) for i in range(k)]
    return ym, _solve(A, b)


def _stats(X):
    k = len(X[0])
    mu = [statistics.mean(r[i] for r in X) for i in range(k)]
    sd = [statistics.pstdev([r[i] for r in X]) or 1.0 for i in range(k)]
    return mu, sd


def _choose_alpha(X, y):
    n, best, pick = len(X), None, ALPHAS[1]
    cuts = [int(n * f) for f in (0.5, 0.625, 0.75, 0.875, 1.0)]
    for a in ALPHAS:
        err = []
        for lo, hi in zip(cuts, cuts[1:]):
            if lo < 20 or hi <= lo:
                continue
            mu, sd = _stats(X[:lo])
            b0, w = _ridge(X[:lo], y[:lo], a, mu, sd)
            for row, yy in zip(X[lo:hi], y[lo:hi]):
                err.append((b0 + sum(wi * (v - m) / s for wi, v, m, s in zip(w, row, mu, sd)) - yy) ** 2)
        e = statistics.mean(err) if err else float("inf")
        if best is None or e < best:
            best, pick = e, a
    return pick


def episodes(rows):
    """Same asset and within 2 hours of the previous forecast = the same news episode (not independent)."""
    ep, last = {}, {}
    for r in sorted(rows, key=lambda r: r["made"]):
        t = parse_time(r["made"]).timestamp()
        k = last.get(r["asset"])
        if not k or t - k[1] > 7200:
            k = (f"{r['asset']}:{r['id']}", t)
        last[r["asset"]] = (k[0], t)
        ep[r["id"]] = k[0]
    return ep


def fit(rows, version, seed=5):
    """A model from journal rows (sorted by time inside). Weights without evidence are zero."""
    rows = sorted(rows, key=lambda r: r["made"])
    X, y = [vector(from_journal(r)) for r in rows], [r["trade"]["net_pct"] for r in rows]
    ep = episodes(rows)
    alpha = _choose_alpha(X, y)
    mu, sd = _stats(X)
    b0, w = _ridge(X, y, alpha, mu, sd)
    groups = {}
    for i, r in enumerate(rows):
        groups.setdefault(ep[r["id"]], []).append(i)
    keys, rng, B, B0 = list(groups), random.Random(seed), [], []
    for _ in range(BOOT):
        ii = [i for k in rng.choices(keys, k=len(keys)) for i in groups[k]]
        bb0, bw = _ridge([X[i] for i in ii], [y[i] for i in ii], alpha, mu, sd)
        B.append(bw)
        B0.append(bb0)
    q = lambda v: (sorted(v)[int(0.025 * len(v))], sorted(v)[int(0.975 * len(v)) - 1])
    ci = [q([b[j] for b in B]) for j in range(len(FEATURES))]
    ci0 = q(B0)
    keep = [lo > 0 or hi < 0 for lo, hi in ci]
    keep0 = ci0[0] > 0 or ci0[1] < 0
    return {"version": version, "features": FEATURES, "mu": [round(v, 6) for v in mu], "sd": [round(v, 6) for v in sd],
            "weights": [round(wi, 4) if k else 0.0 for wi, k in zip(w, keep)], "intercept": round(b0, 4) if keep0 else 0.0,
            "fitted_weights": [round(wi, 4) for wi in w], "fitted_intercept": round(b0, 4),
            "ci95": {f: [round(lo, 4), round(hi, 4)] for f, (lo, hi) in zip(FEATURES, ci)}, "intercept_ci95": [round(ci0[0], 4), round(ci0[1], 4)],
            "ridge_alpha": alpha, "margin_pct": 0.0, "trained_on": {"forecasts": len(rows), "episodes": len(groups),
            "from": rows[0]["made"] if rows else None, "to": rows[-1]["made"] if rows else None}}


# ------------------------------------------------------------------ propose and validate
def policy_value(model, rows):
    return [(r["trade"]["net_pct"] if decide(model, vector(from_journal(r)))[0] else 0.0) for r in rows]


def validate(cand, active, rows, seed=13):
    """Candidate vs the model in use on rows the candidate never saw. Returns a status dict."""
    ep = episodes(rows)
    n, ne = len(rows), len(set(ep.values()))
    out = {"forecasts": n, "episodes": ne}
    if n < MIN_VALID or ne < MIN_VALID_EPISODES:
        out["status"] = f"validating ({n}/{MIN_VALID} forecasts, {ne}/{MIN_VALID_EPISODES} episodes)"
        return out
    vc, va = policy_value(cand, rows), policy_value(active, rows)
    groups = {}
    for i, r in enumerate(rows):
        groups.setdefault(ep[r["id"]], []).append(i)
    keys, rng, d = list(groups), random.Random(seed), []
    for _ in range(1000):
        ii = [i for k in rng.choices(keys, k=len(keys)) for i in groups[k]]
        d.append(statistics.mean(vc[i] - va[i] for i in ii))
    d.sort()
    lo, hi = d[25], d[974]
    out.update({"candidate_value_pct": round(statistics.mean(vc), 4), "active_value_pct": round(statistics.mean(va), 4),
                "diff_ci95": [round(lo, 4), round(hi, 4)]})
    out["status"] = "validated" if lo > 0 and statistics.mean(vc) > 0 else "rejected"
    return out


def step(journal, model_file, cand_state, inception, now):
    """Run at every cycle. Makes a candidate when a checkpoint is due, validates open candidates, returns the model to
    use now plus the full learning record. Never edits model_file (approval stays a human edit)."""
    rows = [r for r in (journal.get("items") or {}).values() if r.get("trade")]
    base = model_file["models"][model_file["initial"]]
    cands = cand_state.setdefault("candidates", [])
    # 1. propose: one candidate per checkpoint, trained only on forecasts made before it
    k = int((now - inception).total_seconds() // (CHECKPOINT_DAYS * 86400))
    cp = inception + timedelta(days=CHECKPOINT_DAYS * k)
    if k >= 1 and not any(c["checkpoint"] == iso(cp) for c in cands):
        train = [r for r in rows if parse_time(r["made"]) < cp]
        if len(set(episodes(train).values())) >= MIN_TRAIN_EPISODES:
            m = fit(train, f"cp{k}-{cp:%Y%m%d}")
            cands.append({"id": m["version"], "checkpoint": iso(cp), "model": m, "status": "validating", "proposed_at": iso(now)})
        else:
            cands.append({"id": f"cp{k}-{cp:%Y%m%d}", "checkpoint": iso(cp), "model": None, "status": "not enough data", "proposed_at": iso(now)})
    # 2. the model in use: the newest validated candidate that is approved (or auto-adopted), else the initial model
    approved, auto = set(model_file.get("approved") or []), bool(model_file.get("auto_adopt"))
    active = base
    for c in sorted(cands, key=lambda c: c["checkpoint"]):
        if c["status"] == "validated" and (auto or c["id"] in approved):
            active = c["model"]
    # 3. validate open candidates against the model in use at their checkpoint, on data after it only
    for c in cands:
        if c["status"] != "validating" or not c["model"]:
            continue
        unseen = [r for r in rows if parse_time(r["made"]) >= parse_time(c["checkpoint"])]
        v = validate(c["model"], c.get("against") or active, unseen)
        c.setdefault("against", active)
        c["validation"] = v
        if v["status"] in ("validated", "rejected"):
            c["status"], c["decided_at"] = v["status"], iso(now)
    return active, cand_state
