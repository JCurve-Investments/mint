"""Simulator no-look-ahead tests. Run: python3 -m pytest research/timemachine -q"""
import os, sys, copy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim


def _perturb(D, k):
    E = copy.copy(D)
    E.px = D.px.copy(); E.px[k + 1:] *= np.linspace(1.3, 0.6, len(E.px) - k - 1)
    E.ret_known = D.ret_known.copy(); idx = np.flatnonzero(D.decide)
    j = idx[idx > k]
    for a, b in zip(np.r_[idx[idx <= k][-1:], j[:-1]], j):
        E.ret_known[b] = E.px[b] / E.px[a] - 1
    return E


def test_future_prices_do_not_change_past_positions():
    for asset in ("btc", "gold"):
        D = sim.Data(asset)
        k = D.days.index(next(d for d in D.days if str(d) == "2022-06-15"))
        a, b = sim.benchmarks(D), sim.benchmarks(_perturb(D, k))
        for name in a:
            if name == "Exposure-matched hold":  # hindsight yardstick by design (uses the whole-period average exposure)
                continue
            assert np.allclose(a[name]["held"][: k + 1], b[name]["held"][: k + 1]), (asset, name)


def test_gold_fills_after_the_decision():
    D = sim.Data("gold")
    for d in np.flatnonzero(D.decide)[:-3]:
        e = D.exec_idx[d]
        assert e > d and D.close_date[e] > D.close_date[d]


def test_holdout_is_locked():
    try:
        sim.Data("btc", end="2025-08-01")
    except ValueError:
        return
    raise AssertionError("holdout should be locked")
