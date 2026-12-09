"""
Market data from Kraken Futures' PUBLIC API (no account, no keys).

Fees are NOT read from the API: Kraken deprecated the Futures fee-schedule endpoints (and the instruments'
feeScheduleUid field) on 2026-06-22; their values no longer match the fees charged, and the real per-account rate
is only available to signed-in (keyed) accounts. Paper trading therefore uses a documented, published fee tier from
config.json ("fees"), with its source and date shown on the dashboard.

Why Kraken Futures: MINT runs on GitHub's US servers, and Binance blocks US addresses (HTTP 451) for its futures
data. Kraken Futures lists perpetual contracts for both MINT assets (PF_XBTUSD for Bitcoin, PF_PAXGUSD for gold
via the PAX Gold token), publishes funding history, order books and 1-minute candles publicly.

Funding rates, the funding interval, tick and quantity steps are read from the API (fees: see above). Every value is sanity-checked; anything odd raises DataError and the engine will not open trades on it.
"""

import statistics
from datetime import timedelta

from .util import DataError, fnum, http_get_json, iso, parse_time

BASE = "https://futures.kraken.com"


class KrakenFutures:
    name = "kraken_futures"

    def __init__(self, get=http_get_json):
        self.get = get                       # injectable, so tests run on recorded responses without a network
        self._tickers = None                 # one tickers download per engine run (it lists every contract)

    def _all_tickers(self):
        if self._tickers is None:
            self._tickers = self.get(f"{BASE}/derivatives/api/v3/tickers")
        return self._tickers

    # -- reference data (cached by the engine for up to a day) ---------------------------------------------
    def instruments(self):
        d = self.get(f"{BASE}/derivatives/api/v3/instruments")
        out = {}
        for i in d.get("instruments") or []:
            sym = str(i.get("symbol", "")).upper()
            if not sym:
                continue
            prec = i.get("contractValueTradePrecision")
            step = 10 ** (-int(prec)) if prec is not None else None
            out[sym] = {"symbol": sym, "tradeable": bool(i.get("tradeable", True)),
                        "tick": fnum(i.get("tickSize")), "qty_step": step,
                        "contract_size": fnum(i.get("contractSize")) or 1.0,
                        "type": i.get("type"),
                        "max_position": fnum(i.get("maxPositionSize"))}
        if not out:
            raise DataError("instruments: empty response")
        return out

    def funding_history(self, symbol):
        """[(time, relative rate per funding period)] oldest first, and the funding interval in hours,
        measured from the timestamps (not assumed)."""
        d = self.get(f"{BASE}/derivatives/api/v4/historicalfundingrates?symbol={symbol}")
        rates = []
        for r in d.get("rates") or []:
            t, rel = parse_time(r.get("timestamp")), fnum(r.get("relativeFundingRate"))
            if t and rel is not None:
                if abs(rel) > 0.01:                  # >1% per period would be absurd: format changed
                    raise DataError(f"funding {symbol}: rate {rel} out of range")
                rates.append((t, rel))
        rates.sort()
        if len(rates) < 3:
            raise DataError(f"funding {symbol}: too little history")
        gaps = [(b[0] - a[0]).total_seconds() / 3600 for a, b in zip(rates[-50:], rates[-49:])]
        interval = statistics.median(gaps)
        if not (0.25 <= interval <= 24):
            raise DataError(f"funding {symbol}: interval {interval} h out of range")
        return rates, round(interval, 3)

    # -- live data (fetched every run, at decision time) ------------------------------------------------------
    def ticker(self, symbol):
        d = self._all_tickers()
        for t in d.get("tickers") or []:
            if str(t.get("symbol", "")).upper() == symbol:
                bid, ask = fnum(t.get("bid")), fnum(t.get("ask"))
                if not bid or not ask or ask < bid:
                    raise DataError(f"ticker {symbol}: bad bid/ask {bid}/{ask}")
                if t.get("suspended"):
                    raise DataError(f"ticker {symbol}: market suspended")
                mark = fnum(t.get("markPrice"))
                fr = fnum(t.get("fundingRate"))            # absolute: USD per contract per hour
                rel = (fr / mark) if (fr is not None and mark) else None
                if rel is not None and abs(rel) > 0.01:
                    rel = None                              # implausible: ignore rather than trust
                return {"bid": bid, "ask": ask, "mark": mark, "last": fnum(t.get("last")),
                        "funding_rel_current": rel,
                        "index": fnum(t.get("indexPrice")), "vol24h": fnum(t.get("vol24h")),
                        "volume_quote": fnum(t.get("volumeQuote")), "open_interest": fnum(t.get("openInterest"))}
        raise DataError(f"ticker {symbol}: not listed")

    def order_book(self, symbol):
        d = self.get(f"{BASE}/derivatives/api/v3/orderbook?symbol={symbol}")
        ob = d.get("orderBook") or {}
        bids = sorted(((fnum(p), fnum(q)) for p, q, *_ in ob.get("bids") or []), key=lambda x: -x[0])
        asks = sorted(((fnum(p), fnum(q)) for p, q, *_ in ob.get("asks") or []), key=lambda x: x[0])
        bids = [(p, q) for p, q in bids if p and q and q > 0]
        asks = [(p, q) for p, q in asks if p and q and q > 0]
        if not bids or not asks or bids[0][0] >= asks[0][0]:
            raise DataError(f"order book {symbol}: empty or crossed")
        mid = (bids[0][0] + asks[0][0]) / 2
        if (asks[0][0] - bids[0][0]) / mid > 0.02:
            raise DataError(f"order book {symbol}: spread over 2%")
        return {"bids": bids, "asks": asks, "server_time": d.get("serverTime")}

    def candles(self, symbol, resolution, start, end):
        """Trade-price candles [(time, open, high, low, close)] with start <= time < end, oldest first."""
        out, frm = [], int(start.timestamp())
        to = int(end.timestamp())
        for _ in range(20):                          # paging guard
            d = self.get(f"{BASE}/api/charts/v1/trade/{symbol}/{resolution}?from={frm}&to={to}")
            batch = []
            for c in d.get("candles") or []:
                t = parse_time(int(c.get("time")))
                o, h, l, cl = (fnum(c.get(k)) for k in ("open", "high", "low", "close"))
                if t and o and h and l and cl and l <= min(o, cl) and h >= max(o, cl):
                    batch.append((t, o, h, l, cl))
            out.extend(batch)
            if not d.get("more_candles") or not batch:
                break
            frm = int(batch[-1][0].timestamp()) + 1
        seen, res = set(), []
        for c in sorted(out):
            if c[0] not in seen and start <= c[0] < end:
                seen.add(c[0])
                res.append(c)
        return res


def describe_assumptions():
    return {
        "venue": "Kraken Futures public API (futures.kraken.com)",
        "why": "reachable from MINT's US-based GitHub servers; Binance futures data is blocked there (HTTP 451)",
        "fees": "published Kraken Futures fee tier from config (the API fee-schedule endpoints are deprecated)",
        "funding": "accrued continuously from real funding rates, settled at each period end or on close; "
                   "interval measured from the rate timestamps",
    }


def window(now, hours):
    return now - timedelta(hours=hours), now


__all__ = ["KrakenFutures", "DataError", "describe_assumptions", "iso", "window"]
