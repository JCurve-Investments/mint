"""Shared helpers for Track A. Imports MINT research code read-only; development data only (sim.Data enforces it)."""
import os, sys, math, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
for p in ("research/timemachine", "research/v2/p1", "research/v2/p2", "research/v3/unified"):
    sys.path.insert(0, os.path.join(ROOT, p))
import sim, phase2, u3, common as C  # noqa: E402

def load(asset, stress=1.0):
    D = sim.Data(asset, start=u3.START[asset])
    if stress != 1.0:
        D.cfg = dict(D.cfg, fee=D.cfg["fee"] * stress, slip=D.cfg["slip"] * stress, vol_slip=D.cfg["vol_slip"] * stress)
    hmap, sess = phase2.v2_session_variance(asset, ["V2"])
    return D, phase2.panel_vol(D, asset, hmap, sess)

class Setup:
    """Everything u3.ml_positions uses internally, exposed: training rows, labels, known clock, refit days."""
    def __init__(s, asset, stress=1.0, frozen=False):
        s.asset = asset; s.D, s.hvol = D, _ = load(asset, stress)
        s.w_ml, info = u3.ml_positions(D, s.hvol, frozen=frozen); s.p = info["prob"]; s.info = info
        s.ids, s.X = u3.ml_features(D, s.hvol)
        s.base = u3.base_signal(D); s.size = np.nan_to_num(sim.vol_scale(D, u3.TARGET[asset]))
        s.idx = np.flatnonzero(D.decide); L = D.cfg["lag"]
        s.c = 2 * (D.cfg["fee"] + D.cfg["slip"]); s.f = u3.fwd_returns(D, 21)
        s.y = np.where(np.isnan(s.f), np.nan, (s.f - s.c > 0).astype(float))
        s.known = np.full(len(D.days), 10 ** 9)
        m = np.arange(len(s.idx) - 21 - L); s.known[s.idx[m]] = s.idx[m + 21 + L]
        s.rows = np.flatnonzero(D.decide & (s.base > 0) & np.isfinite(s.X).all(1) & np.isfinite(s.y))
        s.vol21 = u3.ewma_vol(D) / math.sqrt(D.cfg["ppy"]) * math.sqrt(21)
        s.cut = next(i for i, d in enumerate(D.days) if d >= sim.DEV[0]); s.frozen = frozen
        s.i0, s.i1 = phase2.window(D)
    def refit_map(s):
        """[(day index, training rows)] : for each decision day the rows of the refit in force (same clock as u3)."""
        out, last, tr = {}, None, None
        for i in s.idx:
            if s.frozen:
                if i < s.cut: continue
                if tr is None: tr = s.rows[s.known[s.rows] <= s.cut]
            else:
                k = (s.D.days[i].year, s.D.days[i].month)
                if k != last:
                    last = k; t = s.rows[s.known[s.rows] <= i]
                    if len(t) >= 400: tr = t
            if tr is not None: out[i] = tr
        return out
    def payoffs(s, est=np.mean, scaled=False, window_days=None):
        """Walk-forward W, L arrays (positive numbers) from labels known at the refit in force."""
        n = len(s.D.days); W = np.full(n, np.nan); L = np.full(n, np.nan); cache = {}
        x = s.f / s.vol21 if scaled else s.f
        for i, tr in s.refit_map().items():
            if id(tr) not in cache:
                t = tr if window_days is None else tr[tr >= i - window_days]
                cache[id(tr)] = (est(x[t][s.y[t] == 1]), -est(x[t][s.y[t] == 0]))
            W[i], L[i] = cache[id(tr)]
        return (W * s.vol21, L * s.vol21) if scaled else (W, L)
    def weights(s, keep):
        """keep: bool array; days without p are taken, as in u3."""
        return s.base * np.where(np.isfinite(s.p), keep, True) * s.size
    def run(s, w): return sim.run(s.D, w, band=0.1)
