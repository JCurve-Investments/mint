"""Unified strategy (portfolio U): decisions, execution, exits, learning and validation. No network."""
import json
import random
from datetime import datetime, timedelta, timezone

from paper import unified, unified_learn as L
from paper.run import load_config

T0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
FEATS = L.FEATURES


class Venue:
    """Kraken-shaped fake: a price path p(t) for each asset, a deep book around it."""
    def __init__(self, paths):
        self.paths = paths                                     # {symbol: fn(datetime) -> price}

    def instruments(self):
        return {s: {"tradeable": True, "qty_step": 0.0001, "tick": 0.01} for s in self.paths}

    def funding_history(self, sym):
        return [(T0 - timedelta(hours=h), 0.0) for h in range(48, 0, -1)], 1.0

    def ticker(self, sym):
        return {"mark": None, "volume_quote": 1e9, "open_interest": 1e6, "funding_rel_current": 0.0}

    def order_book(self, sym):
        m = self.paths[sym](self.now)
        return {"bids": [[m * (1 - 0.0001 * (i + 1)), 50.0] for i in range(30)], "asks": [[m * (1 + 0.0001 * (i + 1)), 50.0] for i in range(30)]}

    def candles(self, sym, res, start, end):
        step = timedelta(minutes=1) if res == "1m" else timedelta(hours=1)
        t, out = start.replace(second=0, microsecond=0, minute=start.minute if res == "1m" else 0), []
        while t < end:
            o, c = self.paths[sym](t), self.paths[sym](t + step - timedelta(seconds=1))
            out.append((t, o, max(o, c), min(o, c), c))
            t += step
        return out


def wave(base):
    return lambda t: base * (1 + 0.003 * ((t.timestamp() // 3600) % 2 - 0.5))      # hourly zig-zag: defined volatility


def model(weights=None, intercept=0.0, margin=0.0):
    w = [0.0] * len(FEATS)
    for k, v in (weights or {}).items():
        w[FEATS.index(k)] = v
    return {"version": "test", "features": FEATS, "mu": [0.0] * len(FEATS), "sd": [1.0] * len(FEATS), "weights": w,
            "intercept": intercept, "margin_pct": margin}


def ev(eid, asset="Bitcoin", direction="up", made=T0, mid=1.0, window=6, sources=("Reuters",), state="alerted", title="Fed signals cut", factor="G2"):
    return {"id": eid, "asset": asset, "state": state, "title": title, "factor": factor, "first_seen": made.isoformat(),
            "earliest_report": (made - timedelta(minutes=5)).isoformat(),
            "sources": [{"organisation": o, "found_at": (made - timedelta(minutes=1)).isoformat()} for o in sources],
            "prediction": {"direction": direction, "forecast": {"made": made.isoformat(), "mid": mid if direction == "up" else -mid,
                                                                "window_hours": window, "probability": 0.6}}}


class Rig:
    def __init__(self, tmp, events, m, paths=None):
        self.tmp, self.cfg = tmp, load_config()
        (tmp / "seen.json").write_text(json.dumps({"events": events}))
        (tmp / "model.json").write_text(json.dumps({"initial": "test", "approved": [], "auto_adopt": False, "models": {"test": m}}))
        self.venue = Venue(paths or {"PF_XBTUSD": wave(50000.0), "PF_PAXGUSD": wave(4000.0)})

    def run(self, now):
        self.venue.now = now
        u = unified.Unified(self.cfg, self.venue, self.tmp / "u", self.tmp / "docs", self.tmp / "journal.json", self.tmp / "model.json",
                            events_path=self.tmp / "seen.json", sleep=lambda s: None, clock=lambda: now + timedelta(seconds=2))
        return u.run(now=now)

    def ledger(self):
        p = self.tmp / "u" / "ledger.jsonl"
        return [json.loads(l) for l in open(p)] if p.exists() else []

    def state(self):
        return json.loads((self.tmp / "u" / "state.json").read_text())


def test_trades_a_forecast_the_model_likes_with_trial_risk_limits(tmp_path):
    rig = Rig(tmp_path, [ev("E1", made=T0 - timedelta(minutes=2))], model({"sources": 0.2}, intercept=0.1))
    rig.run(T0)
    st, led = rig.state(), rig.ledger()
    pos = st["positions"]["Bitcoin"]
    assert pos["side"] == 1 and pos["portfolio"] == "U"
    d = [r for r in led if r["type"] == "decision"][0]
    assert d["action"] == "buy" and d["expected_net_pct"] > 0 and "sources" in d["contributions"]
    risk = abs(pos["entry_price"] - pos["stop"]) * pos["qty"]
    assert risk <= 0.01 * 10_000 + 1e-6 and pos["qty"] * pos["entry_price"] <= 0.5 * 10_000 + 1e-6
    assert st["cash"] < 10_000                                        # entry fee paid
    page = json.loads((tmp_path / "docs" / "unified.json").read_text())
    assert page["open_positions"][0]["asset"] == "Bitcoin" and page["model"]["version"] == "test"


def test_wait_then_avoid_when_the_model_does_not_clear_the_margin(tmp_path):
    rig = Rig(tmp_path, [ev("E1", made=T0 - timedelta(minutes=2))], model(intercept=-0.1))
    rig.run(T0)
    rig.run(T0 + timedelta(minutes=5))
    rig.run(T0 + timedelta(minutes=40))
    acts = [r["action"] for r in rig.ledger() if r["type"] == "decision"]
    assert acts == ["wait", "avoid"] and not rig.state()["positions"]


def test_stop_and_time_exit_close_positions(tmp_path):
    drop = lambda t: 50000.0 if t < T0 + timedelta(minutes=10) else 49000.0              # -2% ten minutes after entry
    rig = Rig(tmp_path, [ev("E1", made=T0 - timedelta(minutes=2))], model(intercept=0.1), paths={"PF_XBTUSD": drop, "PF_PAXGUSD": wave(4000.0)})
    rig.run(T0)
    rig.run(T0 + timedelta(minutes=30))
    t = [r for r in rig.ledger() if r["type"] == "trade"]
    assert len(t) == 1 and t[0]["exit_reason"].startswith("stop") and t[0]["net_pnl"] < 0 and t[0]["portfolio"] == "U"
    assert t[0]["net_pnl"] > -0.0125 * 10_000                         # about 1% risk plus costs, never more
    (tmp_path / "b").mkdir()
    rig2 = Rig(tmp_path / "b", [ev("E2", made=T0 - timedelta(minutes=2), window=1)], model(intercept=0.1))
    rig2.run(T0)
    rig2.run(T0 + timedelta(hours=1, minutes=5))
    t2 = [r for r in rig2.ledger() if r["type"] == "trade"]
    assert len(t2) == 1 and t2[0]["exit_reason"].startswith("time")


def test_conflicting_forecasts_in_one_cycle_open_one_position(tmp_path):
    evs = [ev("UP", made=T0 - timedelta(minutes=2), sources=("A", "B", "C")), ev("DN", direction="down", made=T0 - timedelta(minutes=1))]
    rig = Rig(tmp_path, evs, model({"sources": 0.1}, intercept=0.05))
    rig.run(T0)
    st, decs = rig.state(), [r for r in rig.ledger() if r["type"] == "decision"]
    assert list(st["positions"]) == ["Bitcoin"] and st["positions"]["Bitcoin"]["event_id"] == "UP"
    assert {d["event_id"]: d["action"] for d in decs} == {"UP": "buy", "DN": "skip"}
    assert abs(st["cash"] - (10_000 - st["positions"]["Bitcoin"]["entry_fee"])) < 1e-6      # only one entry fee charged


def test_opposite_forecast_flips_the_position(tmp_path):
    rig = Rig(tmp_path, [ev("UP", made=T0 - timedelta(minutes=2))], model(intercept=0.1))
    rig.run(T0)
    (tmp_path / "seen.json").write_text(json.dumps({"events": [ev("UP", made=T0 - timedelta(minutes=2)), ev("DN", direction="down", made=T0 + timedelta(minutes=58))]}))
    rig.run(T0 + timedelta(minutes=60))
    st, led = rig.state(), rig.ledger()
    assert st["positions"]["Bitcoin"]["side"] == -1
    assert [r["exit_reason"] for r in led if r["type"] == "trade"] == ["exit: new opposite forecast clears the margin"]


def test_context_items_are_considered_rejected_ones_are_not(tmp_path):
    evs = [ev("C1", made=T0 - timedelta(minutes=2), state="context"), ev("R1", asset="Gold", made=T0 - timedelta(minutes=2), state="rejected")]
    rig = Rig(tmp_path, evs, model(intercept=0.1))
    rig.run(T0)
    assert set(rig.state()["positions"]) == {"Bitcoin"}


# ------------------------------------------------------------------ learning
def journal_rows(n, start, seed, signal=True):
    """Synthetic journal: net % depends on 'sources' when signal=True; every other fact is noise."""
    rng, rows = random.Random(seed), []
    for i in range(n):
        src = rng.choice([1, 1, 2, 3, 4])
        rows.append({"id": f"J{seed}-{i}", "asset": rng.choice(["Bitcoin", "Gold"]), "direction": rng.choice(["up", "down"]),
                     "made": (start + timedelta(hours=3 * i)).isoformat(), "state": rng.choice(["alerted", "context"]),
                     "probability": rng.uniform(0.5, 0.75), "forecast_pct": 1.0, "sources": src,
                     "features": {"news_age_min": rng.uniform(1, 600), "done_before_pct": rng.uniform(-0.5, 0.5), "forecast_vs_noise": rng.uniform(0.2, 2),
                                  "trend_24h_pct": rng.uniform(-2, 2), "sigma_daily_pct": 2.0},
                     "gates": {"relevant": rng.random() < 0.5},
                     "trade": {"net_pct": (0.6 * (src - 2.2) if signal else 0.0) + rng.gauss(0, 1.0)}})
    return rows


def test_fit_keeps_real_evidence_and_zeroes_noise():
    m = L.fit(journal_rows(300, T0, 1), "t")
    w = dict(zip(FEATS, m["weights"]))
    assert w["sources"] > 0
    assert sum(1 for k, v in w.items() if k != "sources" and v != 0) <= 2            # noise rarely survives


def test_candidate_needs_unseen_data_and_approval(tmp_path):
    inception = T0
    train = journal_rows(200, inception - timedelta(days=25), 2)                       # before the first checkpoint
    later = journal_rows(150, inception + timedelta(days=L.CHECKPOINT_DAYS, hours=1), 3)
    journal = {"items": {r["id"]: r for r in train + later}}
    base = model()                                                                      # trades nothing
    mf = {"initial": "test", "approved": [], "auto_adopt": False, "models": {"test": base}}
    now = inception + timedelta(days=L.CHECKPOINT_DAYS, hours=2)
    early = {"items": {r["id"]: r for r in train}}
    active, st = L.step(early, mf, {}, inception, now)                                  # checkpoint due: propose
    c = st["candidates"][0]
    assert c["status"] == "validating" and active["version"] == "test"
    assert c["model"]["trained_on"]["to"] < c["checkpoint"]                             # trained only on data before it
    later_now = inception + timedelta(days=L.CHECKPOINT_DAYS + 20)
    active, st = L.step(journal, mf, st, inception, later_now)                          # unseen data arrives
    c = st["candidates"][0]
    assert c["status"] == "validated" and c["validation"]["diff_ci95"][0] > 0
    assert active["version"] == "test"                                                  # validated but NOT approved: not used
    mf["approved"] = [c["id"]]
    active, _ = L.step(journal, mf, st, inception, later_now)
    assert active["version"] == c["id"]


def test_candidate_without_real_signal_is_rejected():
    inception = T0
    train = journal_rows(200, inception - timedelta(days=25), 4, signal=True)
    later = journal_rows(150, inception + timedelta(days=L.CHECKPOINT_DAYS, hours=1), 5, signal=False)   # the pattern disappears
    mf = {"initial": "test", "approved": [], "auto_adopt": True, "models": {"test": model()}}
    _, st = L.step({"items": {r["id"]: r for r in train}}, mf, {}, inception, inception + timedelta(days=L.CHECKPOINT_DAYS, hours=2))
    active, st = L.step({"items": {r["id"]: r for r in train + later}}, mf, st, inception, inception + timedelta(days=L.CHECKPOINT_DAYS + 20))
    assert st["candidates"][0]["status"] == "rejected" and active["version"] == "test"   # even with auto_adopt on


def test_stop_trading_can_beat_a_losing_model_but_losing_less_cannot():
    rows = journal_rows(150, T0, 6)
    for i, r in enumerate(rows):
        r["trade"]["net_pct"] = -0.5 - 0.001 * (i % 7)                                      # every trade loses
    trades_all, never = model(intercept=1.0), model(intercept=-0.18)
    v = L.validate(never, trades_all, rows)
    assert v["status"] == "validated" and v["candidate_value_pct"] == 0 and v["candidate_trades"] == 0
    half = model({"alerted": 1.0}, intercept=0.0)
    for i, r in enumerate(rows):
        r["state"] = "alerted" if i % 2 else "context"
    assert 0 < L.validate(half, trades_all, rows)["candidate_trades"] < 150
    assert L.validate(half, trades_all, rows)["status"] == "rejected"                       # still loses money
    assert L.validate(never, never, rows)["status"] == "rejected"                           # no better than the model in use
    for r in rows:
        r["trade"]["net_pct"] = 0.5
    assert L.validate(never, trades_all, rows)["status"] == "rejected"                      # stopping would give up profit
