"""
The market snapshot taken at decision time, and the features the strategies and the selector read.

Everything here uses only data that existed at the moment of the decision (candles that closed before 'now',
the order book fetched now). The snapshot is saved with every decision so any decision can be replayed exactly.
"""

import math
import statistics
from datetime import timedelta

from .util import DataError, iso, ms, sid


def sigma_daily(hourly):
    """A normal day's move in %, from hourly closes: stdev of hourly log returns x sqrt(24)."""
    closes = [c[4] for c in hourly]
    if len(closes) < 48:
        raise DataError("not enough hourly candles for volatility")
    rets = [math.log(b / a) for a, b in zip(closes, closes[1:]) if a > 0 and b > 0]
    return statistics.pstdev(rets) * math.sqrt(24) * 100


def price_at(candles, t):
    """The open of the candle that contains t (or the last close before it)."""
    best = None
    for c in candles:
        if c[0] <= t:
            best = c
        else:
            break
    if best is None:
        return None
    return best[1] if best[0] == t else best[4]


def walk_book(levels, qty):
    """Average price for taking qty from one side of the book; None if the book is not deep enough."""
    left, cost = qty, 0.0
    for p, q in levels:
        take = min(left, q)
        cost += take * p
        left -= take
        if left <= 1e-12:
            return cost / qty
    return None


def depth_usd(book, mid, pct=0.5):
    lo, hi = mid * (1 - pct / 100), mid * (1 + pct / 100)
    b = sum(p * q for p, q in book["bids"] if p >= lo)
    a = sum(p * q for p, q in book["asks"] if p <= hi)
    return round(min(a, b), 2)


def build_snapshot(venue, asset, symbol, now, meta, since):
    """All market data for one asset at 'now'. 'since' = earliest time we need 1-minute candles from
    (last check of open positions / news time). Raises DataError if anything essential is missing."""
    book = venue.order_book(symbol)
    tick = venue.ticker(symbol)
    bid, ask = book["bids"][0][0], book["asks"][0][0]
    mid = (bid + ask) / 2
    hourly = venue.candles(symbol, "1h", now - timedelta(days=8), now)
    hourly = [c for c in hourly if c[0] + timedelta(hours=1) <= now]           # closed candles only
    since = max(since, now - timedelta(hours=48))
    minute = venue.candles(symbol, "1m", since - timedelta(minutes=1), now)
    minute = [c for c in minute if c[0] + timedelta(minutes=1) <= now]
    sig = sigma_daily(hourly)
    day_ago = price_at(hourly, now - timedelta(hours=24))
    trend = (mid / day_ago - 1) * 100 if day_ago else 0.0
    snap = {
        "id": sid("snap", asset, iso(now)), "asset": asset, "symbol": symbol, "time": iso(now),
        "bid": bid, "ask": ask, "mid": mid, "spread_bps": round((ask - bid) / mid * 1e4, 3),
        "mark": tick.get("mark"), "volume_quote_24h": tick.get("volume_quote"),
        "open_interest": tick.get("open_interest"),
        "sigma_daily_pct": round(sig, 4), "trend_24h_pct": round(trend, 4),
        "depth_usd_0_5pct": depth_usd(book, mid),
        "book_top": {"bids": book["bids"][:25], "asks": book["asks"][:25]},
        "taker_fee": meta["taker"], "fee_schedule": meta.get("fee_name"),
        "funding_interval_h": meta["funding_interval_h"],
        "funding_last_rate": meta["funding"][-1][1] if meta.get("funding") else None,
        "funding_rel_current": tick.get("funding_rel_current"),
        "qty_step": meta.get("qty_step"), "tick": meta.get("tick"),
    }
    # full book and candles are kept in memory for fills and exit checks, not stored in the ledger
    return snap, {"book": book, "hourly": hourly, "minute": minute, "fetched_at": now}


def round_trip_cost_pct(snap, notional, live, cfg):
    """Estimated cost of opening AND closing a position of this size, in % of notional:
    2 x (taker fee + half spread + book impact + latency/extra slippage)."""
    mid = snap["mid"]
    qty = notional / mid
    buy = walk_book(live["book"]["asks"], qty) if live else None
    impact_bps = ((buy / snap["ask"] - 1) * 1e4) if buy else 25.0
    one_way_bps = (snap["taker_fee"] * 1e4 + snap["spread_bps"] / 2 + impact_bps
                   + cfg["execution"]["extra_slippage_bps"])
    return round(2 * one_way_bps / 100, 4)


def features(signal, snap, live, cfg, notional_guess):
    """Everything the selector may use (V1 uses some; the rest is recorded for later analysis)."""
    sign = 1 if signal["direction"] == "up" else -1
    mag = abs(signal["mid_pct"])
    sigma_win = snap["sigma_daily_pct"] * math.sqrt(max(signal["window_hours"], 1) / 24)
    ref = None
    if signal.get("news_time"):
        ref = price_at(live["minute"], signal["news_time"]) or price_at(live["hourly"], signal["news_time"])
    reaction = ((snap["mid"] / ref - 1) * 100) if ref else None
    cost = round_trip_cost_pct(snap, notional_guess, live, cfg)
    hour = signal["made"].hour
    return {
        "probability": signal["probability"],
        "magnitude_pct": round(mag, 4),
        "magnitude_vs_vol": round(mag / sigma_win, 3) if sigma_win else None,
        "sigma_window_pct": round(sigma_win, 4),
        "reaction_pct": round(reaction, 4) if reaction is not None else None,
        "reaction_ratio": round(sign * reaction / mag, 3) if (reaction is not None and mag) else None,
        "trend_24h_pct": snap["trend_24h_pct"],
        "trend_score": round(sign * snap["trend_24h_pct"] / snap["sigma_daily_pct"], 3) if snap["sigma_daily_pct"] else 0,
        "round_trip_cost_pct": cost,
        "cost_ratio": round(mag / cost, 3) if cost else None,
        "sources": signal["sources"],
        # recorded only in V1
        "event_factor": signal.get("factor"), "spread_bps": snap["spread_bps"],
        "depth_usd_0_5pct": snap["depth_usd_0_5pct"], "window_hours": signal["window_hours"],
        "hour_utc": hour, "funding_last_rate": snap["funding_last_rate"],
        "signal_age_min": signal.get("age_min"),
    }


def candle_ms(c):
    return ms(c[0])
