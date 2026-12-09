"""A fake of Kraken Futures' public endpoints (same JSON shapes), driven by a deterministic price path.
Lets the whole engine run offline, at any simulated time."""

import math
import random
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qs, urlparse

T0 = datetime(2026, 12, 1, tzinfo=timezone.utc)


class FakeMarket:
    def __init__(self, seed=1, prices=None, spread_bps=None, depth=None, funding=None, fee_pct=0.05,
                 custom_path=None):
        self.rng = random.Random(seed)
        self.base = prices or {"PF_XBTUSD": 90000.0, "PF_PAXGUSD": 4000.0}
        self.spread_bps = spread_bps or {"PF_XBTUSD": 1.0, "PF_PAXGUSD": 6.0}
        self.depth = depth or {"PF_XBTUSD": 2.0, "PF_PAXGUSD": 3.0}          # qty per level
        self.funding = funding if funding is not None else 0.00001
        self.fee_pct = fee_pct
        self.custom_path = custom_path or {}
        self.now = T0
        self._paths = {}
        self.calls = []

    def path(self, sym):
        """One price per minute from T0-10 days, deterministic random walk (vol ~ 2.5%/day BTC, 1%/day gold)."""
        if sym not in self._paths:
            r = random.Random(f"{sym}-path")
            vol = 0.025 if "XBT" in sym else 0.01
            step = vol / math.sqrt(1440)
            p, out = self.base[sym], []
            for _ in range(60 * 24 * 40):
                out.append(p)
                p *= math.exp(r.gauss(0, step))
            self._paths[sym] = out
        return self._paths[sym]

    def price(self, sym, t):
        if sym in self.custom_path:
            return self.custom_path[sym](t)
        i = int((t - (T0 - timedelta(days=10))).total_seconds() // 60)
        return self.path(sym)[max(0, min(i, len(self.path(sym)) - 1))]

    # ---- the HTTP fake -----------------------------------------------------------------------------------
    def get(self, url, **_):
        self.calls.append(url)
        u = urlparse(url)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        p = u.path
        if p.endswith("/instruments"):
            return {"result": "success", "instruments": [
                {"symbol": "PF_XBTUSD", "type": "flexible_futures", "tradeable": True, "tickSize": 1,
                 "contractSize": 1, "contractValueTradePrecision": 4, "feeScheduleUid": "fs-1"},
                {"symbol": "PF_PAXGUSD", "type": "flexible_futures", "tradeable": True, "tickSize": 0.1,
                 "contractSize": 1, "contractValueTradePrecision": 3, "feeScheduleUid": "fs-1"}]}
        if p.endswith("/feeschedules"):
            return {"result": "success", "feeSchedules": [
                {"uid": "fs-1", "name": "PGTMainFees", "tiers": [
                    {"makerFee": 0.02, "takerFee": self.fee_pct, "usdVolume": 0.0},
                    {"makerFee": 0.015, "takerFee": 0.04, "usdVolume": 100000.0}]}]}
        if "historicalfundingrates" in p:
            sym = q["symbol"]
            start = self.now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=200)
            rates = [{"timestamp": (start + timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                      "fundingRate": 0.9, "relativeFundingRate": self.funding} for h in range(201)
                     if start + timedelta(hours=h) <= self.now]
            return {"rates": rates}
        if p.endswith("/tickers"):
            out = []
            for sym in self.base:
                bid, ask = self._touch(sym)
                out.append({"symbol": sym, "bid": bid, "ask": ask, "markPrice": (bid + ask) / 2, "last": bid,
                            "fundingRate": self.funding * (bid + ask) / 2,
                            "vol24h": 100, "volumeQuote": 1e7, "openInterest": 1e6, "suspended": False})
            return {"result": "success", "tickers": out}
        if p.endswith("/orderbook"):
            sym = q["symbol"]
            bid, ask = self._touch(sym)
            tick = bid * 0.0001
            return {"result": "success", "orderBook": {
                "bids": [[bid - i * tick, self.depth[sym]] for i in range(50)],
                "asks": [[ask + i * tick, self.depth[sym]] for i in range(50)]}}
        if "/charts/" in p:
            parts = p.split("/")
            sym, res = parts[-2], parts[-1]
            frm = datetime.fromtimestamp(int(q["from"]), timezone.utc)
            to = datetime.fromtimestamp(int(q["to"]), timezone.utc)
            step = timedelta(minutes=1) if res == "1m" else timedelta(hours=1)
            t = frm.replace(second=0, microsecond=0)
            if res == "1h":
                t = t.replace(minute=0)
            out = []
            while t < to and t < self.now:
                pts = [self.price(sym, t + timedelta(minutes=m)) for m in range(int(step.total_seconds() // 60))]
                out.append({"time": int(t.timestamp() * 1000), "open": str(pts[0]), "high": str(max(pts)),
                            "low": str(min(pts)), "close": str(pts[-1]), "volume": "1"})
                t += step
            return {"candles": out, "more_candles": False}
        raise AssertionError(f"unexpected url {url}")

    def advance(self, seconds):
        self.now = self.now + timedelta(seconds=seconds)

    def _touch(self, sym):
        mid = self.price(sym, self.now)
        half = mid * self.spread_bps[sym] / 2e4
        return mid - half, mid + half


def make_event(eid, asset, direction, made, prob=0.7, mid=1.0, window=6, state="alerted", sources=2,
               news_offset_min=20):
    sign = 1 if direction == "up" else -1
    orgs = [f"Org{i}" for i in range(sources)]
    return {
        "id": eid, "asset": asset, "factor": "B1" if asset == "Bitcoin" else "G1", "title": f"test {eid}",
        "state": state, "first_seen": made.isoformat(),
        "earliest_report": (made - timedelta(minutes=news_offset_min)).isoformat(),
        "sources": [{"organisation": o, "found_at": (made - timedelta(minutes=1)).isoformat()} for o in orgs],
        "prediction": {"direction": direction, "forecast": {
            "made": made.isoformat(), "low": sign * mid * 0.6, "mid": sign * mid, "high": sign * mid * 1.5,
            "window_hours": window, "probability": prob}},
        "outcome": {"result": {"verdict": "tracking"}},
    }
