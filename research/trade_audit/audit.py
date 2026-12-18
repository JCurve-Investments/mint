#!/usr/bin/env python3
"""Trade-by-trade audit of MINT paper trading (portfolios A-D, validation run). READ-ONLY research.
Inputs (dir argument): ledger.jsonl (all ledger lines from origin/main), seen.json (data/seen_events.json), m1.json
(Kraken 1-min candles: BTC = PF_XBTUSD trades, GOLDSPOT = PF_PAXGUSD spot index, because the PAXG perp prints are
77% flat minutes). Output: trades.json + printed summary. Nothing here touches the engine or the trial."""
import json, sys, bisect, statistics as st
from datetime import datetime
D = sys.argv[1]
P = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
R = [json.loads(l) for l in open(f"{D}/ledger.jsonl") if l.strip()]
DEC = {r["id"]: r for r in R if r.get("type") == "decision"}
EV = {e["id"]: e for e in (lambda s: s if isinstance(s, list) else list(s.values()))(json.load(open(f"{D}/seen.json"))["events"])}
M = json.load(open(f"{D}/m1.json")); C = {"Bitcoin": M["BTC"], "Gold": M["GOLDSPOT"]}
SIG = {}
for r in R:
    if r.get("type") == "signal" and r.get("event_id"): SIG.setdefault(r["event_id"], r)
FEAT = {}
for r in R:
    if r.get("type") == "decision" and r.get("event_id") and (r.get("features") or {}).get("sigma_window_pct"): FEAT.setdefault(r["event_id"], r["features"])
TS = {a: [r[0] for r in v] for a, v in C.items()}

def path(a, t0, t1):
    i, j = bisect.bisect_left(TS[a], t0 - t0 % 60), bisect.bisect_right(TS[a], t1)
    return C[a][i:j]
def px(a, t):
    i = bisect.bisect_right(TS[a], t) - 1; return C[a][i][4]

def sim(a, s, t0, t1, entry, stop, target, cost_pct, rule):
    """Replay one exit rule on 1-min candles. Returns net % of notional. Stop checked before target inside a candle
    (conservative, as the engine does). rule: dict(stop_mult, be_at (R units or None), tp_frac, no_stop)."""
    R0 = abs(entry - stop); st_ = entry - s * R0 * rule.get("stop_mult", 1); tg = entry + s * abs(target - entry) * rule.get("tp_frac", 1)
    be = rule.get("be_at"); exitp = None
    for _, o, h, l, c in path(a, t0, t1):
        fav, adv = (h, l) if s > 0 else (l, h)
        if not rule.get("no_stop") and (adv - st_) * s <= 0: exitp = st_; break
        if rule.get("tp_frac", 1) > 0 and (fav - tg) * s >= 0: exitp = tg; break
        if be is not None and (fav - entry) * s >= be * R0: st_ = entry
    if exitp is None: exitp = px(a, t1)
    return 100 * s * (exitp - entry) / entry - cost_pct

RULES = {"actual": None, "hold_to_expiry_no_stop": {"no_stop": 1, "tp_frac": 0}, "no_stop_keep_target": {"no_stop": 1},
         "stop_x2": {"stop_mult": 2}, "stop_x0.5": {"stop_mult": 0.5}, "breakeven_at_0.5R": {"be_at": 0.5},
         "half_target": {"tp_frac": 0.5}, "engine_rule_replayed": {}}
rows = []
for t in (r for r in R if r.get("type") == "trade" and r["portfolio"] in "ABCD"):
    d = DEC.get(t["decision_id"], {}); f = dict(FEAT.get(t["event_id"], {}), **{k: v for k, v in (d.get("features") or {}).items() if v}); sg_ = SIG.get(t["event_id"], {}); e = EV.get(t["event_id"], {})
    a = t["asset"]; s = t["side"] if isinstance(t["side"], int) else (1 if t["side"] in ("long", "buy") else -1)
    t_in, t_out, t_exp = P(t["entry_time"]), P(t["exit_time"]), P(t["expiry"])
    entry, stop, target = t["entry_price"], t["stop"], t["target"]
    R0 = abs(entry - stop); notional = t["notional"]
    cost = t["fees"] + t["entry_slip_cost"] + t["exit_slip_cost"] + t.get("entry_half_spread_cost", 0) - t["funding"]
    cost_pct = 100 * (t["net_pnl"] - t["gross_pnl"]) / notional * -1 if t["gross_pnl"] != t["net_pnl"] else 0.0
    hold = path(a, t_in, t_out); full = path(a, t_in, t_exp)
    ex = lambda bars: (max(s * ((b[2] if s > 0 else b[3]) - entry) for b in bars) / R0 if bars else 0,
                       min(s * ((b[3] if s > 0 else b[2]) - entry) for b in bars) / R0 if bars else 0)
    mfe_h, mae_h = ex(hold); mfe_f, mae_f = ex(full)
    mid0 = t.get("decision_mid") or entry; pred = (e.get("prediction") or {}).get("direction") or e.get("decision", {}).get("expected_direction") or sg_.get("direction")
    move_exp = 100 * (px(a, t_exp) - mid0) / mid0
    first_seen, earliest = e.get("first_seen"), e.get("earliest_report")
    news_age_h = (t_in - P(earliest)) / 3600 if earliest else None
    detect_lag_h = (P(first_seen) - P(earliest)) / 3600 if earliest and first_seen else None
    sig = f.get("sigma_window_pct") or 0; mag = f.get("magnitude_pct") or 0
    # move in the predicted direction during the hours BEFORE detection (from the earliest report)
    pre = 100 * (px(a, P(first_seen)) - px(a, P(earliest))) / px(a, P(earliest)) if earliest and first_seen else None
    pred_s = 1 if pred == "up" else -1 if pred == "down" else 0
    alts = {k: (round(100 * t["net_pnl"] / notional, 3) if v is None else round(sim(a, s, t_in, t_exp, entry, stop, target, cost_pct, v), 3)) for k, v in RULES.items()}
    stopped_then_right = t["exit_reason"] == "stop" and mfe_f > 1.0 * abs(target - entry) / R0 * 0.999
    # --- labels (transparent, rule-based; computed from information at or after the trade, stated as such) ---
    flags = []
    if news_age_h is not None and news_age_h > 2: flags.append(f"stale news ({news_age_h:.1f} h old at entry)")
    if pre is not None and pred_s and pre * pred_s > 0.5 * mag: flags.append(f"move largely done before MINT saw it ({pre:+.2f}% vs forecast {mag:.2f}%)")
    if f.get("cost_ratio") and f["cost_ratio"] < 4: flags.append(f"thin edge: forecast move only {f['cost_ratio']:.1f}x round-trip cost")
    if f.get("magnitude_vs_vol") is not None and f["magnitude_vs_vol"] < 1: flags.append(f"forecast move smaller than normal noise ({f['magnitude_vs_vol']:.2f} sigma)")
    if t["exit_reason"] == "stop" and (t_out - t_in) < 3600 and mfe_f > 0.5: flags.append("stopped out within 1 h then price recovered")
    if (f.get("trend_score") or 0) * pred_s < -0.5: flags.append(f"traded against the 24 h trend (score {f['trend_score']:+.2f})")
    dir_ok = pred_s and move_exp * pred_s > 0          # MINT's forecast direction right at the forecast window end
    trade_ok = move_exp * s > 0                          # the trade's own side right at window end
    noise = sig and abs(move_exp) < sig
    if not dir_ok and not noise: cause = "forecast direction wrong (beyond noise)"
    elif noise: cause = "move to expiry within normal noise: outcome indistinguishable from chance"
    else: cause = "direction right; P&L set by exit/stop path and costs"
    syst = [x for x in flags if x.startswith(("stale", "move largely", "thin edge", "forecast move smaller"))]
    label = "systematic" if syst and (t["net_pnl"] < 0) else "chance" if noise else "market conditions" if any("trend" in x for x in flags) else "systematic" if not dir_ok else "mixed"
    if t["net_pnl"] > 0: label = "luck (despite " + ", ".join(syst) + ")" if syst and noise else "chance" if noise else "earned (direction right beyond noise)"
    rows.append(dict(id=t["id"], portfolio=t["portfolio"], strategy=t["strategy"], asset=a, side="long" if s > 0 else "short", event=t["event_id"],
        title=e.get("title"), factor=e.get("factor_name"), sources=len(e.get("sources") or []), source_kind=e.get("proof"),
        why=d.get("reason"), selector=d.get("selector_reason"), chosen=d.get("chosen"), prob=t.get("probability"),
        predicted=pred, mint_reason=(e.get("prediction") or {}).get("reason"), similar_n=len((e.get("prediction") or {}).get("similar") or []),
        mint_verdict=((e.get("outcome") or {}).get("result") or {}).get("verdict"),
        entry_time=t["entry_time"], exit_time=t["exit_time"], hold_min=round((t_out - t_in) / 60), exit_reason=t["exit_reason"],
        stop_pct=round(100 * R0 / entry, 3), target_pct=round(100 * abs(target - entry) / entry, 3), sigma_pct=sig, forecast_pct=mag,
        reward_risk=round(abs(target - entry) / R0, 2), size_pct_equity=round(100 * notional / d.get("equity_at_open", 1e4), 1),
        risk_pct_equity=round(100 * (R0 / entry * notional + cost) / d.get("equity_at_open", 1e4), 2),
        gross=round(t["gross_pnl"], 2), costs=round(cost, 2), net=round(t["net_pnl"], 2), cost_pct=round(cost_pct, 3),
        mfe_R_held=round(mfe_h, 2), mae_R_held=round(mae_h, 2), mfe_R_window=round(mfe_f, 2), mae_R_window=round(mae_f, 2),
        move_to_expiry_pct=round(move_exp, 3), forecast_right=bool(dir_ok), side_right_at_expiry=bool(trade_ok), title2=sg_.get("title"), age_at_signal_min=sg_.get("age_min"), window_h=f.get("window_hours"), news_age_h=news_age_h and round(news_age_h, 1),
        detect_lag_h=detect_lag_h and round(detect_lag_h, 1), pre_detection_move_pct=pre and round(pre * (pred_s or 1), 3),
        reaction_ratio=f.get("reaction_ratio"), trend_score=f.get("trend_score"), cost_ratio=f.get("cost_ratio"),
        mag_vs_vol=f.get("magnitude_vs_vol"), hour=f.get("hour_utc"), alts=alts, flags=flags, cause=cause, label=label,
        stopped_then_target_reached=bool(stopped_then_right)))
json.dump(rows, open(f"{D}/trades.json", "w"), indent=1)
print(len(rows), "closed A-D trades,", len({r['event'] for r in rows}), "distinct events")
