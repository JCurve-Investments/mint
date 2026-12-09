"""
Strategy plug-ins. Every strategy has the same two entry points:

    on_signal(sig, feats, snap, cfg)  -> Intent | Watch | NoTrade      (called once, when the signal arrives)
    on_watch(watch, snap, now, cfg)   -> Intent | NoTrade | None        (called each run while a watch is open;
                                                                         None = keep waiting)

Results are plain dicts: {"kind": "intent"|"watch"|"none", ...}. Add a strategy by writing a class with these
two methods and listing it in REGISTRY; nothing else in the engine changes.

Common exit rules (all strategies):
  target  = the predicted move (or what is left of it)
  stop    = the larger of the target distance and a volatility stop (sigma over the forecast window x multiple)
  expiry  = the end of MINT's forecast window (time stop)
"""

from datetime import timedelta

from .util import parse_time


def none(reason):
    return {"kind": "none", "reason": reason}


def make_intent(strategy, sig, side, entry_ref, target_dist_pct, stop_dist_pct, expiry, reason):
    return {"kind": "intent", "strategy": strategy, "side": side, "event_id": sig["event_id"],
            "entry_ref": entry_ref, "target_pct": target_dist_pct, "stop_pct": stop_dist_pct,
            "expiry": expiry, "probability": sig["probability"], "reason": reason}


def stop_distance(target_pct, feats, cfg):
    return max(target_pct * cfg["exits"]["min_stop_to_target"],
               feats["sigma_window_pct"] * cfg["exits"]["stop_vol_multiple"])


def passes_cost(target_pct, feats, cfg):
    need = cfg["risk"]["cost_hurdle_multiple"] * feats["round_trip_cost_pct"]
    return target_pct >= need, need


def expiry_of(sig):
    return sig["made"] + timedelta(hours=sig["window_hours"])


class Ride:
    """Trade MINT's predicted direction straight away."""
    name = "ride"

    def on_signal(self, sig, feats, snap, cfg):
        side = 1 if sig["direction"] == "up" else -1
        tgt = abs(sig["mid_pct"])
        ok, need = passes_cost(tgt, feats, cfg)
        if not ok:
            return none(f"predicted move {tgt:.2f}% is under {need:.2f}% (cost hurdle)")
        return make_intent(self.name, sig, side, snap["mid"], tgt, stop_distance(tgt, feats, cfg), expiry_of(sig),
                           f"ride: {sig['direction']} {tgt:.2f}% within {sig['window_hours']:.0f} h")

    def on_watch(self, w, snap, now, cfg):
        return none("ride does not wait")


class Confirm:
    """Enter only once the price has started moving the predicted way."""
    name = "confirm"

    def on_signal(self, sig, feats, snap, cfg):
        tgt = abs(sig["mid_pct"])
        ok, need = passes_cost(tgt, feats, cfg)
        if not ok:
            return none(f"predicted move {tgt:.2f}% is under {need:.2f}% (cost hurdle)")
        p = cfg["strategies"]["confirm"]
        until = sig["made"] + timedelta(hours=sig["window_hours"] * p["max_wait_fraction"])
        return {"kind": "watch", "strategy": self.name, "event_id": sig["event_id"], "ref_price": snap["mid"],
                "until": until.isoformat(), "sig": _sig_lite(sig), "feats": _feats_lite(feats),
                "reason": f"wait for a {p['confirm_fraction']:.0%} move the predicted way before entering"}

    def on_watch(self, w, snap, now, cfg):
        sig, feats = w["sig"], w["feats"]
        sign = 1 if sig["direction"] == "up" else -1
        tgt = abs(sig["mid_pct"])
        moved = sign * (snap["mid"] / w["ref_price"] - 1) * 100
        p = cfg["strategies"]["confirm"]
        if moved >= p["confirm_fraction"] * tgt:
            left = tgt - moved
            ok, need = passes_cost(left, feats, cfg)
            if not ok:
                return none(f"confirmed, but only {left:.2f}% of the move is left (hurdle {need:.2f}%)")
            return make_intent(self.name, sig, sign, snap["mid"], left, stop_distance(left, feats, cfg),
                               parse_time(sig["made"]) + timedelta(hours=sig["window_hours"]),
                               f"confirm: price moved {moved:+.2f}% the predicted way; {left:.2f}% left")
        if now >= parse_time(w["until"]):
            return none(f"no confirmation in time (moved {moved:+.2f}%)")
        return None


class Fade:
    """When the price has already moved much further than MINT predicted, bet on part of the excess reversing."""
    name = "fade"

    def _check(self, sig, feats, price, ref, cfg):
        sign = 1 if sig["direction"] == "up" else -1
        tgt = abs(sig["mid_pct"])
        if ref is None:
            return none("no price at news time, cannot measure the reaction")
        reaction = sign * (price / ref - 1) * 100
        p = cfg["strategies"]["fade"]
        if reaction < p["overreaction_multiple"] * tgt:
            return None
        excess = reaction - tgt
        target = excess * p["target_fraction"]
        ok, need = passes_cost(target, feats, cfg)
        if not ok:
            return none(f"overreaction of {excess:.2f}% too small to fade after costs (hurdle {need:.2f}%)")
        stop = max(target * cfg["exits"]["min_stop_to_target"], feats["sigma_window_pct"] * 0.5)
        return make_intent(self.name, sig, -sign, price, target, stop,
                           parse_time(sig["made"]) + timedelta(hours=sig["window_hours"]),
                           f"fade: price already moved {reaction:+.2f}% vs {tgt:.2f}% predicted; "
                           f"betting {target:.2f}% of the excess reverses")

    def on_signal(self, sig, feats, snap, cfg):
        ref = snap["mid"] / (1 + feats["reaction_pct"] / 100) if feats.get("reaction_pct") is not None else None
        r = self._check(sig, feats, snap["mid"], ref, cfg)
        if r is not None:
            return r
        p = cfg["strategies"]["fade"]
        until = sig["made"] + timedelta(hours=sig["window_hours"] * p["max_wait_fraction"])
        return {"kind": "watch", "strategy": self.name, "event_id": sig["event_id"], "ref_price": ref,
                "until": until.isoformat(), "sig": _sig_lite(sig), "feats": _feats_lite(feats),
                "reason": f"no overreaction yet; watching until {until:%H:%M} UTC"}

    def on_watch(self, w, snap, now, cfg):
        r = self._check(w["sig"], w["feats"], snap["mid"], w["ref_price"], cfg)
        if r is not None:
            return r
        if now >= parse_time(w["until"]):
            return none("no overreaction in time")
        return None


def _sig_lite(sig):
    return {k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in sig.items()
            if k in ("event_id", "asset", "direction", "mid_pct", "window_hours", "probability", "made", "sources")}


def _feats_lite(f):
    return {k: f[k] for k in ("sigma_window_pct", "round_trip_cost_pct", "reaction_pct")}


REGISTRY = {"ride": Ride(), "confirm": Confirm(), "fade": Fade()}
