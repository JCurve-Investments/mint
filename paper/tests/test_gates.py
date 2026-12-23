"""Gate study: rules, no look-ahead, the standard hypothetical trade, and that it is strictly read-only."""
import hashlib
import json
import math
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from paper import gates

T0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)


class FakeVenue:
    """Serves Kraken-style candle pages from a price function price(epoch_s)."""
    def __init__(self, price, wick=0.0):
        self.price, self.wick, self.calls = price, wick, 0

    def get(self, url):
        self.calls += 1
        m = re.search(r"/(\w+)/(PF_\w+)/(1m|1h)\?from=(\d+)&to=(\d+)", url)
        step = 60 if m.group(3) == "1m" else 3600
        frm, to = int(m.group(4)), int(m.group(5))
        t = frm - frm % step
        out = []
        while t < to and len(out) < 2000:
            o, c = self.price(t), self.price(t + step - 1)
            out.append({"time": t * 1000, "open": o, "close": c, "high": max(o, c) * (1 + self.wick), "low": min(o, c) * (1 - self.wick)})
            t += step
        return {"candles": out, "more_candles": t < to}


def wave(t):                      # gentle noise so volatility is defined, plus a flat level of 100
    return 100 * (1 + 0.002 * math.sin(t / 3600))


def event(eid="BTC-1", asset="Bitcoin", direction="up", mid=1.0, window=4, title="Fed signals cut", factor="G2",
          made=T0, news=None, state="alerted", prob=0.6):
    return {"id": eid, "asset": asset, "factor": factor, "title": title, "state": state,
            "earliest_report": (news or made).isoformat(), "first_seen": made.isoformat(), "sources": [{"organisation": "Reuters"}],
            "prediction": {"direction": direction, "forecast": {"made": made.isoformat(), "mid": mid if direction == "up" else -mid,
                                                                  "window_hours": window, "probability": prob}}}


def rec(ev, price=wave, cal=(), now=None, wick=0.0):
    p = ev["prediction"]
    return gates.build_record(ev, p, p["forecast"], datetime.fromisoformat(ev["prediction"]["forecast"]["made"]),
                              FakeVenue(price, wick), list(cal), now or T0 + timedelta(days=2))


def test_relevance_rules():
    assert gates.relevance("Gold hits three-week high as yields fall", "G2")[0] is False
    assert gates.relevance("Gold's 2027 Outlook: upside outweighs risks", "G1")[0] is False
    assert gates.relevance("Baltimore sues two Bitcoin ATM firms", "B1")[0] is False
    assert gates.relevance("Exchange halts withdrawals after $1.2 billion hack", "B2")[0] is True
    assert gates.relevance("Fed signals December cut", "G2")[0] is True


def test_no_lookahead_features_ignore_the_future():
    ev = event()
    a = rec(ev)
    b = rec(ev, price=lambda t: wave(t) if t < T0.timestamp() else wave(t) * 1.5)   # same past, very different future
    assert a["features"] == b["features"] and a["gates"] == b["gates"] and a["ex_ante_ev_pct"] == b["ex_ante_ev_pct"]
    assert a["trade"] != b["trade"]


def test_long_target_and_short_stop():
    up = lambda t: wave(t) if t < T0.timestamp() + 600 else 100 * 1.02      # jumps 2% ten minutes in
    r = rec(event(mid=1.0), price=up)
    assert r["trade"]["exit_reason"] == "target" and abs(r["trade"]["gross_pct"] - 1.0) < 1e-6
    assert abs(r["trade"]["net_pct"] - (1.0 - gates.ROUND_TRIP_COST_PCT)) < 1e-6
    s = rec(event(direction="down", mid=1.0), price=up)
    assert s["trade"]["exit_reason"] == "stop" and s["trade"]["gross_pct"] < 0


def test_stop_checked_before_target_in_the_same_candle():
    r = rec(event(mid=0.5), price=lambda t: 100.0 if t < T0.timestamp() + 600 else 100.0, wick=0.02)
    assert r["trade"]["exit_reason"] == "stop"


def test_fresh_gate_uses_news_age_and_move_already_done():
    old = rec(event(news=T0 - timedelta(hours=3)))
    assert old["gates"]["fresh"] is False and old["features"]["news_age_min"] == 180
    ran = rec(event(news=T0 - timedelta(minutes=30), mid=1.0), price=lambda t: wave(t) if t < T0.timestamp() - 1800 else wave(t) * 1.01)
    assert ran["features"]["done_before_pct"] > 0.5 and ran["gates"]["fresh"] is False
    assert rec(event(news=T0 - timedelta(minutes=20)))["gates"]["fresh"] is True


def test_calendar_gate():
    release = (T0 + timedelta(minutes=20)).timestamp()
    assert rec(event(), cal=[release])["gates"]["calendar"] is False
    assert rec(event(), cal=[(T0 - timedelta(minutes=20)).timestamp()])["gates"]["calendar"] is True


def test_calendar_file_times(tmp_path):
    p = tmp_path / "cal.json"
    p.write_text(json.dumps({"events": [{"date": "2026-12-09", "event": "Fed interest-rate decision"}, {"date": "2026-12-04", "event": "US jobs report"}]}))
    ts = gates.calendar_times(p)
    assert datetime.fromtimestamp(ts[0], timezone.utc).hour == 13 and datetime.fromtimestamp(ts[1], timezone.utc).hour == 19   # 08:30 and 14:00 New York (EST)


def _setup(tmp_path, evs):
    (tmp_path / "ledger").mkdir()
    (tmp_path / "ledger" / "2026-12-01.jsonl").write_text(json.dumps({"type": "trade", "portfolio": "A", "event_id": "BTC-1", "net_pnl": -12.5}) + "\n")
    (tmp_path / "seen.json").write_text(json.dumps({"events": evs}))
    (tmp_path / "cal.json").write_text(json.dumps({"events": []}))


def _run(tmp_path, now):
    gates.run(tmp_path / "seen.json", tmp_path / "docs", tmp_path / "journal", tmp_path / "ledger", FakeVenue(wave), tmp_path / "cal.json", now=now)


def test_run_is_read_only_and_records_every_forecast(tmp_path):
    evs = [event("BTC-1"), event("GOLD-1", asset="Gold", direction="down", state="context"),
           event("BTC-LATE", made=T0 + timedelta(hours=30))]                       # window not over yet: skipped
    _setup(tmp_path, evs)
    h = lambda: hashlib.sha256((tmp_path / "ledger" / "2026-12-01.jsonl").read_bytes() + (tmp_path / "seen.json").read_bytes()).hexdigest()
    before = h()
    _run(tmp_path, T0 + timedelta(hours=30, minutes=5))
    assert h() == before
    J = json.loads((tmp_path / "journal" / "opportunities.json").read_text())
    assert set(J["items"]) == {"BTC-1", "GOLD-1"}                                    # alerted AND context forecasts, taken or not
    assert J["items"]["BTC-1"]["traded_by"] == {"A": -12.5} and J["items"]["GOLD-1"]["traded_by"] == {}
    inc = J["inception"]
    _run(tmp_path, T0 + timedelta(days=3))
    J2 = json.loads((tmp_path / "journal" / "opportunities.json").read_text())
    assert J2["inception"] == inc and set(J2["items"]) == {"BTC-1", "GOLD-1", "BTC-LATE"}
    assert J2["items"]["BTC-1"] == J["items"]["BTC-1"]                               # a record never changes once written
    G = json.loads((tmp_path / "docs" / "gates.json").read_text())
    assert len(G["history"]["sets"]) == 15 and G["rules"] == gates.RULES_HASH
    assert all(s["status"].startswith("history only") for s in G["history"]["sets"])


def test_fresh_needs_enough_data_before_any_claim(tmp_path):
    evs = [event(f"BTC-{i}", made=T0 + timedelta(hours=3 * i)) for i in range(6)]
    _setup(tmp_path, evs)
    gates.run(tmp_path / "seen.json", tmp_path / "docs", tmp_path / "journal", tmp_path / "ledger", FakeVenue(wave), tmp_path / "cal.json", now=T0 - timedelta(hours=1))
    _run(tmp_path, T0 + timedelta(days=3))
    G = json.loads((tmp_path / "docs" / "gates.json").read_text())
    assert G["fresh"]["all"]["n"] == 6
    assert all(s["status"].startswith("collecting") for s in G["fresh"]["sets"])


def test_holm_is_monotone_and_never_below_raw():
    rows = []
    for i in range(40):
        rows.append({"id": f"x{i}", "asset": "Bitcoin", "made": (T0 + timedelta(hours=3 * i)).isoformat(),
                     "gates": {"fresh": i % 2 == 0, "above_noise": i % 3 == 0, "relevant": True, "calendar": i % 5 != 0},
                     "trade": {"net_pct": (1.0 if i % 2 == 0 else -1.0), "beyond_noise": False, "move_to_window_end_pct": 0.1}})
    ev = gates.evaluate(rows)
    s = [x for x in ev["sets"] if x.get("p_vs_random") is not None]
    assert all(x["p_holm"] >= x["p_vs_random"] for x in s)
    fresh_only = next(x for x in ev["sets"] if x["gates"] == ["fresh"])
    assert fresh_only["accepted"]["mean_net_pct"] == 1.0 and fresh_only["diff_ci95"][0] > 0


def test_records_downside_and_stop_without_target():
    up = lambda t: wave(t) if t < T0.timestamp() + 600 else 100 * 1.02      # +2% ten minutes in, held to the end
    r = rec(event(mid=1.0), price=up)["trade"]
    assert r["exit_reason"] == "target"                                     # the standard trade takes +1%
    assert abs(r["stop_no_target_net_pct"] - (r["move_to_window_end_pct"] - gates.ROUND_TRIP_COST_PCT)) < 1e-6   # R5 keeps the +2%
    assert r["worst_against_to_end_pct"] <= 0
    s = rec(event(direction="down", mid=1.0), price=up)["trade"]
    assert abs(s["stop_no_target_net_pct"] - (-s["stop_pct"] - gates.ROUND_TRIP_COST_PCT)) < 1e-6        # R5 is stopped like the standard trade
    assert s["worst_against_to_end_pct"] <= -1.5                        # about -2% from an entry near 100


def _late_report_event():
    """Forecast made at T0 from one report 20 minutes old. Two hours later MINT finds an older report by another outlet."""
    ev = event(news=T0 - timedelta(hours=5))
    ev["sources"] = [{"organisation": "Reuters", "published": (T0 - timedelta(minutes=20)).isoformat(), "found_at": (T0 - timedelta(minutes=5)).isoformat()},
                     {"organisation": "CNBC", "published": (T0 - timedelta(hours=5)).isoformat(), "found_at": (T0 + timedelta(hours=2)).isoformat()}]
    ev["first_seen"] = (T0 - timedelta(minutes=5)).isoformat()
    return ev


def test_facts_found_after_the_forecast_are_left_out():
    from paper import signals
    ev = _late_report_event()
    r = rec(ev)
    assert r["sources"] == 1 == signals.to_signal(ev, T0 + timedelta(days=2))["sources"]        # same count as the live strategies
    assert r["features"]["news_age_min"] == 20 and r["gates"]["fresh"] is True
    ev["sources"][0]["found_at"] = (T0 + timedelta(hours=1)).isoformat()                         # nothing known: MINT's own first sight
    assert rec(ev)["features"]["news_age_min"] == 5 and rec(ev)["sources"] == 1


def test_old_records_are_corrected_openly_and_only_once(tmp_path):
    _setup(tmp_path, [_late_report_event()])
    _run(tmp_path, T0 + timedelta(days=2))
    path = tmp_path / "journal" / "opportunities.json"
    J = json.loads(path.read_text())
    good = json.loads(json.dumps(J["items"]["BTC-1"]))
    r = J["items"]["BTC-1"]                                                                       # as the old code wrote it
    r["sources"], r["features"]["news_age_min"], r["gates"]["fresh"], r["passes_all"] = 2, 300.0, False, False
    del r["facts"]
    path.write_text(json.dumps(J))
    _run(tmp_path, T0 + timedelta(days=3))
    new = json.loads(path.read_text())["items"]["BTC-1"]
    first = new.pop("first_recorded")
    assert first["sources"] == 2 and first["news_age_min"] == 300.0 and first["fresh"] is False
    assert new == good
    before = path.read_bytes()
    _run(tmp_path, T0 + timedelta(days=4))
    assert path.read_bytes() == before


def test_archived_forecasts_are_scored_once(tmp_path):
    _setup(tmp_path, [event("BTC-1")])
    (tmp_path / "forecast_archive.json").write_text(json.dumps({"events": [event("BTC-2", direction="down"), event("BTC-1", direction="down")]}))
    _run(tmp_path, T0 + timedelta(days=2))
    J = json.loads((tmp_path / "journal" / "opportunities.json").read_text())
    assert set(J["items"]) == {"BTC-1", "BTC-2"} and J["items"]["BTC-1"]["direction"] == "up"     # the live copy wins
