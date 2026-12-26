"""Finished forecast results are kept, and wrong or missing prices cannot decide one. Run: python test_forecast_results.py"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import forecast
import prices
import recover_results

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


def test_finished_result_is_not_spoiled_in_the_last_hours_of_the_price_file():
    kept = {"verdict": "hit", "final": True, "text": "kept", "start_price": 100.0}
    ev = event()
    ev["outcome"]["result"] = dict(kept)
    state = json.loads((Path(__file__).parent / "data" / "market.json").read_text(encoding="utf-8"))
    forecast.apply({"events": [ev]}, {"Gold": {"points": series(range(1, 721), lambda h: 105.0)}}, state, START + timedelta(hours=720), [])
    assert ev["outcome"]["result"] == kept


def saved(kind="recovered", **change):
    return {"id": "x", "kind": kind, "first_seen": START.isoformat(), "direction": "up", "forecast_made": "m", "made_after_event": False,
            "result": {"verdict": "hit", "final": True, "text": "t"}, "source": {"commit": "c", "saved": "s"}, **change}


def lost(verdict="no_price", final=False):
    ev = event()
    ev["prediction"]["forecast"]["made"] = "m"
    ev["outcome"] = {"effect": verdict, "result": {"verdict": verdict, "final": final, "text": ""}}
    return ev


def test_lost_result_comes_back_once_and_stays_apart():
    memory, now = {"events": [lost(), {**lost("miss", True), "id": "new"}]}, START + timedelta(days=40)
    assert recover_results.restore(memory, [saved()], now) == ["x"]
    first = json.dumps(memory)
    assert recover_results.restore(memory, [saved()], now + timedelta(hours=1)) == [] and json.dumps(memory) == first
    state = json.loads((Path(__file__).parent / "data" / "market.json").read_text(encoding="utf-8"))
    forecast.apply(memory, {"Gold": {"points": series(range(300, 960))}}, state, now, [])
    ev = memory["events"][0]
    assert ev["outcome"]["effect"] == "recovered" and ev["outcome"]["result"]["verdict"] == "hit"
    a = forecast.accuracy(memory["events"])
    assert (a["hit"], a["miss"]) == (0, 1) and a["recovered"]["total"] == 1 and a["recovered"]["made_at_the_time"]["hit"] == 1


def test_nothing_is_written_when_the_record_differs():
    for change in ({"first_seen": "other"}, {"direction": "down"}, {"forecast_made": "later"}, {"id": "unknown"}):
        assert recover_results.restore({"events": [lost()]}, [saved(**change)], START) == []
    assert recover_results.restore({"events": [lost("miss", True)]}, [saved()], START) == []


def test_spoiled_result_is_repaired_once():
    memory = {"events": [lost("miss", True)]}
    assert recover_results.restore(memory, [saved("repaired")], START) == ["x"]
    assert recover_results.restore(memory, [saved("repaired")], START) == []
    assert forecast.accuracy(memory["events"])["hit"] == 1


def test_single_false_price_is_dropped_and_a_real_jump_is_kept():
    assert len(prices.clean_points(series(range(5), lambda h: 1000.0 if h == 2 else 100.0))) == 4
    assert len(prices.clean_points(series(range(5), lambda h: 130.0 if h >= 2 else 100.0))) == 5


if __name__ == "__main__":
    tests = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for t in tests:
        t()
        print("PASS ", t.__name__)
    print(f"RESULT: {len(tests)} of {len(tests)} tests passed.")
