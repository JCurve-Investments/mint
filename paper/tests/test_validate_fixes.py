"""Reliability-check fixes: the cross-source price check compares only runs within 5 minutes of a reference point."""
import json
from datetime import datetime, timezone
from paper import validate


def _setup(tmp_path, mids_and_offsets_min):
    st = tmp_path / "paper" / "validation" / "state"; st.mkdir(parents=True)
    (tmp_path / "data").mkdir()
    t0 = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp() * 1000)
    (tmp_path / "data" / "price_history_bitcoin.json").write_text(json.dumps({"points": [[t0, 100.0], [t0 + 3600000, 110.0]]}))
    runs = [{"time": datetime.fromtimestamp((t0 + off * 60000) / 1000, timezone.utc).isoformat(), "market": {"Bitcoin": {"mid": mid}}}
            for mid, off in mids_and_offsets_min]
    return runs, {"state_dir": st}


def test_runs_far_from_a_reference_point_are_not_compared(tmp_path):
    # 30 min after the 100.0 point the market has moved to 105: a stale comparison would report a 5% 'error'
    runs, p = _setup(tmp_path, [(100.2, 2), (105.0, 30), (109.9, 58)])
    out = validate._cross_source(runs, p)["Bitcoin"]
    assert out["n"] == 2 and out["max_abs_pct"] < 0.3


def test_a_real_price_error_near_a_reference_point_is_caught(tmp_path):
    runs, p = _setup(tmp_path, [(103.0, 1)])
    assert validate._cross_source(runs, p)["Bitcoin"]["max_abs_pct"] > 1.5
