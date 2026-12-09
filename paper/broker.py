"""
The paper broker: simulated fills, exits and funding on real market data.

Fill rules (conservative; every assumption is listed in ASSUMPTIONS and shown on the dashboard):
  * Execution delay is SIMULATED FOR REAL: decisions are made on the book fetched at decision time; the engine
    then waits the configured delay and fetches a NEW order book, and every market order is filled against that
    execution-time book (never against the decision-time prices). An extra slippage allowance (bps) covers what
    a public book cannot show (queue position, hidden liquidity, our own impact).
  * Orders larger than the visible book depth are rejected (no partial fills in V1).
  * Stop-losses and take-profits are treated as resting exchange orders, checked against real 1-minute candles that
    closed after the entry candle. If one candle touches both, the STOP fills first. A gap through the stop fills at
    the candle open. Both pay the taker fee and the slippage allowance.
  * Funding (Kraken perpetuals): accrues CONTINUOUSLY while a position is open and settles at the end of each
    funding period or when the position closes. Partial periods are charged pro rata; nothing accrues after the
    exit time. Longs pay a positive rate; shorts receive it.
"""

from datetime import timedelta

from .marketdata import price_at, walk_book
from .util import iso, parse_time, sid

ASSUMPTIONS = [
    "Decisions use the book at decision time; fills use a NEW book fetched after the simulated execution delay.",
    "Market orders only; filled by walking that execution-time order book.",
    "An extra slippage allowance is added to every fill (queue position, hidden liquidity, own impact).",
    "Orders larger than the visible book depth are rejected (no partial fills).",
    "Stops and targets rest on the exchange and are checked on 1-minute trade candles after the entry candle.",
    "If one candle hits both stop and target, the stop is assumed to fill first.",
    "Gaps through a stop fill at the candle open (worse than the stop).",
    "Time exits are executed at the first run after the window ends (decision, delay, then the live book).",
    "Funding accrues continuously, pro rata for partial periods, settles each period end or on close, and stops at the exit time.",
    "Funding rates are Kraken's real historical rates; the current period uses the live ticker rate.",
    "Fees: a published Kraken Futures fee tier (config), because Kraken's fee-schedule API is deprecated.",
    "No leverage: open positions can never exceed the portfolio's equity.",
    "Historical order books are not available, so stop/target fills use candle prices plus the slippage allowance.",
]


def slip_mult(cfg):
    return cfg["execution"]["extra_slippage_bps"] / 1e4


def market_fill(side, qty, book, cfg):
    """side +1 buy / -1 sell, against the EXECUTION-time book. Returns (price, info) or (None, reason)."""
    levels = book["asks"] if side > 0 else book["bids"]
    avg = walk_book(levels[: cfg["execution"]["max_book_levels"]], qty)
    if avg is None:
        return None, "not enough order-book depth for this size"
    return avg * (1 + side * slip_mult(cfg)), {"book_avg": avg, "touch": levels[0][0]}


def open_position(pf, intent, qty, exec_book, exec_time, fee_rate, cfg, decision_mid=None):
    """Fill an entry at the execution-time book. Returns (position, None) or (None, reason)."""
    price, info = market_fill(intent["side"], qty, exec_book, cfg)
    if price is None:
        return None, info
    bid, ask = exec_book["bids"][0][0], exec_book["asks"][0][0]
    mid = (bid + ask) / 2
    fee = qty * price * fee_rate
    pos = {
        "id": sid("pos", pf["id"], intent["decision_id"]), "decision_id": intent["decision_id"],
        "portfolio": pf["id"], "asset": intent["asset"], "symbol": intent["symbol"], "side": intent["side"],
        "strategy": intent["strategy"], "event_id": intent["event_id"], "qty": qty,
        "entry_time": iso(exec_time), "entry_price": price, "entry_mid": mid, "decision_mid": decision_mid,
        "entry_fee": fee, "entry_slip_cost": abs(price - mid) * qty, "entry_half_spread_cost": (ask - bid) / 2 * qty,
        "stop": intent.get("stop", 0.0), "target": intent.get("target", 0.0), "expiry": iso(intent["expiry"]),
        "funding": 0.0, "funding_open": 0.0, "funding_periods": 0, "funding_settled_to": iso(exec_time),
        "last_candle": iso(exec_time.replace(second=0, microsecond=0)),
        "probability": intent.get("probability"), "reason": intent.get("reason"), "taker_fee": fee_rate,
    }
    return pos, None


def _period_start(t, interval_h):
    step = int(round(interval_h * 3600))
    epoch = int(t.timestamp())
    return t.__class__.fromtimestamp(epoch - epoch % step, tz=t.tzinfo)


def accrue_funding(pos, rates, interval_h, upto, minute, fallback_price, current_rate, settle_all=False):
    """Continuous funding from pos['funding_settled_to'] to 'upto'.
    rates: [(period start, relative rate per period)]. Completed periods are SETTLED (returned, added to
    pos['funding']); the unfinished current period is held in pos['funding_open'] (counts in equity) unless
    settle_all=True (position closing), when it is settled pro rata up to 'upto'.
    Returns (settlements, warnings)."""
    rate_at = {r[0]: r[1] for r in rates}
    last_known = rates[-1][0] if rates else None
    settled_to = parse_time(pos["funding_settled_to"])
    interval = timedelta(hours=interval_h)
    settlements, warns = [], []
    pos["funding_open"] = 0.0
    ps = _period_start(settled_to, interval_h)
    while ps < upto:
        pe = ps + interval
        seg_start, seg_end = max(settled_to, ps), min(upto, pe)
        if seg_end > seg_start:
            rate = rate_at.get(ps)
            source = "historical"
            if rate is None:
                if last_known is not None and ps > last_known and current_rate is not None:
                    rate, source = current_rate, "live ticker (current period)"
                else:
                    earlier = [r for r in rates if r[0] <= ps]
                    rate = earlier[-1][1] if earlier else (current_rate or 0.0)
                    source = "nearest earlier rate (gap in history)"
                    warns.append(f"funding rate missing for {iso(ps)}; used {source}")
            px = price_at(minute, seg_start) or fallback_price
            frac = (seg_end - seg_start).total_seconds() / interval.total_seconds()
            amount = -pos["side"] * pos["qty"] * px * rate * frac
            if seg_end >= pe or settle_all:
                pos["funding"] += amount
                pos["funding_periods"] += 1
                settlements.append({"period_start": iso(ps), "from": iso(seg_start), "to": iso(seg_end),
                                    "fraction": round(frac, 6), "rate": rate, "rate_source": source,
                                    "price": px, "amount": amount})
                settled_to = seg_end
            else:
                pos["funding_open"] = amount
        ps = pe
    pos["funding_settled_to"] = iso(settled_to)
    return settlements, warns


def check_resting_exits(pos, minute, now, cfg):
    """Walk the 1-minute candles that closed since the last check. Returns (price, time, reason, ref) or None.
    The candle in which the entry happened is skipped (it also holds prices from before the entry)."""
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
    """Final accounting for a closed position -> trade record. Funding must already be settled up to 'when'."""
    side, qty = pos["side"], pos["qty"]
    exit_fee = qty * price * pos["taker_fee"]
    gross = side * (price - pos["entry_price"]) * qty
    net = gross - pos["entry_fee"] - exit_fee + pos["funding"]
    return {
        "type": "trade", "id": sid("trade", pos["id"]), **{k: pos.get(k) for k in (
            "portfolio", "asset", "symbol", "side", "strategy", "event_id", "decision_id", "qty", "entry_time",
            "entry_price", "entry_mid", "decision_mid", "entry_fee", "entry_slip_cost", "entry_half_spread_cost",
            "stop", "target", "expiry", "funding", "funding_periods", "probability", "reason")},
        "exit_time": iso(when), "exit_price": price, "exit_reason": reason, "exit_fee": exit_fee,
        "exit_slip_cost": abs(price - pos.get("exit_ref", price)) * qty, "exit_decision_mid": pos.get("exit_decision_mid"),
        "notional": qty * pos["entry_price"], "gross_pnl": gross, "fees": pos["entry_fee"] + exit_fee,
        "net_pnl": net, "closed_at": iso(now),
    }
