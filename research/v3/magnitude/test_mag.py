"""Leakage tests for MAG-1: forecasts made before a cut date must not change when later data is removed."""
import os, sys, datetime as dt
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mag  # noqa: E402


def _forecasts(asset, end):
    old = mag.END
    mag.END = end
    try:
        R = mag.Rows(asset)
        out = {}
        for h in (1, 5):
            M = mag.m1(R, h)
            E = mag.add_event(R, h, mag.m1(R, 1), M) if h == 1 else M
            out[h] = {d: (M["q"][i].copy(), M["aq"][i].copy(), E["q"][i].copy()) for i, d in enumerate(R.day)}
        return out
    finally:
        mag.END = old


def _check(asset):
    full = _forecasts(asset, "2025-06-30")
    cut = _forecasts(asset, "2022-12-31")
    n = 0
    for h in (1, 5):
        for d, v in cut[h].items():
            if d > dt.date(2022, 11, 30) or not np.all(np.isfinite(v[0])):
                continue
            for a, b in zip(v, full[h][d]):
                assert np.allclose(a, b, equal_nan=True), (asset, h, d)
            n += 1
    assert n > 500


def test_no_lookahead_btc():
    _check("btc")


def test_no_lookahead_gold():
    _check("gold")


def test_holdout_locked():
    old = mag.END
    mag.END = "2025-07-15"
    try:
        mag.Rows("btc")
        raise AssertionError("holdout not locked")
    except ValueError:
        pass
    finally:
        mag.END = old


def test_lh_sample_stops_2014():
    R = mag.RowsLH()
    assert max(R.cd) <= "2014-01-31"
