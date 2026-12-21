"""HYB-D shared helpers (research/hybrid/quant/PREREG_HYB_D.md). Development data only: every loader cuts at 2025-06-30."""
import os, sys, math, csv, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in ("research/timemachine", "research/timemachine/data", "research/v2/p1", "research/v2/p2", "research/v3/unified"):
    sys.path.insert(0, os.path.join(ROOT, p))
import sim, pit  # noqa: E402
import common as C  # noqa: E402

OUT = os.path.join(HERE, "out")
SEED, NB, BLOCK = 20261221, 2000, 21
HOLD = dt.date(2025, 6, 30)
EVAL0 = dt.date(2020, 1, 1)
FROZEN_CUT = dt.date(2019, 12, 31)
sim.ASSETS["gold_lh"] = dict(sim.ASSETS["gold"], price="y_gold_fut_lh")


def D_of(asset):
    """sim.Data on the INTERFACE clock. gold_lh = gold on the long GC=F history (identical prices on the overlap)."""
    start = {"btc": "2014-09-18", "gold": "2014-01-01", "gold_lh": "2000-08-29"}[asset]
    return sim.Data(asset, start=start)


def dec_index(D):
    return np.flatnonzero(D.decide)


def fwd_path_min(D, h):
    """Min cumulative executed return over the next 1..h decision days (NaN if the path is not fully known)."""
    idx = dec_index(D)
    out = np.full(len(D.days), np.nan)
    r = D.ret_exec
    for m in range(len(idx) - h + 1):
        seg = r[idx[m:m + h]]
        if np.isnan(seg).any():
            continue
        out[idx[m]] = float((np.cumprod(1 + seg) - 1).min())
    return out


def known_at(D, h):
    """Panel index at which the h-day executed outcome of a decision at each decision day is fully known."""
    idx = dec_index(D)
    L = D.cfg["lag"]
    out = np.full(len(D.days), 10 ** 9)
    for m in range(len(idx)):
        k = m + h + L
        if k < len(idx):
            out[idx[m]] = idx[k]
    return out


def month_starts(days):
    return [i for i in range(1, len(days)) if days[i].month != days[i - 1].month]


def quarter_starts(days):
    return [i for i in range(1, len(days)) if days[i].month != days[i - 1].month and days[i].month in (1, 4, 7, 10)]


def standardise(Xtr, X):
    mu = np.nanmean(Xtr, 0)
    sd = np.nanstd(Xtr, 0)
    sd[sd == 0] = 1
    return (Xtr - mu) / sd, (X - mu) / sd


def logloss(p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def walk_logit(X, y, ready, refits, avail, C_=1.0, min_rows=250, frozen_cut=None):
    """Walk-forward L2 logistic. X: features at each panel day; y: outcome; ready: rows usable as training;
    avail[i]: panel index at which y[i] is known. Refit at each index in refits using rows with avail < refit.
    frozen_cut: panel index; fit once on rows with avail < frozen_cut and use for all rows from frozen_cut on.
    Returns p (NaN where no model yet)."""
    n = len(y)
    p = np.full(n, np.nan)
    okX = np.isfinite(X).all(1)
    if frozen_cut is not None:
        tr = ready & okX & np.isfinite(y) & (avail < frozen_cut)
        if tr.sum() < min_rows:
            return p
        Xs, Xa = standardise(X[tr], X)
        w = C.logistic_fit(Xs, y[tr], C=C_)
        sel = okX & (np.arange(n) >= frozen_cut)
        p[sel] = C.logistic_predict(w, Xa[sel])
        return p
    bounds = list(refits) + [n]
    for a, b in zip(bounds[:-1], bounds[1:]):
        tr = ready & okX & np.isfinite(y) & (avail < a)
        if tr.sum() < min_rows:
            continue
        Xs, Xa = standardise(X[tr], X)
        w = C.logistic_fit(Xs, y[tr], C=C_)
        sel = okX.copy()
        sel[:a] = False
        sel[b:] = False
        p[sel] = C.logistic_predict(w, Xa[sel])
    return p


def boot(x, block=BLOCK, seed=SEED):
    p, m, ci = C.block_boot_p(x, block, seed=seed, nb=NB)
    return dict(n=int(np.isfinite(np.asarray(x, float)).sum()), mean=m, ci90=ci, p_one_sided=p)


def write_csv(path, days, cols, rows_mask=None):
    """cols: {model: {column: array}}; one row per (date, model) where rows_mask (and any value) is set."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    names = sorted({c for v in cols.values() for c in v})
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "model"] + names)
        for i, d in enumerate(days):
            if d > HOLD or (rows_mask is not None and not rows_mask[i]):
                continue
            for model, v in cols.items():
                vals = [v[c][i] if c in v else np.nan for c in names]
                if all(not np.isfinite(x) for x in vals if isinstance(x, (float, np.floating))):
                    continue
                w.writerow([d.isoformat(), model] + ["" if (isinstance(x, (float, np.floating)) and not np.isfinite(x)) else
                                                     (round(float(x), 6) if isinstance(x, (float, np.floating)) else x) for x in vals])
