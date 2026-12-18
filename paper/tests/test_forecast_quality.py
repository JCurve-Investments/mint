"""Tests for the read-only forecast-quality tracker (paper/forecast_quality.py). Offline, synthetic events.
Run:  python -m pytest paper/tests/test_forecast_quality.py -q"""

import hashlib
import json
from datetime import datetime, timedelta, timezone

from paper import forecast_quality as fq

NOW = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)


def event(i, when, direction="down", verdict="hit", asset="Bitcoin", prob=0.6, note="", final=True, delay=0.2, conf="high"):
    return {"id": f"E{i}", "asset": asset, "state": "alerted", "first_seen": when.isoformat(),
            "prediction": {"direction": direction, "votes": {"up": 0, "down": 1} if direction == "down" else {"up": 1, "down": 0},
                           "forecast": {"probability": prob, "note": note}},
            "analysis": {"confidence": conf, "direction": direction},
            "outcome": {"delay_hours": delay, "result": {"verdict": verdict, "final": final}}}


def setup(tmp_path, events):
    src = tmp_path / "data" / "seen_events.json"
    src.parent.mkdir(parents=True)
    src.write_text(json.dumps({"events": events}), encoding="utf-8")
    docs, state = tmp_path / "docs", tmp_path / "state"
    return src, docs, state


def test_only_live_decisive_forecasts_count(tmp_path):
    ev = [event(1, NOW + timedelta(hours=1)), event(2, NOW + timedelta(hours=2), verdict="miss"),
          event(3, NOW + timedelta(hours=3), verdict="partial"),                       # not decisive
          event(4, NOW + timedelta(hours=4), verdict="no_clear_move"),                 # not decisive
          event(5, NOW + timedelta(hours=5), note="made after the event (re-judged"),  # retrospective: never counted
          event(6, NOW + timedelta(hours=6), final=False)]                              # not finished
    src, docs, state = setup(tmp_path, ev)
    out = fq.run(src, docs, state, now=NOW)
    assert out["fresh"]["overall"]["n"] == 2 and out["fresh"]["overall"]["hit_rate"] == 0.5


def test_forward_only_history_is_separate_and_inception_never_moves(tmp_path):
    ev = [event(1, NOW - timedelta(days=3)), event(2, NOW + timedelta(hours=1), verdict="miss")]
    src, docs, state = setup(tmp_path, ev)
    out = fq.run(src, docs, state, now=NOW)
    assert out["fresh"]["overall"]["n"] == 1 and out["history_in_sample_reference"]["overall"]["n"] == 1
    again = fq.run(src, docs, state, now=NOW + timedelta(days=9))
    assert again["inception"] == out["inception"]


def test_baselines_and_bias_are_reported(tmp_path):
    ev = [event(i, NOW + timedelta(hours=i), direction="down", verdict="hit" if i % 2 else "miss") for i in range(1, 21)]
    src, docs, state = setup(tmp_path, ev)
    o = fq.run(src, docs, state, now=NOW)["fresh"]["overall"]
    assert o["says_down_share"] == 1.0 and o["hit_rate"] == 0.5
    assert o["always_down_hit_rate"] == 0.5 and o["always_up_hit_rate"] == 0.5
    assert 0 <= o["p_beat_chance"] <= 1 and "chance" in o


def test_a_perfect_forecaster_beats_chance_a_constant_one_does_not(tmp_path):
    ev = []
    for i in range(1, 41):                       # the market goes up in odd events, down in even; MINT always says down
        up = i % 2
        ev.append(event(i, NOW + timedelta(hours=i), direction="down", verdict="miss" if up else "hit"))
    src, docs, state = setup(tmp_path, ev)
    o = fq.run(src, docs, state, now=NOW)["fresh"]["overall"]
    assert o["hit_rate"] == 0.5 and o["p_beat_chance"] > 0.2          # saying 'down' always is no skill
    ev2 = []
    for i in range(1, 41):                       # MINT alternates and is always right
        d = "up" if i % 2 else "down"
        ev2.append(event(i, NOW + timedelta(hours=i), direction=d, verdict="hit"))
    src2, docs2, state2 = setup(tmp_path / "b", ev2)
    o2 = fq.run(src2, docs2, state2, now=NOW)["fresh"]["overall"]
    assert o2["hit_rate"] == 1.0 and o2["p_beat_chance"] < 0.05


def test_read_only_idempotent_and_never_a_verdict(tmp_path):
    ev = [event(i, NOW + timedelta(hours=i), verdict="hit" if i % 3 else "miss") for i in range(1, 25)]
    src, docs, state = setup(tmp_path, ev)
    before = hashlib.md5(src.read_bytes()).hexdigest()
    first = fq.run(src, docs, state, now=NOW)
    page = (docs / "forecast_quality.json").read_bytes()
    second = fq.run(src, docs, state, now=NOW + timedelta(minutes=5))
    assert (docs / "forecast_quality.json").read_bytes() == page and second["updated"] == first["updated"]   # no rewrite
    assert hashlib.md5(src.read_bytes()).hexdigest() == before                                                # source untouched
    assert not any("pass" in k.lower() or "verdict" in k.lower() for k in first)
    assert set(first["fresh"]["components"]) >= {"final forecast", "past-event votes", "AI direction", "always down"}


def test_tolerates_empty_and_missing_pieces(tmp_path):
    ev = [{"id": "x", "asset": "Gold", "first_seen": NOW.isoformat(), "state": "context"}]
    src, docs, state = setup(tmp_path, ev)
    out = fq.run(src, docs, state, now=NOW)
    assert out["fresh"]["overall"]["n"] == 0
