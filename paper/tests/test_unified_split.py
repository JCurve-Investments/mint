"""Per-asset Unified portfolios UB (Bitcoin) and UG (Gold): separate accounts and learning, evidence-based sharing,
the cost-aware intercept, the archived combined portfolio, and the per-asset review. No network."""
import json
import random
from datetime import timedelta

from paper import unified, unified_learn as L, unified_review as R
from paper.tests.test_unified import T0, Rig, ev, model, journal_rows


def asset_model(asset, weights=None, intercept=0.0):
    feats = L.ASSET_FEATURES
    w = [0.0] * len(feats)
    for k, v in (weights or {}).items():
        w[feats.index(k)] = v
    return {"version": f"{asset[0]}-test", "asset": asset, "features": feats, "mu": [0.0] * len(feats), "sd": [1.0] * len(feats),
            "weights": w, "intercept": intercept, "margin_pct": 0.0}


def run_asset(rig, now, pid, asset, page):
    rig.venue.now = now
    u = unified.Unified(rig.cfg, rig.venue, rig.tmp / pid, rig.tmp / "docs", rig.tmp / "journal.json", rig.tmp / "model.json",
                        events_path=rig.tmp / "seen.json", sleep=lambda s: None, clock=lambda: now + timedelta(seconds=2),
                        pid=pid, asset=asset, name=pid, docs_name=page)
    return u.run(now=now)


def test_each_portfolio_trades_only_its_own_asset_in_its_own_files(tmp_path):
    evs = [ev("B1", made=T0 - timedelta(minutes=2)), ev("G1", asset="Gold", made=T0 - timedelta(minutes=2))]
    rig = Rig(tmp_path, evs, asset_model("Bitcoin", {"sources": 0.2}, intercept=0.1))
    run_asset(rig, T0, "UB", "Bitcoin", "unified_btc.json")
    st = json.loads((tmp_path / "UB" / "state.json").read_text())
    assert set(st["positions"]) == {"Bitcoin"} and st["positions"]["Bitcoin"]["portfolio"] == "UB" and st["portfolio"] == "UB"
    led = [json.loads(l) for l in open(tmp_path / "UB" / "ledger.jsonl")]
    assert {r["asset"] for r in led} == {"Bitcoin"} and all(r["portfolio"] == "UB" for r in led)
    page = json.loads((tmp_path / "docs" / "unified_btc.json").read_text())
    assert page["portfolio"] == "UB" and page["asset"] == "Bitcoin" and page["start_capital"] == 10_000
    assert not (tmp_path / "docs" / "unified.json").exists() and not (tmp_path / "u").exists()
    run_asset(rig, T0, "UG", "Gold", "unified_gold.json")                 # Gold: its own $10,000, its own state
    sg = json.loads((tmp_path / "UG" / "state.json").read_text())
    assert set(sg["positions"]) == {"Gold"} and json.loads((tmp_path / "UB" / "state.json").read_text())["positions"].keys() == {"Bitcoin"}


def _two_asset_rows(n, seed, start=T0):
    """sources helps both assets alike (shared); probability helps Bitcoin and hurts Gold (asset-specific); rest noise."""
    rng, rows = random.Random(seed), []
    for i in range(n):
        a = "Bitcoin" if i % 2 else "Gold"
        src, p = rng.choice([1, 1, 2, 3, 4]), rng.uniform(0.45, 0.8)
        y = 0.25 * (src - 2.2) + (1.5 if a == "Bitcoin" else -1.5) * (p - 0.62) * 4 + rng.gauss(0, 0.6)
        rows.append({"id": f"S{seed}-{i}", "asset": a, "direction": rng.choice(["up", "down"]), "made": (start + timedelta(hours=3 * i)).isoformat(),
                     "state": "alerted", "probability": p, "forecast_pct": 1.0, "sources": src,
                     "features": {"news_age_min": rng.uniform(1, 600), "done_before_pct": rng.uniform(-0.5, 0.5), "forecast_vs_noise": rng.uniform(0.2, 2),
                                  "trend_24h_pct": rng.uniform(-2, 2), "sigma_daily_pct": 2.0}, "gates": {"relevant": rng.random() < 0.5},
                     "trade": {"net_pct": y}})
    return rows


def test_sharing_follows_the_evidence():
    rows = _two_asset_rows(500, 1)
    b, g = L.fit_asset(rows, "Bitcoin", "b"), L.fit_asset(rows, "Gold", "g")
    assert b["sharing"]["sources"]["mode"] == "shared" and g["sharing"]["sources"]["mode"] == "shared"
    assert b["sharing"]["probability"]["mode"] == "own" and g["sharing"]["probability"]["mode"] == "own"
    wb, wg = dict(zip(b["features"], b["weights"])), dict(zip(g["features"], g["weights"]))
    assert wb["probability"] > 0 > wg["probability"] and wb["sources"] > 0 and wg["sources"] > 0
    assert "gold" not in b["features"] and len(b["boot_weights"]) == 200
    assert sum(1 for k in ("log_news_age", "forecast_vs_noise", "trend_with_side", "alerted", "relevant", "short") if wb[k]) <= 1


def test_no_edge_means_the_cost_is_expected_and_regime_flips_are_dropped():
    rng = random.Random(3)
    rows = journal_rows(400, T0, 7, signal=False)                     # pure noise around 0 gross
    for r in rows:
        r["trade"]["net_pct"] = rng.gauss(0, 1.0) - 0.18
    m = L.fit_asset(rows, "Gold", "g")
    assert m["intercept"] == -0.18 and m["intercept_rule"].startswith("no stable evidence")
    flip = journal_rows(400, T0, 8, signal=False)                      # sources helps in the older half, hurts in the newer
    for i, r in enumerate(sorted(flip, key=lambda r: r["made"])):
        r["trade"]["net_pct"] = (0.8 if i < 200 else -0.3) * (r["sources"] - 2.2) + rng.gauss(0, 0.3)
    m = L.fit_asset(flip, "Bitcoin", "b")
    assert dict(zip(m["features"], m["weights"]))["sources"] == 0.0 and "unstable" in m["sharing"]["sources"]["mode"]


def test_per_asset_learning_uses_its_own_forecasts():
    rows = _two_asset_rows(400, 2, start=T0 - timedelta(days=60))
    mf = {"initial": "b", "approved": [], "auto_adopt": False, "models": {"b": asset_model("Bitcoin")}}
    _, st = L.step({"items": {r["id"]: r for r in rows}}, mf, {}, T0 - timedelta(days=L.CHECKPOINT_DAYS), T0 + timedelta(hours=1), asset="Bitcoin")
    c = st["candidates"][0]
    assert c["model"]["asset"] == "Bitcoin" and c["model"]["trained_on"]["forecasts"] < c["model"]["trained_on"]["pooled_forecasts"]


def test_archive_marks_once_and_keeps_history(tmp_path):
    d = tmp_path / "docs"; d.mkdir()
    page = {"portfolio": "U", "equity": [["2026-12-18T14:13:00+00:00", 10000.0], ["2026-12-20T04:40:00+00:00", 9814.08]], "trades": [{"id": "t"}], "open_positions": []}
    (d / "unified.json").write_text(json.dumps(page))
    unified.archive_combined(tmp_path / "u", d)
    a = json.loads((d / "unified.json").read_text())
    assert a["archived"]["date"] == unified.ARCHIVED_AT and a["equity"] == page["equity"] and a["trades"] == page["trades"]
    (d / "unified.json").write_text(json.dumps({**a, "archived": {"date": "kept"}}))
    unified.archive_combined(tmp_path / "u", d)
    assert json.loads((d / "unified.json").read_text())["archived"]["date"] == "kept"


def test_per_asset_review_and_rule_challengers(tmp_path):
    base = tmp_path / "paper" / "validation"
    for p in (base / "unified_btc", base / "gates", base / "ledger", tmp_path / "docs", tmp_path / "repo" / "paper"):
        p.mkdir(parents=True, exist_ok=True)
    (base / "unified_btc" / "state.json").write_text(json.dumps({"inception": (T0 - timedelta(hours=1)).isoformat()}))
    rows = []
    for i in range(100):
        a = "Bitcoin" if i % 3 else "Gold"
        r = _two_asset_rows(1, 100 + i, start=T0 + timedelta(hours=3 * i))[0]
        r.update(id=f"R{i}", asset=a)
        r["features"]["news_age_min"] = 10 if i % 2 else 300
        r["trade"].update(net_pct=-0.5, move_to_window_end_pct=1.0, worst_against_to_end_pct=-2.0 - i % 3)   # standard loses; holding wins
        if i >= 50:
            r["trade"]["stop_no_target_net_pct"] = 0.3                                  # R5 recorded from the 20 Dec change on
        rows.append(r)
    (base / "gates" / "opportunities.json").write_text(json.dumps({"items": {r["id"]: r for r in rows}}))
    m = asset_model("Bitcoin", intercept=-0.18)
    m["boot_weights"] = [[0.0] * len(L.ASSET_FEATURES)] * 5
    (tmp_path / "repo" / "paper" / "unified_btc_model.json").write_text(json.dumps({"initial": "b", "approved": [], "models": {"b": m}}))
    (tmp_path / "repo" / "paper" / "unified_split_shadow.json").write_text(json.dumps({"frozen_at": T0.isoformat(), "rules": {}}))
    out = R.run(base / "ledger", tmp_path / "docs", tmp_path / "repo", now=T0 + timedelta(days=12))
    o = out["UB"]
    assert out["UG"] is None                                              # Gold has not started: no review yet
    assert o["portfolio"] == "UB" and o["unseen_forecasts"]["n"] == sum(1 for r in rows if r["asset"] == "Bitcoin")
    assert "Gold" not in o["conditions"]["groups"]
    p = o["challengers"]["policies"]
    assert p["live model"]["traded"] == 0 and p["R2-hold-to-end"]["value_per_forecast_pct"] == round(1.0 - 0.18, 4)
    assert p["R2-hold-to-end"]["status"].startswith("advantage shown") and p["R0-every-forecast"]["status"] == "no advantage yet"
    assert p["R3-fresh"]["traded"] == sum(1 for r in rows if r["asset"] == "Bitcoin" and r["features"]["news_age_min"] <= 60)
    assert p["R5-stop-no-target"]["traded"] == sum(1 for i, r in enumerate(rows) if r["asset"] == "Bitcoin" and i >= 50)
    d = p["R2-hold-to-end"]["downside"]
    assert d["worst_pct"] == round(1.0 - 0.18, 4) and d["worst_against_while_held_pct"] == -4.0 and d["share_losing"] == 0.0
    assert json.loads((tmp_path / "docs" / "unified_btc_review.json").read_text())["portfolio"] == "UB"
