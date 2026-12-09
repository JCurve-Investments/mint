"""
How each portfolio decides what to do with an eligible signal.

  strategy        (A ride, B confirm, C fade)  always uses its own strategy
  adaptive        (D)  a transparent rule table picks ride / confirm / fade / no trade
  random_selector (E)  picks ride / confirm / fade at random (seeded, reproducible), many independent runs
  random_entry    (F)  ignores MINT's direction: random long/short with the same timing and exits, many runs
  buy_hold        (G)  half Bitcoin, half gold, held from the start (no signals)

The selector's V1 inputs are deliberately few (probability, predicted size vs costs, how far the market already
moved, trend, number of sources). Everything else is recorded with each decision for later analysis.
"""

import random

from .strategies import REGISTRY, expiry_of, make_intent, none, passes_cost, stop_distance


def choose_adaptive(sig, feats, cfg):
    """Returns (strategy name or None, reason). Rules are checked top to bottom."""
    s = cfg["selector"]
    cr, rr, ts = feats.get("cost_ratio"), feats.get("reaction_ratio"), feats.get("trend_score", 0)
    if cr is None or cr < cfg["risk"]["cost_hurdle_multiple"]:
        return None, f"predicted move is only {cr or 0:.1f}x the round-trip cost"
    if rr is not None and rr >= s["fade_reaction_ratio"]:
        return "fade", f"market already moved {rr:.1f}x the predicted size"
    if rr is not None and rr <= s["against_reaction_ratio"]:
        return None, f"market is moving against the forecast ({rr:.1f}x the predicted size)"
    if ts <= s["strong_trend_against"]:
        return None, f"strong trend against the forecast (trend score {ts:.1f})"
    need = s["ride_min_probability"] if sig["sources"] >= 2 else s["ride_min_probability_single_source"]
    if sig["probability"] >= need and ts >= s["ride_min_trend_score"]:
        return "ride", (f"probability {sig['probability']:.0%}, {sig['sources']} sources, "
                        f"trend not against (score {ts:.1f})")
    return "confirm", "not strong enough to enter straight away; wait for confirmation"


def rng_for(cfg, run, event_id):
    return random.Random(f"{cfg['controls']['seed']}:{run}:{event_id}")


def decide(pf, sig, feats, snap, cfg):
    """One decision for one portfolio and one signal. Returns (result dict, chosen strategy, selector reason)."""
    kind = pf["kind"]
    if kind == "strategy":
        name = pf["strategy"]
        return REGISTRY[name].on_signal(sig, feats, snap, cfg), name, "fixed strategy"
    if kind == "adaptive":
        name, why = choose_adaptive(sig, feats, cfg)
        if name is None:
            return none(f"selector: {why}"), None, why
        return REGISTRY[name].on_signal(sig, feats, snap, cfg), name, why
    if kind == "random_selector":
        name = rng_for(cfg, pf["run"], sig["event_id"]).choice(sorted(REGISTRY))
        return REGISTRY[name].on_signal(sig, feats, snap, cfg), name, "random choice"
    if kind == "random_entry":
        side = rng_for(cfg, pf["run"], sig["event_id"]).choice([1, -1])
        tgt = abs(sig["mid_pct"])
        ok, need = passes_cost(tgt, feats, cfg)
        if not ok:
            return none(f"predicted move {tgt:.2f}% is under {need:.2f}% (cost hurdle)"), "random_entry", "-"
        return make_intent("random_entry", sig, side, snap["mid"], tgt, stop_distance(tgt, feats, cfg),
                           expiry_of(sig), f"random {'long' if side > 0 else 'short'} (control)"), "random_entry", "-"
    return none("this portfolio does not trade signals"), None, "-"
