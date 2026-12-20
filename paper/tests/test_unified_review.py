"""Read-only review of portfolio U: measures on unseen data, never changes anything."""
import hashlib
import json
import random
from datetime import datetime, timedelta, timezone

from paper import unified_review as R, unified_learn as L

T0 = datetime(2026, 12, 20, 0, 0, tzinfo=timezone.utc)


def row(i, asset, direction, y, age=5.0, made=None):
    made = made or T0 + timedelta(hours=3 * i)
    return {"id": f"E{i}", "asset": asset, "direction": direction, "made": made.isoformat(), "forecast_pct": 1.0, "probability": 0.6,
            "sources": 1 + i % 3, "state": "alerted", "gates": {"relevant": True},
            "features": {"news_age_min": age, "done_before_pct": 0.1 * (i % 4), "forecast_vs_noise": 0.5 + 0.1 * (i % 5),
                         "sigma_daily_pct": 1.0 + (i % 2), "trend_24h_pct": (-1) ** i * 0.5},
            "trade": {"net_pct": y}}


def model():
    w = [0.0] * len(L.FEATURES)
    w[L.FEATURES.index("gold")] = -0.1
    mu = [0.0] * 10
    mu[L.FEATURES.index("gold")] = 0.5                                                  # half the forecasts are gold
    return {"version": "t", "features": L.FEATURES, "mu": mu, "sd": [1.0] * 10, "weights": w, "intercept": 0.05, "margin_pct": 0.0}


def setup(tmp, rows, trades=(), decisions=(), boot=None):
    u = tmp / "paper" / "validation" / "unified"; g = tmp / "paper" / "validation" / "gates"; d = tmp / "docs"
    for p in (u, g, d, tmp / "paper" / "validation" / "ledger"):
        p.mkdir(parents=True, exist_ok=True)
    (u / "state.json").write_text(json.dumps({"inception": (T0 - timedelta(hours=1)).isoformat()}))
    (u / "ledger.jsonl").write_text("".join(json.dumps(r) + "\n" for r in list(trades) + list(decisions)))
    (g / "opportunities.json").write_text(json.dumps({"inception": (T0 - timedelta(hours=1)).isoformat(), "items": {r["id"]: r for r in rows}}))
    (tmp / "model.json").write_text(json.dumps({"initial": "t", "approved": [], "auto_adopt": False, "models": {"t": model()}}))
    (tmp / "shadow.json").write_text(json.dumps({"frozen_at": (T0 - timedelta(hours=1)).isoformat(), "challengers": {
        "P1-confident": {"min_confidence": 0.8, "boot_weights": boot or [model()["weights"]] * 10},
        "P3-fresh": {"max_news_age_min": 60}, "ALL": {}}}))
    (d / "equity.json").write_text(json.dumps({"columns": ["t", "A", "G"], "points": [[(T0 - timedelta(hours=2)).isoformat(), 9000, 9500],
                                                                                    [T0.isoformat(), 9900, 9600], [(T0 + timedelta(hours=5)).isoformat(), 9801, 9600]]}))
    (d / "unified.json").write_text(json.dumps({"equity": [[T0.isoformat(), 10000.0], [(T0 + timedelta(hours=5)).isoformat(), 10100.0]]}))
    return u, d, g / "opportunities.json", tmp / "model.json", tmp / "shadow.json"


def test_challengers_conditions_interactions_with_enough_unseen_data(tmp_path):
    rng = random.Random(1)
    rows = [row(i, "Gold" if i % 2 else "Bitcoin", "up" if i % 3 else "down", (-0.4 if i % 2 else 0.6) + rng.gauss(0, 0.2)) for i in range(90)]
    o = R.review(*setup(tmp_path, rows), now=T0 + timedelta(days=12))
    assert o["unseen_forecasts"]["status"] == "enough data"
    v = o["challengers"]["policies"]
    assert v["v1 (live)"]["traded"] == 45 and v["ALL"]["traded"] == 90                 # trades Bitcoin only (gold weight negative)
    assert v["ALL"]["diff_vs_v1_ci95"][1] < 0                                          # taking everything is worse than v1 here
    assert o["conditions"]["groups"]["Gold"]["traded"] == 0 and o["conditions"]["refit_on_unseen"]["sign_agrees"]["gold"] is True
    assert all("p_holm" in p for p in o["interactions"]["pairs"].values())
    assert o["expected_vs_actual"]["unseen_forecasts"]["mean_actual_traded_pct"] > 0.4


def test_collecting_until_enough_and_same_period(tmp_path):
    rows = [row(i, "Bitcoin", "down", 0.3) for i in range(10)]
    o = R.review(*setup(tmp_path, rows), now=T0 + timedelta(days=2))
    assert o["unseen_forecasts"]["status"] == "collecting" and o["interactions"]["pairs"] == {}
    assert o["challengers"]["policies"]["P3-fresh"]["status"] == "collecting"
    sp = o["same_period"]["strategies"]
    assert sp["A"]["return_pct"] == -1.0 and sp["A"]["max_drawdown_pct"] == 1.0 and sp["U"]["return_pct"] == 1.0


def test_expected_vs_actual_reversals_missed_and_uncertainty(tmp_path):
    rows = [row(1, "Bitcoin", "down", 0.5), row(2, "Gold", "up", 0.8)]
    facts = {"news_age_min": 5.0, "done_fraction": 0.0, "forecast_vs_noise": 1.0, "probability": 0.6, "sources": 2, "trend_with_side": 0.0,
             "alerted": True, "relevant": True, "asset": "Bitcoin", "direction": "down"}
    decs = [{"type": "decision", "id": "d1", "event_id": "E1", "action": "short", "time": T0.isoformat(), "asset": "Bitcoin", "expected_net_pct": 0.15,
             "contributions": {"gold": 0.05}, "facts": facts},
            {"type": "decision", "id": "d2", "event_id": "E2", "action": "avoid", "time": T0.isoformat(), "asset": "Gold", "expected_net_pct": -0.05}]
    trades = [{"type": "trade", "id": "t1", "asset": "Bitcoin", "qty": 0.1, "entry_price": 50000, "net_pnl": -10.0, "gross_pnl": -5.0, "fees": 4.0,
               "entry_slip_cost": 0.5, "exit_slip_cost": 0.5, "funding": 0.0, "expected_net_pct": 0.15, "exit_reason": "exit: new opposite forecast clears the margin",
               "entry_time": T0.isoformat(), "exit_time": (T0 + timedelta(hours=2)).isoformat()}]
    o = R.review(*setup(tmp_path, rows, trades, decs), now=T0 + timedelta(days=1))
    e = o["expected_vs_actual"]["real_trades"]
    assert e["n"] == 1 and e["mean_actual_pct"] == -0.2 and e["mean_expected_pct"] == 0.15
    rc = o["reversals_costs"]
    assert rc["reversals"] == 1 and rc["reversal_costs"] == 5.0 and rc["mean_hold_hours"] == 2.0 and rc["costs_vs_gross_moves"] == 1.0
    m = o["missed"]
    assert m["taken_n"] == 1 and m["passed_n"] == 1 and m["passed_would_have_won"] == 1
    assert o["uncertainty"]["live_decisions"][0]["confidence"] == 1.0                  # every bootstrap refit agrees: Bitcoin scores above 0
    assert o["contributions"]["gold"]["largest_in_trades"] == 1


def test_confidence_counts_bootstrap_agreement():
    m = model()
    x = L.vector({"news_age_min": 5, "done_fraction": 0, "forecast_vs_noise": 1, "probability": .6, "sources": 1, "trend_with_side": 0,
                  "alerted": True, "relevant": True, "asset": "Gold", "direction": "up"})
    w_neg, w_pos = list(m["weights"]), [0.0] * 10
    w_pos[L.FEATURES.index("gold")] = 0.1
    assert R.confidence([w_neg] * 3 + [w_pos], m, x) == 0.25


def test_read_only_and_hourly(tmp_path):
    rows = [row(i, "Bitcoin", "down", 0.3) for i in range(5)]
    u, d, j, mp, sp = setup(tmp_path, rows)
    ub = u.parent / "unified_btc"; ub.mkdir()
    for f in ("state.json", "ledger.jsonl"):
        (ub / f).write_text((u / f).read_text())
    files = [u / "state.json", u / "ledger.jsonl", ub / "state.json", ub / "ledger.jsonl", j, mp, sp, d / "equity.json", d / "unified.json"]
    h = [hashlib.sha1(p.read_bytes()).hexdigest() for p in files]
    repo = tmp_path / "repo"; (repo / "paper").mkdir(parents=True)
    m = json.loads(mp.read_text()); m["models"]["t"].update(features=L.ASSET_FEATURES, mu=[0.0] * 9, sd=[1.0] * 9, weights=[0.0] * 9)
    (repo / "paper" / "unified_btc_model.json").write_text(json.dumps(m)); (repo / "paper" / "unified_split_shadow.json").write_text("{}")
    a = R.run(tmp_path / "paper" / "validation" / "ledger", d, repo, now=T0 + timedelta(hours=1))["UB"]
    b = R.run(tmp_path / "paper" / "validation" / "ledger", d, repo, now=T0 + timedelta(hours=1, minutes=30))["UB"]
    c = R.run(tmp_path / "paper" / "validation" / "ledger", d, repo, now=T0 + timedelta(hours=2, minutes=5))["UB"]
    assert a["generated"] == b["generated"] != c["generated"]
    assert h == [hashlib.sha1(p.read_bytes()).hexdigest() for p in files]
