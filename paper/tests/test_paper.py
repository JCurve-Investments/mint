"""Tests for MINT paper trading. Run:  python -m pytest paper/tests -q"""

import ast
import json
import math
from datetime import timedelta
from pathlib import Path

import pytest

from paper import broker, evaluate, signals as sigmod, store
from paper.engine import Engine, equity_of
from paper.marketdata import walk_book
from paper.run import load_config
from paper.selector import choose_adaptive
from paper.util import DataError, parse_time
from paper.venue import KrakenFutures

from .fake_kraken import T0, FakeMarket, make_event

PAPER = Path(__file__).resolve().parents[1]


def cfg():
    c = load_config()
    c["controls"]["random_selector_runs"] = 5
    c["controls"]["random_entry_runs"] = 5
    c["evaluation"]["bootstrap_samples"] = 300
    return c


def make_engine(tmp_path, market, events, c=None):
    c = c or cfg()
    return Engine(c, KrakenFutures(get=market.get), events_loader=lambda: events,
                  state_path=tmp_path / "state.json", prev_path=tmp_path / "prev.json",
                  lock_path=tmp_path / "lock.json", ledger=store.Ledger(tmp_path / "ledger"))


def run_at(eng, market, t):
    market.now = t
    return eng.run(now=t)


# ------------------------------------------------------------------------------------------------- venue
def test_fees_are_read_as_percent_and_sanity_checked():
    m = FakeMarket()
    fees = KrakenFutures(get=m.get).fee_schedules()
    assert fees["fs-1"]["taker"] == pytest.approx(0.0005)        # 0.05% -> 0.0005
    m.fee_pct = 5.0                                              # 5% would be absurd
    with pytest.raises(DataError):
        KrakenFutures(get=m.get).fee_schedules()


def test_funding_interval_is_measured_not_assumed():
    m = FakeMarket()
    m.now = T0
    rates, interval = KrakenFutures(get=m.get).funding_history("PF_XBTUSD")
    assert interval == 1.0 and len(rates) > 100


def test_crossed_book_is_rejected():
    bad = lambda url, **k: {"orderBook": {"bids": [[101, 1]], "asks": [[100, 1]]}}
    with pytest.raises(DataError):
        KrakenFutures(get=bad).order_book("PF_XBTUSD")


# ------------------------------------------------------------------------------------------------- broker
def test_walk_book_and_depth_limit():
    levels = [(100, 1), (101, 1), (102, 1)]
    assert walk_book(levels, 2) == pytest.approx(100.5)
    assert walk_book(levels, 4) is None


def test_fill_includes_slippage_allowance():
    c = cfg()
    book = {"asks": [(100.0, 10)], "bids": [(99.0, 10)]}
    px, _ = broker.market_fill(1, 1, book, c)
    bps = c["execution"]["latency_slippage_bps"] + c["execution"]["extra_slippage_bps"]
    assert px == pytest.approx(100 * (1 + bps / 1e4))
    px, _ = broker.market_fill(-1, 1, book, c)
    assert px == pytest.approx(99 * (1 - bps / 1e4))


def _pos(side=1, entry=100.0, stop=98.0, target=103.0):
    return {"side": side, "stop": stop, "target": target, "last_candle": (T0 - timedelta(minutes=1)).isoformat(),
            "entry_time": T0.isoformat(), "qty": 1, "funding": 0.0, "funding_events": 0,
            "last_funding": T0.isoformat(), "entry_price": entry}


def test_stop_is_assumed_first_when_one_candle_hits_both():
    c = cfg()
    candle = [(T0, 100, 104, 97, 101)]
    price, t, reason, ref = broker.check_resting_exits(_pos(), candle, T0 + timedelta(minutes=5), c)
    assert reason == "stop" and ref == 98.0 and price < 98.0


def test_gap_through_stop_fills_at_open():
    c = cfg()
    candle = [(T0, 96, 96.5, 95, 95.5)]
    price, t, reason, ref = broker.check_resting_exits(_pos(), candle, T0 + timedelta(minutes=5), c)
    assert "gap" in reason and ref == 96 and price < 96


def test_entry_candle_is_never_used_for_exits():
    c = cfg()
    pos = _pos()
    pos["last_candle"] = T0.isoformat()                          # entry happened inside the T0 candle
    assert broker.check_resting_exits(pos, [(T0, 100, 104, 97, 101)], T0 + timedelta(minutes=5), c) is None


def test_funding_sign_long_pays_short_receives():
    rates = [(T0 + timedelta(hours=1), 0.0001)]
    minute = [(T0 + timedelta(hours=1), 100, 100, 100, 100)]
    long_, short = _pos(1), _pos(-1)
    broker.apply_funding(long_, rates, minute, T0 + timedelta(hours=2), 100)
    broker.apply_funding(short, rates, minute, T0 + timedelta(hours=2), 100)
    assert long_["funding"] == pytest.approx(-0.01) and short["funding"] == pytest.approx(0.01)
    broker.apply_funding(long_, rates, minute, T0 + timedelta(hours=3), 100)   # never charged twice
    assert long_["funding_events"] == 1


# ------------------------------------------------------------------------------------------------- selector
def test_selector_rules():
    c = cfg()
    sig = {"probability": 0.7, "sources": 2}
    base = {"cost_ratio": 10, "reaction_ratio": 0.0, "trend_score": 0.0}
    assert choose_adaptive(sig, base, c)[0] == "ride"
    assert choose_adaptive(sig, {**base, "cost_ratio": 1}, c)[0] is None
    assert choose_adaptive(sig, {**base, "reaction_ratio": 2.0}, c)[0] == "fade"
    assert choose_adaptive(sig, {**base, "reaction_ratio": -1.0}, c)[0] is None
    assert choose_adaptive({"probability": 0.6, "sources": 1}, base, c)[0] == "confirm"
    assert choose_adaptive({"probability": 0.67, "sources": 1}, base, c)[0] == "confirm"   # one source needs 70%
    assert choose_adaptive({"probability": 0.67, "sources": 2}, base, c)[0] == "ride"


# ------------------------------------------------------------------------------------------------- engine
def test_end_to_end_records_every_decision_and_never_duplicates(tmp_path):
    m = FakeMarket()
    t = T0 + timedelta(hours=1)
    events = [make_event("BTC-1", "Bitcoin", "up", t - timedelta(minutes=3), prob=0.7, mid=1.2),
              make_event("GOLD-1", "Gold", "down", t - timedelta(minutes=2), prob=0.6, mid=0.6),
              make_event("BTC-ctx", "Bitcoin", "up", t - timedelta(minutes=2), state="context"),
              make_event("GOLD-low", "Gold", "up", t - timedelta(minutes=1), prob=0.4)]
    eng = make_engine(tmp_path, m, events)
    r = run_at(eng, m, t)
    st = r["state"]
    led = store.read_ledger(tmp_path / "ledger")
    decs = [d for d in led if d["type"] == "decision" and d["stage"] == "signal"]
    trading_pfs = [p for p in st["portfolios"].values() if p["kind"] != "buy_hold"]
    # BTC-1 is eligible: one decision per trading portfolio; GOLD-1 too
    for ev in ("BTC-1", "GOLD-1"):
        assert len([d for d in decs if d["event_id"] == ev]) == len(trading_pfs)
    # context and low-probability events: recorded as signals with the reason, no portfolio decisions
    sigs = {s["event_id"]: s for s in led if s["type"] == "signal"}
    assert "BTC-ctx" not in sigs and st["signals"]["BTC-ctx"]["status"] == "pending"   # may still become an alert
    assert sigs["GOLD-low"]["eligible"] is False and "probability" in sigs["GOLD-low"]["reason"]
    # every decision has an action and a reason
    assert all(d.get("action") in ("open", "watch", "none", "rejected") and d.get("reason") for d in decs)
    # same time again: skipped; later runs: no second decision for the same event
    assert "skipped" in eng.run(now=t)
    for k in range(1, 4):
        run_at(eng, m, t + timedelta(minutes=5 * k))
    led2 = store.read_ledger(tmp_path / "ledger")
    decs2 = [d for d in led2 if d["type"] == "decision" and d["stage"] == "signal"]
    assert len(decs2) == len(decs)
    run_at(eng, m, t + timedelta(minutes=40))                    # the context item never became an alert
    ctx = [x for x in store.read_ledger(tmp_path / "ledger") if x["type"] == "signal" and x["event_id"] == "BTC-ctx"]
    assert len(ctx) == 1 and ctx[0]["eligible"] is False
    ids = [r["id"] for r in led2]
    assert len(ids) == len(set(ids))


def test_accounting_identity_and_limits_over_a_long_simulation(tmp_path):
    m = FakeMarket(seed=3)
    events, t = [], T0 + timedelta(hours=1)
    for i in range(40):                                          # a signal every 2 hours, both assets
        made = T0 + timedelta(hours=1 + 2 * i)
        asset = "Bitcoin" if i % 2 == 0 else "Gold"
        events.append(make_event(f"E{i}", asset, "up" if i % 3 else "down", made, prob=0.55 + (i % 4) * 0.08,
                                 mid=1.5 if asset == "Bitcoin" else 0.7, window=6 + i % 10))
    eng = make_engine(tmp_path, m, events)
    end = T0 + timedelta(hours=1 + 2 * 40 + 24)
    while t < end:
        visible = [e for e in events if parse_time(e["prediction"]["forecast"]["made"]) <= t]
        eng.events_loader = lambda v=visible: v
        r = run_at(eng, m, t)
        st = r["state"]
        for pf in st["portfolios"].values():
            mids = {a: m.price(s, t) for a, s in eng.cfg["instruments"].items()}
            notional = sum(p["qty"] * mids[a] for a, p in pf["positions"].items())
            assert notional <= equity_of(pf, mids) * eng.cfg["risk"]["max_gross_exposure"] * 1.02 + 1e-6
            assert len(pf["positions"]) <= max(eng.cfg["risk"]["max_open_positions"], 2)
        t += timedelta(minutes=5)
    led = store.read_ledger(tmp_path / "ledger")
    trades = [x for x in led if x["type"] == "trade"]
    assert trades, "the simulation should have produced closed trades"
    reasons = {x["exit_reason"].split(" ")[0] for x in trades}
    assert reasons & {"stop", "target", "time"}
    funds = [x for x in led if x["type"] == "funding"]
    for pf in st["portfolios"].values():
        closed = [x for x in trades if x["portfolio"] == pf["id"]]
        open_fees = sum(p["entry_fee"] for p in pf["positions"].values())
        open_funding = sum(p["funding"] for p in pf["positions"].values())
        expect_cash = pf["start_capital"] + sum(x["net_pnl"] for x in closed) - open_fees + open_funding
        assert pf["cash"] == pytest.approx(expect_cash, rel=1e-9, abs=1e-6)
    # funding records match what positions were charged
    assert sum(f["amount"] for f in funds) == pytest.approx(
        sum(x["funding"] for x in trades if not x["control"]) + sum(
            p["funding"] for pf in st["portfolios"].values() if not pf.get("control")
            for p in pf["positions"].values()), abs=1e-6)


def test_random_controls_are_reproducible(tmp_path):
    def once(folder):
        m = FakeMarket()
        t = T0 + timedelta(hours=1)
        evs = [make_event(f"R{i}", "Bitcoin", "up", t - timedelta(minutes=1 + i), mid=1.5) for i in range(3)]
        e = make_engine(folder, m, evs)
        run_at(e, m, t)
        return sorted((d["portfolio"], d["event_id"], d.get("chosen"), d.get("action"))
                      for d in store.read_ledger(folder / "ledger") if d["type"] == "decision" and d["control"])
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir(), b.mkdir()
    assert once(a) == once(b)


def test_data_failure_means_no_trades_not_a_crash(tmp_path):
    m = FakeMarket()
    t = T0 + timedelta(hours=1)
    evs = [make_event("X1", "Bitcoin", "up", t - timedelta(minutes=2), mid=1.5)]

    def broken(url, **k):
        if "orderbook" in url:
            raise DataError("simulated outage")
        return m.get(url)
    e = make_engine(tmp_path, m, evs)
    e.venue = KrakenFutures(get=broken)
    m.now = t
    r = e.run(now=t)
    assert r["health"]["errors"]
    assert not any(p["positions"] for p in r["state"]["portfolios"].values())
    sig = [s for s in store.read_ledger(tmp_path / "ledger") if s["type"] == "signal"][0]
    assert "unavailable" in sig["reason"]


# ------------------------------------------------------------------------------------------------- safety
def test_lock_blocks_overlapping_runs(tmp_path):
    lock = tmp_path / "lock.json"
    store.acquire_lock("run-a", T0, 15, lock)
    with pytest.raises(store.LockBusy):
        store.acquire_lock("run-b", T0 + timedelta(minutes=3), 15, lock)
    store.acquire_lock("run-b", T0 + timedelta(minutes=20), 15, lock)      # stale lock is taken over


def test_corrupt_state_is_restored_from_backup_never_reset(tmp_path):
    m = FakeMarket()
    t = T0 + timedelta(hours=1)
    e = make_engine(tmp_path, m, [])
    run_at(e, m, t)
    run_at(e, m, t + timedelta(minutes=5))                       # now a prev copy exists
    (tmp_path / "state.json").write_text("{ broken")
    st, incident = store.load_state(tmp_path / "state.json", tmp_path / "prev.json")
    assert st and "restored" in incident
    (tmp_path / "prev.json").write_text("also broken")
    with pytest.raises(store.StateCorrupt):
        store.load_state(tmp_path / "state.json", tmp_path / "prev.json")


def test_save_refuses_if_state_changed_underneath(tmp_path):
    m = FakeMarket()
    e = make_engine(tmp_path, m, [])
    run_at(e, m, T0 + timedelta(hours=1))
    st, _ = store.load_state(tmp_path / "state.json", tmp_path / "prev.json")
    with pytest.raises(store.LockBusy):
        store.save_state(st, st["seq"] - 1, tmp_path / "state.json", tmp_path / "prev.json")


def test_tampered_state_fails_checksum(tmp_path):
    m = FakeMarket()
    e = make_engine(tmp_path, m, [])
    run_at(e, m, T0 + timedelta(hours=1))
    run_at(e, m, T0 + timedelta(hours=1, minutes=5))
    d = json.loads((tmp_path / "state.json").read_text())
    d["portfolios"]["A"]["cash"] = 1e9
    (tmp_path / "state.json").write_text(json.dumps(d))
    st, incident = store.load_state(tmp_path / "state.json", tmp_path / "prev.json")
    assert incident and st["portfolios"]["A"]["cash"] != 1e9


# ------------------------------------------------------------------------------------------------- evaluation
def test_overlapping_windows_form_one_cluster():
    recs = [{"event_id": "a", "asset": "Bitcoin", "made": T0.isoformat(), "window_hours": 6},
            {"event_id": "b", "asset": "Bitcoin", "made": (T0 + timedelta(hours=3)).isoformat(), "window_hours": 6},
            {"event_id": "c", "asset": "Bitcoin", "made": (T0 + timedelta(hours=20)).isoformat(), "window_hours": 2},
            {"event_id": "d", "asset": "Gold", "made": (T0 + timedelta(hours=1)).isoformat(), "window_hours": 6}]
    cl = evaluate.clusters_from_signals(recs)
    assert cl["a"] == cl["b"] != cl["c"] and cl["d"] != cl["a"]


def test_cost_sensitivity_gets_worse_with_worse_costs():
    c = cfg()
    trades = [{"gross_pnl": 50, "fees": 10, "funding": -2, "notional": 5000, "qty": 1, "exit_price": 5000},
              {"gross_pnl": -30, "fees": 10, "funding": 1, "notional": 5000, "qty": 1, "exit_price": 5000}]
    res = {r["scenario"]: r["net_pnl"] for r in evaluate.cost_sensitivity(trades, c["evaluation"]["cost_scenarios"])}
    base = res["as simulated"]
    assert all(v <= base + 1e-9 for v in res.values())
    assert res["all worse (fees x2, +10 bps, funding x2)"] == min(res.values())


def test_calibration_counts_untraded_eligible_forecasts():
    c = cfg()
    evs = []
    for i, (p, v) in enumerate([(0.6, "hit"), (0.6, "miss"), (0.8, "hit"), (0.8, "partial"), (0.6, "no_clear_move")]):
        e = make_event(f"C{i}", "Gold", "up", T0 + timedelta(hours=i), prob=p)
        e["outcome"]["result"]["verdict"] = v
        evs.append(e)
    cal = evaluate.calibration(evs, T0, c, sigmod)
    assert sum(b["forecasts"] for b in cal["bands"]) == 4          # no-clear-move excluded
    assert cal["decided"] == 3


def test_full_evaluation_and_dashboard_build(tmp_path):
    from paper import dashboard
    m = FakeMarket(seed=5)
    evs = [make_event(f"D{i}", "Bitcoin" if i % 2 else "Gold", "up" if i % 2 else "down",
                      T0 + timedelta(hours=1 + 3 * i), mid=1.5 if i % 2 else 0.7) for i in range(12)]
    e = make_engine(tmp_path, m, evs)
    t = T0 + timedelta(hours=1)
    while t < T0 + timedelta(hours=50):
        vis = [x for x in evs if parse_time(x["prediction"]["forecast"]["made"]) <= t]
        e.events_loader = lambda v=vis: v
        r = run_at(e, m, t)
        t += timedelta(minutes=10)
    data = dashboard.build(r["state"], store.read_ledger(tmp_path / "ledger"), evs, e.cfg)
    ev = data["evaluation"]
    assert set(ev["metrics"]) >= {"A", "B", "C", "D", "G"}
    assert ev["controls"]["random_selector"]["runs"] == 5
    assert "vs_random_selectors" in ev["q2_selection_value"]
    json.dumps(data, default=str)                                # serialisable


# ------------------------------------------------------------------------------------------------- isolation
MINT_MODULES = {"pipeline", "telegram_bot", "supervisor", "decision", "forecast", "cloud_run", "app", "common",
                "market", "prices", "gold_scout", "btc_scout", "social_watcher", "weekly", "library"}


def test_paper_never_imports_mint_agents():
    for f in PAPER.glob("*.py"):
        tree = ast.parse(f.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                names = [(node.module or "").split(".")[0]]
            else:
                continue
            assert not (set(names) & MINT_MODULES), f"{f.name} imports a MINT module: {names}"


def test_no_credentials_or_order_endpoints_anywhere():
    banned = ["sendorder", "editorder", "cancelorder", "api_key", "apikey", "api-secret", "APIKey", "Authent",
              "/derivatives/api/v3/accounts", "withdraw"]
    for f in PAPER.glob("*.py"):
        text = f.read_text()
        for b in banned:
            assert b.lower() not in text.lower(), f"{f.name} mentions {b}"


def test_paper_only_flag_is_enforced():
    assert load_config()["paper_only"] is True


def test_fade_trades_an_overreaction(tmp_path):
    """Price jumps 3% up after 'up' news that predicted +1%: the fade portfolio shorts part of the excess."""
    news = T0 + timedelta(hours=1)
    def path(t):
        return 90000.0 * (1.03 if t >= news + timedelta(minutes=5) else 1.0)
    m = FakeMarket(custom_path={"PF_XBTUSD": path})
    t = news + timedelta(minutes=20)
    ev = make_event("F1", "Bitcoin", "up", t - timedelta(minutes=2), prob=0.6, mid=1.0, window=12,
                    news_offset_min=18)
    e = make_engine(tmp_path, m, [ev])
    r = run_at(e, m, t)
    pos = r["state"]["portfolios"]["C"]["positions"].get("Bitcoin")
    assert pos and pos["side"] == -1 and pos["strategy"] == "fade"
    d = r["state"]["portfolios"]["D"]["positions"].get("Bitcoin")
    assert d and d["strategy"] == "fade"                         # the selector also chose fade


def test_daily_loss_stop_blocks_new_trades(tmp_path):
    m = FakeMarket()
    e = make_engine(tmp_path, m, [])
    t = T0 + timedelta(hours=1)
    run_at(e, m, t)
    st, _ = store.load_state(tmp_path / "state.json", tmp_path / "prev.json")
    pf = st["portfolios"]["A"]
    pf["halted_day"] = t.strftime("%Y-%m-%d")
    snap = {"asset": "Bitcoin", "ask": 100.0, "bid": 99.9, "taker_fee": 0.0005, "qty_step": 0.0001, "mid": 99.95}
    e.snaps = {"Bitcoin": snap}
    qty, why = e._risk_size(pf, {"side": 1, "stop_pct": 1.0}, snap, t)
    assert qty == 0 and "daily loss stop" in why


def test_position_size_respects_risk_and_caps(tmp_path):
    m = FakeMarket()
    e = make_engine(tmp_path, m, [])
    t = T0 + timedelta(hours=1)
    run_at(e, m, t)
    st, _ = store.load_state(tmp_path / "state.json", tmp_path / "prev.json")
    pf = st["portfolios"]["A"]
    snap = {"asset": "Bitcoin", "ask": 100.0, "bid": 99.9, "taker_fee": 0.0005, "qty_step": 0.0001, "mid": 99.95}
    e.snaps = {"Bitcoin": snap}
    qty, _ = e._risk_size(pf, {"side": 1, "stop_pct": 2.0}, snap, t)       # 1% risk / 2% stop = 50% of equity
    assert qty * 100 <= 10000 * 0.5 + 1e-6
    qty, _ = e._risk_size(pf, {"side": 1, "stop_pct": 0.1}, snap, t)       # tiny stop: capped at 50% of equity
    assert qty * 100 <= 5000 + 1e-6
    qty, _ = e._risk_size(pf, {"side": 1, "stop_pct": 10.0}, snap, t)      # wide stop: risk-limited
    assert qty * 100 * 0.10 <= 100 + 1e-6
