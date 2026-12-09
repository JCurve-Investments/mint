"""
The paper broker: simulated fills, exits and funding on real market data.

Fill rules (conservative; every assumption is listed in ASSUMPTIONS and shown on the dashboard):
  * Entries and time exits are market (taker) orders filled by walking the REAL order book fetched at the
    decision moment, plus a latency allowance and an extra slippage allowance (bps, from config).
    If the book is not deep enough for the full size, the order is rejected (no partial fills in V1).
  * Stop-losses and take-profits are treated as resting exchange orders, checked against real 1-minute candles.
    If one candle touches both, the STOP is assumed to fill first. A stop that the price gaps through fills at
    the candle's open, not the stop price. Both pay the taker fee and the slippage allowance.
  * Funding is charged or paid at each real funding timestamp while the position is open, using the real
    historical rate and the price at that time. Longs pay positive rates; shorts receive them.
"""

from datetime import timedelta

from .marketdata import price_at, walk_book
from .util import iso, sid

ASSUMPTIONS = [
    "Market orders only; filled by walking the live order book fetched at decision time.",
    "Latency allowance and extra slippage are added to every fill (see config: execution).",
    "Orders larger than the visible book depth are rejected (no partial fills).",
    "Stops and targets rest on the exchange and are checked on 1-minute trade candles.",
    "If one candle hits both stop and target, the stop is assumed to fill first.",
    "Gaps through a stop fill at the candle open (worse than the stop).",
    "Time exits are executed at the first run after the window ends, at the live book.",
    "Funding uses real historical rates at real funding times; price = 1-minute candle at that time.",
    "Fees = the instrument's published taker fee (lowest-volume tier), read from the exchange daily.",
    "No leverage: open positions can never exceed the portfolio's equity.",
    "Historical order books are not available, so stop/target fills use candle prices plus the slippage allowance.",
]


def slip_mult(cfg):
    e = cfg["execution"]
    return (e["latency_slippage_bps"] + e["extra_slippage_bps"]) / 1e4


def market_fill(side, qty, book, cfg):
    """side +1 buy / -1 sell. Returns (price, info) or (None, reason)."""
    levels = book["asks"] if side > 0 else book["bids"]
    avg = walk_book(levels[: cfg["execution"]["max_book_levels"]], qty)
    if avg is None:
        return None, "not enough order-book depth for this size"
    price = avg * (1 + side * slip_mult(cfg))
    return price, {"book_avg": avg, "touch": levels[0][0]}


def open_position(pf, intent, qty, snap, live, now, cfg):
    """Fill an entry. Returns (position, None) or (None, reason)."""
    price, info = market_fill(intent["side"], qty, live["book"], cfg)
    if price is None:
        return None, info
    notional = qty * price
    fee = notional * snap["taker_fee"]
    mid = snap["mid"]
    pos = {
        "id": sid("pos", pf["id"], intent["decision_id"]), "decision_id": intent["decision_id"],
        "portfolio": pf["id"], "asset": snap["asset"], "symbol": snap["symbol"], "side": intent["side"],
        "strategy": intent["strategy"], "event_id": intent["event_id"], "qty": qty,
        "entry_time": iso(now), "entry_price": price, "entry_mid": mid, "entry_fee": fee,
        "entry_slip_cost": abs(price - mid) * qty, "entry_half_spread_cost": (snap["ask"] - snap["bid"]) / 2 * qty,
        "stop": intent["stop"], "target": intent["target"], "expiry": iso(intent["expiry"]),
        "funding": 0.0, "funding_events": 0, "last_funding": iso(now),
        "last_candle": iso(now.replace(second=0, microsecond=0)),
        "probability": intent.get("probability"), "reason": intent.get("reason"),
        "taker_fee": snap["taker_fee"],
    }
    return pos, None


def apply_funding(pos, funding_rates, minute, now, fallback_price):
    """Charge/pay funding for every funding time in (last_funding, now]. Returns list of payments."""
    from .util import parse_time
    last = parse_time(pos["last_funding"])
    pays = []
    for t, rate in funding_rates:
        if last < t <= now:
            px = price_at(minute, t) or fallback_price
            amount = -pos["side"] * pos["qty"] * px * rate          # negative = we pay
            pos["funding"] += amount
            pos["funding_events"] += 1
            pays.append({"time": iso(t), "rate": rate, "price": px, "amount": amount})
            last = t
    pos["last_funding"] = iso(max(last, parse_time(pos["last_funding"])))
    return pays


def check_resting_exits(pos, minute, now, cfg):
    """Walk the 1-minute candles that closed since the last check. Returns (price, time, reason, ref) or None.
    The candle in which the entry happened is skipped (it also holds prices from before the entry)."""
    from .util import parse_time
    last = parse_time(pos["last_candle"])
    side, stop, target = pos["side"], pos["stop"], pos["target"]
    s = slip_mult(cfg)
    for t, o, h, l, c in minute:
        if t <= last or t + timedelta(minutes=1) > now:
            continue
        pos["last_candle"] = iso(t)
        hit_stop = (l <= stop) if side > 0 else (h >= stop)
        hit_target = (h >= target) if side > 0 else (l <= target)
        if hit_stop:                                   # stop first if both (conservative)
            gapped = (o < stop) if side > 0 else (o > stop)
            base = o if gapped else stop
            return base * (1 - side * s), t, ("stop (gapped: filled at open)" if gapped else "stop"), base
        if hit_target:
            return target * (1 - side * s), t, "target", target
    return None


def close_position(pos, price, when, reason, now):
    """Final accounting for a closed position -> trade record."""
    side, qty = pos["side"], pos["qty"]
    notional_exit = qty * price
    exit_fee = notional_exit * pos["taker_fee"]
    gross = side * (price - pos["entry_price"]) * qty
    net = gross - pos["entry_fee"] - exit_fee + pos["funding"]
    return {
        "type": "trade", "id": sid("trade", pos["id"]), **{k: pos[k] for k in (
            "portfolio", "asset", "symbol", "side", "strategy", "event_id", "decision_id", "qty", "entry_time",
            "entry_price", "entry_mid", "entry_fee", "entry_slip_cost", "entry_half_spread_cost", "stop",
            "target", "expiry", "funding", "funding_events", "probability", "reason")},
        "exit_time": iso(when), "exit_price": price, "exit_reason": reason, "exit_fee": exit_fee,
        "exit_slip_cost": abs(price - pos.get("exit_ref", price)) * qty,
        "notional": qty * pos["entry_price"], "gross_pnl": gross, "fees": pos["entry_fee"] + exit_fee,
        "net_pnl": net, "closed_at": iso(now),
    }
