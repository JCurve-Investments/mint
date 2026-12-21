"""Carry stress properties (paper/btc_forward.py via research/forward/stress_carry.py). Paper only."""
import importlib.util
import json
from datetime import timedelta
from pathlib import Path

import pytest

from paper import btc_forward as bf

_spec = importlib.util.spec_from_file_location("stress_carry", Path(__file__).resolve().parents[2] / "research" / "forward" / "stress_carry.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)
s0 = S.T0 + timedelta(hours=2)


@pytest.mark.parametrize("total,hours", [(0.182, 24), (0.389, 24 * 7), (1.204, 24 * 30), (0.30, 1)])
def test_survives_development_period_worst_rallies(total, hours):
    down = [(s0 - timedelta(minutes=30), s0 + timedelta(hours=2))] if hours == 1 else ()
    r = S.run("x", S.ramp(s0, hours, total), hours=hours + 48, down=down)
    assert not r["liquidated"] and r["halted"] is None and r["emergency_reductions"] >= 1
    assert r["max_drawdown_pct"] > -2


def test_gap_beyond_collateral_is_liquidation_and_kill_with_deficit_owed():
    r = S.run("x", S.ramp(s0, 1, 0.40), hours=12, down=[(s0 - timedelta(minutes=30), s0 + timedelta(hours=2))])
    assert r["liquidated"] and "margin breach" in r["halted"] and r["hedge_btc_end"] == 0
    assert r["pnl"] < -100                                         # no bailout: penalty, fees and the deficit are paid


def test_funding_reversal_pays_then_exits():
    r = S.run("x", lambda t: S.P0, hours=24 * 10, funding=lambda t: S.F_IN if t < s0 else -0.188 / 8760)
    assert r["funding"] < 0 and not r["in_trade_at_end"] and r["hedge_btc_end"] == 0


def _in_trade(tmp, price):
    v = S.PathVenue(price)
    e = lambda: bf.Forward(S.CFG, v, tmp / "fw", tmp / "docs", sleep=lambda s: None)  # noqa: E731
    v.now = S.T0 - timedelta(hours=1)
    e().run(v.now)
    v.now = S.T0
    return v, e, e().run(S.T0)


def test_spot_gains_never_count_as_margin(tmp_path):
    v, e, st = _in_trade(tmp_path, S.ramp(s0, 1, 0.10))
    bc = st["pf"]["BC"]
    assert bc["in_trade"] and 0.32 < bf.margin_ratio(bc, S.P0) < 0.34
    t = s0 + timedelta(hours=1)
    v.now = t
    bc = e().run(t)["pf"]["BC"]
    p = S.P0 * 1.10
    spot_gain = bc["spot_qty"] * p - bc["spot_qty"] * S.P0
    assert spot_gain > 700                                        # large unrealised spot gain...
    assert bf.margin_ratio(bc, p) == pytest.approx(bc["cash"] / (-bc["perp_qty"] * p))   # ...is not in the margin ratio
    assert bf.margin_ratio(bc, p) < 0.25


def test_transfers_take_the_delay_and_do_not_count_in_flight(tmp_path):
    v, e, st = _in_trade(tmp_path, S.ramp(s0, 1, -0.30))          # crash: short gains, futures wallet swells
    t = s0 + timedelta(hours=1)
    v.now = t
    bc = e().run(t)["pf"]["BC"]
    assert bc["transfers"] and bc["transfers"][0]["to"] == "spot"
    amt = bc["transfers"][0]["amount"]
    assert bf.margin_ratio(bc, v.price(t)) == pytest.approx(1 / 3, abs=0.01)   # money in flight left the futures wallet
    before = bc["spot_cash"]
    t2 = t + timedelta(minutes=30)
    v.now = t2
    bc = e().run(t2)["pf"]["BC"]
    assert bc["spot_cash"] == pytest.approx(before) and bc["transfers"]         # not arrived after 30 minutes
    t3 = t + timedelta(minutes=65)
    v.now = t3
    bc = e().run(t3)["pf"]["BC"]
    assert not bc["transfers"] and bc["spot_cash"] == pytest.approx(before + amt)


def test_spot_fills_are_labelled_estimates(tmp_path):
    v, e, st = _in_trade(tmp_path, lambda t: S.P0)
    recs = [json.loads(x) for x in (tmp_path / "fw" / "ledger.jsonl").read_text().splitlines()]
    spot = [f for r in recs for f in r.get("fills", []) if f["leg"] == "spot"]
    assert spot and all(f["price_estimated"] for f in spot)
    page = json.loads((tmp_path / "docs" / "forward.json").read_text())
    assert any("ESTIMATES" in x for x in page["limits"]) and any("counterparty" in x for x in page["limits"])
    assert "ESTIMATE" in page["rules"]["carry"]["spot_price"]
