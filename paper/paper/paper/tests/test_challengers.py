"""Tests for the challenger variants (paper/challengers.py). Offline: synthetic trades and candles, no network.
Run:  python -m pytest paper/tests/test_challengers.py -q"""

import hashlib
import json
from datetime import datetime, timedelta, timezone

import pytest

from paper import challengers as ch

T0 = datetime(2026, 12, 20, 10, 0, 7, tzinfo=timezone.utc)
ENTRY = 100.0


def candle(minute, o, h, l, c):
    return (T0.replace(second=0, microsecond=0) + timedelta(minutes=minute), o, h, l, c)


def flat(minutes, price=ENTRY):
    return [candle(m, price, price, price, price) for m in range(minutes)]


def trade(side=1, prob=0.70, tid="t1", pf="A", event="EV1", start=T0, window=60, stop=None, target=None):
    stop = stop if stop is not None else ENTRY - side * 2.0
    target = target if target is not None else ENTRY + side * 4.0
    return {"type": "trade", "id": tid, "portfolio": pf, "event_id": event, "side": side, "symbol": "PF_XBTUSD",
            "entry_time": start.isoformat(), "expiry": (start + timedelta(minutes=window)).isoformat(),
            "exit_time": (start + timedelta(minutes=window, seconds=5)).isoformat(), "entry_price": ENTRY,
            "stop": stop, "target": target, "qty": 10.0, "entry_fee": 10.0 * ENTRY * 0.0005, "funding": 0.0,
            "net_pnl": -1.0, "exit_reason": "stop", "probability": prob, "control": False}


def opened(t, equity=10_000.0):
    return {"type": "open", "id": "o" + t["id"], "portfolio": t["portfolio"], "event_id": t["event_id"],
            "entry_time": t["entry_time"], "equity_at_open": equity}


def covered(extra, minutes=70, tail=None):
    """Candles from the entry minute through expiry + 2 minutes, with `extra` {minute: candle} overrides.
    tail=(from_minute, price) holds every later minute flat at that price (instead of at the entry price)."""
    cs = flat(minutes)
    if tail:
        for m in range(tail[0], minutes):
            cs[m] = candle(m, tail[1], tail[1], tail[1], tail[1])
    for m, c in extra.items():
        cs[m] = candle(m, *c)
    return cs


# ---- simulate(): the exit rules -------------------------------------------------------------------------------------
def test_target_hit_long():
    t = trade()
    r = ch.simulate(t, covered({10: (100, 104.5, 100, 104)}), be=False, qty=10.0)
    assert r["reason"] == "target"
    assert r["exit_price"] == pytest.approx(104.0 * (1 - ch.EXTRA_SLIP))
    gross = (r["exit_price"] - ENTRY) * 10
    fees = 10 * ENTRY * 0.0005 + 10 * r["exit_price"] * 0.0005
    assert r["net"] == pytest.approx(gross - fees)


def test_stop_beats_target_in_the_same_candle():
    r = ch.simulate(trade(), covered({10: (100, 105, 97, 100)}), be=False, qty=10.0)
    assert r["reason"] == "stop"


def test_gap_through_stop_fills_at_the_open_not_the_stop():
    r = ch.simulate(trade(), covered({10: (95, 96, 94, 95)}), be=False, qty=10.0)
    assert r["reason"] == "stop"
    assert r["exit_price"] == pytest.approx(95 * (1 - ch.EXTRA_SLIP))


def test_short_side_mirrors_long():
    t = trade(side=-1)
    r = ch.simulate(t, covered({10: (100, 100, 95.5, 96)}), be=False, qty=10.0)
    assert r["reason"] == "target" and r["net"] > 0
    r2 = ch.simulate(t, covered({10: (100, 103, 100, 102)}), be=False, qty=10.0)
    assert r2["reason"] == "stop" and r2["net"] < 0


def test_entry_candle_is_ignored():
    r = ch.simulate(trade(), covered({0: (100, 110, 90, 100)}), be=False, qty=10.0)
    assert r["reason"] == "time"                        # a wild entry candle changes nothing


def test_breakeven_turns_a_retrace_loss_into_a_small_cost():
    # price reaches half-way to target (102), then falls back through entry and on to the original stop
    path = {5: (100, 102.5, 100, 102), 8: (102, 102, 99.9, 100), 12: (100, 100, 97, 97)}
    plain = ch.simulate(trade(), covered(path), be=False, qty=10.0)
    safe = ch.simulate(trade(), covered(path), be=True, qty=10.0)
    assert plain["reason"] == "stop" and plain["net"] < -15
    assert safe["reason"] == "breakeven stop" and -5 < safe["net"] < 0       # only costs, not the full stop loss


def test_breakeven_has_no_lookahead_in_its_own_candle():
    # the candle that reaches half-way also dips below entry but stays above the ORIGINAL stop: no exit that candle
    path = {5: (100, 102.5, 99.5, 101)}
    r = ch.simulate(trade(), covered(path, tail=(6, 101.0)), be=True, qty=10.0)
    assert r["reason"] == "time"


def test_breakeven_does_not_hurt_a_trade_that_runs_to_target():
    path = {5: (100, 102.5, 100.2, 102), 9: (102, 104.2, 102, 104)}
    r = ch.simulate(trade(), covered(path, tail=(6, 102.0)), be=True, qty=10.0)
    assert r["reason"] == "target"


def test_time_exit_waits_for_real_data_never_invents_a_price():
    short = covered({}, minutes=61)                      # ends before expiry + 2 minutes
    assert ch.simulate(trade(), short, be=False, qty=10.0) is None


def test_missing_entry_candle_returns_none():
    assert ch.simulate(trade(), flat(70)[1:], be=False, qty=10.0) is None


# ---- run(): the experiment as a whole -------------------------------------------------------------------------------
class FakeVenue:
    def __init__(self, cs):
        self.cs, self.calls = cs, 0

    def candles(self, symbol, resolution, start, end):
        self.calls += 1
        return [c for c in self.cs if start <= c[0] < end]


def make_ledger(tmp_path, trades):
    led = tmp_path / "validation" / "ledger"
    led.mkdir(parents=True)
    with open(led / "2026-12-20.jsonl", "w", encoding="utf-8") as f:
        for t in trades:
            f.write(json.dumps(t) + "\n")
            f.write(json.dumps(opened(t)) + "\n")
    return led


def digest(folder):
    return {p.name: hashlib.md5(p.read_bytes()).hexdigest() for p in sorted(folder.glob("*"))}


def test_run_is_forward_only_idempotent_and_read_only(tmp_path):
    t_old = trade(tid="old", event="EV0", start=T0 - timedelta(days=1))
    t_new = trade(tid="new", event="EV1", start=T0 + timedelta(hours=1))
    cs = covered({}, minutes=70) + [candle(m, 100, 100, 100, 100) for m in range(1440, 1500)]
    cs += [(T0.replace(second=0, microsecond=0) + timedelta(hours=1, minutes=m), 100, 100, 100, 100) for m in range(70)]
    cs += [(T0.replace(second=0, microsecond=0) - timedelta(days=1) + timedelta(minutes=m), 100, 100, 100, 100) for m in range(70)]
    led = make_ledger(tmp_path, [t_old, t_new])
    docs = tmp_path / "docs"
    docs.mkdir()
    before = digest(led)
    now = T0 + timedelta(minutes=30)                     # inception is set to this moment on the first run
    ch.run(led, docs, FakeVenue(cs), now=now)
    inc = json.loads((tmp_path / "validation" / "challengers" / "inception.json").read_text())["inception"]
    assert inc.startswith("2026-12-20T10:30")
    res = [json.loads(x) for x in (tmp_path / "validation" / "challengers" / "results.jsonl").read_text().splitlines()]
    assert {r["trade_id"] for r in res} == {"new"}       # the trade opened before inception is never counted
    assert digest(led) == before                         # the ledger (and so the original trial) is untouched
    # second run: nothing changes, and no market data is fetched again
    snap = digest(tmp_path / "validation" / "challengers")
    v = FakeVenue(cs)
    ch.run(led, docs, v, now=now + timedelta(minutes=5))
    assert digest(tmp_path / "validation" / "challengers") == snap and v.calls == 0


def test_confidence_rule_skips_low_confidence_and_keeps_high(tmp_path):
    lo = trade(tid="lo", prob=0.58, event="EV1", start=T0 + timedelta(hours=1))
    hi = trade(tid="hi", prob=0.70, event="EV2", start=T0 + timedelta(hours=3))
    cs = []
    for st in (lo, hi):
        s = datetime.fromisoformat(st["entry_time"]).replace(second=0, microsecond=0)
        cs += [(s + timedelta(minutes=m), 100, 100, 100, 100) for m in range(70)]
    led = make_ledger(tmp_path, [lo, hi])
    docs = tmp_path / "docs"
    docs.mkdir()
    ch.run(led, docs, FakeVenue(cs), now=T0)             # inception before both trades
    res = [json.loads(x) for x in (tmp_path / "validation" / "challengers" / "results.jsonl").read_text().splitlines()]
    taken = {(r["variant"], r["trade_id"]): r["taken"] for r in res}
    assert taken[("C65", "lo")] is False and taken[("C65", "hi")] is True
    assert taken[("C65BE", "lo")] is False and taken[("SAME", "lo")] is True and taken[("BE", "lo")] is True


def test_sizing_follows_the_challengers_own_balance(tmp_path):
    a = trade(tid="a", event="EV1", start=T0 + timedelta(hours=1), window=10)
    b = trade(tid="b", event="EV2", start=T0 + timedelta(hours=3))
    cs = []
    for st in (a, b):
        s = datetime.fromisoformat(st["entry_time"]).replace(second=0, microsecond=0)
        cs += [(s + timedelta(minutes=m), 100, 100, 100, 100) for m in range(70)]
    cs = [c if not (c[0] == T0.replace(second=0, microsecond=0) + timedelta(hours=1, minutes=3)) else (c[0], 100, 100, 97, 97)
          for c in cs]                                   # trade a is stopped out -> balance falls below $10,000
    led = make_ledger(tmp_path, [a, b])
    docs = tmp_path / "docs"
    docs.mkdir()
    out = ch.run(led, docs, FakeVenue(cs), now=T0)
    res = {(r["variant"], r["trade_id"]): r for r in (json.loads(x) for x in
           (tmp_path / "validation" / "challengers" / "results.jsonl").read_text().splitlines())}
    assert res[("SAME", "a")]["net"] < 0
    assert res[("SAME", "b")]["qty"] < 10.0              # smaller balance -> smaller position, like the original rule
    assert out["variants"]["SAME"]["per_strategy"]["A"]["balance"] < 10_000


def test_summary_marks_the_control_and_never_claims_a_pass(tmp_path):
    t = trade(tid="x", start=T0 + timedelta(hours=1))
    s = datetime.fromisoformat(t["entry_time"]).replace(second=0, microsecond=0)
    led = make_ledger(tmp_path, [t])
    docs = tmp_path / "docs"
    docs.mkdir()
    out = ch.run(led, docs, FakeVenue([(s + timedelta(minutes=m), 100, 100, 100, 100) for m in range(70)]), now=T0)
    assert out["variants"]["SAME"]["control"] is True and out["variants"]["C65"]["control"] is False
    assert out["events_seen"] == 1 and out["events_needed"] == 50
    assert not any("pass" in k.lower() for k in out)     # no verdict is ever written by this module
    assert (docs / "challengers.json").exists()
