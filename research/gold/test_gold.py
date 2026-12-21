"""Leakage / holdout tests for the gold long-history study. Run: python3 -m pytest research/gold -q"""
import os, sys, copy, datetime as dt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import study_gold as sg
import pit, sim

LH = ["y_gold_fut_lh", "y_dxy_lh", "y_vix_lh", "y_irx_lh", "f_dfii10_lh", "c_gold_cot_legacy_lh"]
_D = {}


def D():
    if "d" not in _D:
        _D["d"] = sg.GoldLH()
    return _D["d"]


def test_lh_series_stop_before_holdout():
    for n in LH:
        rows = pit.series(n)
        assert rows and max(r["t"] for r in rows) < "2025-07-01", n
        assert max(r["available_at"] for r in rows) < "2025-07-02", n


def test_lh_availability_rules():
    for n in LH:
        for r in pit.series(n):
            t, a = pit.parse(r["t"]), pit.parse(r["available_at"])
            if n.startswith("y_"):
                assert a - t == dt.timedelta(days=1), (n, r["t"])
            elif n.startswith("f_"):
                assert a - t >= dt.timedelta(days=1, hours=22), (n, r["t"])
            else:  # COT: Tuesday position never usable before Saturday
                assert a - t >= dt.timedelta(days=4), (n, r["t"])
                if r["t"] < "2001-01-01":
                    assert a - t >= dt.timedelta(days=14)


def test_holdout_locked():
    for end in ("2025-07-01", "2026-01-01"):
        try:
            sg.GoldLH(end=end)
        except ValueError:
            continue
        raise AssertionError("GoldLH must refuse holdout dates")
    assert D().days[-1] <= dt.date(2025, 6, 30)


def test_matches_existing_gold_series():
    d = D()
    old = sim.Data("gold", start="2016-01-01")
    i0 = d.days.index(dt.date(2016, 1, 1))
    a, b = d.px[i0:], old.px
    assert len(a) == len(b) and np.allclose(a, b, equal_nan=True)
    assert np.array_equal(d.decide[i0 + 1:], old.decide[1:])


def test_gold_fills_after_decision():
    d = D()
    for i in np.flatnonzero(d.decide)[:-3]:
        e = d.exec_idx[i]
        assert e > i and d.close_date[e] > d.close_date[i]


def _perturb(d, k):
    e = copy.copy(d)
    e.px = d.px.copy()
    e.px[k + 1:] *= np.linspace(1.3, 0.6, len(e.px) - k - 1)
    e.ret_known = d.ret_known.copy()
    idx = np.flatnonzero(d.decide)
    j = idx[idx > k]
    for a, b in zip(np.r_[idx[idx <= k][-1:], j[:-1]], j):
        e.ret_known[b] = e.px[b] / e.px[a] - 1
    e.macro = {m: v.copy() for m, v in d.macro.items()}
    for m in e.macro:
        e.macro[m][k + 1:] = e.macro[m][k + 1:] * 1.7 + 0.3
    return e


def test_future_data_do_not_change_past_positions():
    d = D()
    for date in ("2008-10-15", "2013-04-10"):
        k = d.days.index(dt.date.fromisoformat(date))
        a, b = sg.strategies(d), sg.strategies(_perturb(d, k))
        for name in a:
            assert np.allclose(a[name][0][: k + 1], b[name][0][: k + 1]), (date, name)


def test_ten_month_uses_completed_months_only():
    d = D()
    s = sg.ten_month(d)
    k = d.days.index(dt.date(2011, 9, 1))
    e = copy.copy(d)
    e.px = d.px.copy()
    e.px[k + 1:] *= 0.5  # change prices after the decision day: the September signal must not change
    assert sg.ten_month(e)[k] == s[k]
