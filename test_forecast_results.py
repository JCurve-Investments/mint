"""Finished forecast results are kept, and wrong or missing prices cannot decide one. Run: python test_forecast_results.py"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import forecast
import prices

START = datetime(2026, 12, 1, tzinfo=timezone.utc)


def event(window=24):
    return {"id": "x", "asset": "Gold", "state": "alerted", "first_seen": START.isoformat(), "outcome": {}, "prediction": {
        "direction": "up", "forecast": {"version": forecast.VERSION, "mid": 2.0, "window_hours": window, "threshold": 2.0, "low": 1.0, "high": 3.0, "floor": 0.5}}}


def series(hours, price=lambda h: 100.0):
    return [[int((START + timedelta(hours=h)).timestamp() * 1000), price(h)] for h in hours]


def judge(points, hour):
    r = forecast.judge(event(), points, START + timedelta(hours=hour))
    return r["verdict"], r["final"]


def test_window_with_all_prices_is_finished():
    assert judge(series(range(30)), 25) == ("no_clear_move", True)


def test_missing_prices_wait_three_days():
    assert judge(series(range(11)), 26) == ("tracking", False)
    assert judge(series(range(11)), 97) == ("no_clear_move", True)


def test_window_that_ends_in_a_closed_market_is_finished_at_the_reopening():
    assert judge(series([*range(11), 40, 41]), 42) == ("no_clear_move", True)


def test_zero_start_price_is_no_price():
    assert judge(series(range(30), lambda h: 0.0 if h == 0 else 100.0), 25) == ("no_price", False)


def test_finished_result_survives_when_the_price_file_moves_on():
    kept = {"verdict": "hit", "final": True, "text": "kept"}
    ev = event()
    ev["outcome"]["result"] = dict(kept)
    state = json.loads((Path(__file__).parent / "data" / "market.json").read_text(encoding="utf-8"))
    forecast.apply({"events": [ev]}, {"Gold": {"points": series(range(700, 760))}}, state, START + timedelta(hours=760), [])
    assert ev["outcome"]["result"] == kept


def test_single_false_price_is_dropped_and_a_real_jump_is_kept():
    assert len(prices.clean_points(series(range(5), lambda h: 1000.0 if h == 2 else 100.0))) == 4
    assert len(prices.clean_points(series(range(5), lambda h: 130.0 if h >= 2 else 100.0))) == 5


if __name__ == "__main__":
    tests = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for t in tests:
        t()
        print("PASS ", t.__name__)
    print(f"RESULT: {len(tests)} of {len(tests)} tests passed.")
