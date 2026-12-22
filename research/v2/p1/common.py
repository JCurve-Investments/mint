"""V2-P1 shared helpers: development-only price arrays, event calendar, bootstrap, Holm, logistic.
Implements research/v2/PHASE1_PREREG.md. Nothing dated 2025-07-01 or later is ever returned."""
import os, sys, math, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "research", "timemachine", "data"))
import pit  # noqa: E402

HOLD = dt.date(2025, 7, 1)
SEED = 20261221
NB = 5000
COST = 0.0018
D = lambda s: dt.date.fromisoformat(s[:10])


def have(name):
    return os.path.exists(os.path.join(pit.STORE, name + ".csv.gz"))


def daily(name, fields=("close",)):
    """{date: {field: value}} for a daily store series, development period only, positive closes."""
    out = {}
    for r in pit.series(name):
        d = D(r["t"])
        if d >= HOLD:
            continue
        vals = {f: r.get(f) for f in fields}
        if any(v is None for v in vals.values()):
            continue
        if "close" in vals and not vals["close"] > 0:
            continue
        out[d] = vals
    return out


def value_series(name, field="value"):
    return {d: v[field] for d, v in daily(name, (field,)).items()}


def event_days():
    """{date: set(types)} of scheduled events (NY date). Types: FOMC, CPI, NFP. Missing series are skipped."""
    from zoneinfo import ZoneInfo
    ny = ZoneInfo("America/New_York")
    ev = {}
    for name, typ in (("e_fomc_release", "FOMC"), ("e_cpi_release", "CPI"), ("e_nfp_release", "NFP")):
        if not have(name):
            continue
        for r in pit.series(name):
            t = pit.parse(r["t"]).astimezone(ny).date()
            if dt.date(2000, 8, 30) <= t < HOLD:
                ev.setdefault(t, set()).add(typ)
    return ev


def block_boot_p(x, block, seed=SEED, nb=NB):
    """One-sided p that mean(x) <= 0, moving-block bootstrap on the ordered series x. Returns (p, mean, ci90)."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 5:
        return float("nan"), float(np.mean(x)) if n else float("nan"), [float("nan")] * 2
    rng = np.random.default_rng(seed)
    b = min(block, n)
    k = int(math.ceil(n / b))
    starts = rng.integers(0, n - b + 1, size=(nb, k))
    idx = (starts[:, :, None] + np.arange(b)[None, None, :]).reshape(nb, -1)[:, :n]
    means = x[idx].mean(1)
    return float(np.mean(means <= 0)), float(x.mean()), [float(np.quantile(means, 0.05)), float(np.quantile(means, 0.95))]


def holm(pvals):
    """{name: p} -> {name: Holm-adjusted p}. NaN p (test not run) stays NaN and does not count."""
    items = sorted(((p, k) for k, p in pvals.items() if np.isfinite(p)))
    m, out, run = len(items), {k: float("nan") for k in pvals}, 0.0
    for i, (p, k) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out


def logistic_fit(X, y, C=0.1, iters=50):
    """L2 logistic, sklearn convention: C*sum(logloss) + 0.5*||w||^2, intercept unpenalised. X without intercept."""
    n, p = X.shape
    Z = np.c_[np.ones(n), X]
    w = np.zeros(p + 1)
    R = np.eye(p + 1) / C
    R[0, 0] = 0.0
    for _ in range(iters):
        q = 1 / (1 + np.exp(-Z @ w))
        g = Z.T @ (q - y) + R @ w
        H = (Z * (q * (1 - q))[:, None]).T @ Z + R + 1e-9 * np.eye(p + 1)
        step = np.linalg.solve(H, g)
        w -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    return w


def logistic_predict(w, X):
    return 1 / (1 + np.exp(-(np.c_[np.ones(len(X)), X] @ w)))
