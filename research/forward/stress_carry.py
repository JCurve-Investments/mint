#!/usr/bin/env python3
"""Stress test of the Carry portfolio (paper/btc_forward.py, the real code) on adverse Bitcoin paths.

Paths are synthetic, sized from the worst moves in the development period (2020-01 to 2025-06, Yahoo BTC daily;
funding from the Binance 8h proxy). The holdout (2025-07 onward) is not used. Paper only.

Run from the repo root:  python3 research/forward/stress_carry.py   -> research/forward/CARRY_STRESS.md / .json
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from paper import btc_forward as bf  # noqa: E402

CFG = json.loads((REPO / "paper" / "config.json").read_text())
T0 = datetime(2027, 1, 10, 0, 2, tzinfo=timezone.utc)      # first decision (carry enters here)
P0 = 50000.0
F_IN = 1.5e-5                                               # 13%/yr: in the trade before the stress starts


class PathVenue:
    """Kraken-like public data driven by price(t), spike(t) (intrahour high) and funding(t) functions."""

    def __init__(self, price, funding=lambda t: F_IN, spike=None, down=()):
        self.price, self.funding, self.spike, self.down = price, funding, spike or (lambda t: 0.0), down
        self.now = T0

    def ticker(self, sym):
        p = self.price(self.now)
        return {"mark": p, "index": p, "bid": p - 1, "ask": p + 1, "funding_rel_current": self.funding(self.now)}

    def funding_history(self, sym):
        h0 = self.now.replace(minute=0, second=0, microsecond=0)
        return [(h0 - timedelta(hours=h), self.funding(h0 - timedelta(hours=h))) for h in range(24 * 12, -1, -1)], 1.0

    def order_book(self, sym):
        p = self.price(self.now)
        return {"bids": [(p - 1 - i * 2, 3.0) for i in range(100)], "asks": [(p + 1 + i * 2, 3.0) for i in range(100)]}

    def candles(self, sym, res, start, end):
        out, t = [], start
        while t < end:
            hi = max(self.price(t + timedelta(minutes=m)) for m in range(0, 60, 5))
            hi = max(hi, self.price(t) * (1 + self.spike(t)))
            out.append((t, self.price(t), hi, self.price(t), self.price(t + timedelta(minutes=59))))
            t += timedelta(hours=1)
        return out

    def get(self, url, **_):
        d0 = T0.replace(hour=0, minute=0) - timedelta(days=200)
        return {"candles": [{"time": int((d0 + timedelta(days=i)).timestamp() * 1000), "close": str(P0)} for i in range(260)]}


def ramp(start, hours, total, back=None):
    """Price path: flat P0, then a linear move of `total` over `hours` from `start`; optional give-back."""
    def f(t):
        x = (t - start).total_seconds() / 3600
        if x <= 0:
            return P0
        up = P0 * (1 + total * min(1.0, x / hours))
        if back is not None and x > hours:
            return up * (1 - back * min(1.0, (x - hours) / hours))
        return up
    return f


def run(name, price, funding=lambda t: F_IN, spike=None, hours=72, step_min=60, down=(), note=""):
    import tempfile
    tmp = Path(tempfile.mkdtemp())
    v = PathVenue(price, funding, spike)
    eng = lambda: bf.Forward(CFG, v, tmp / "fw", tmp / "docs", sleep=lambda s: None)  # noqa: E731
    v.now = T0 - timedelta(hours=1)
    eng().run(v.now)
    t, end = T0, T0 + timedelta(hours=hours)
    min_ratio, worst_eq, peak = 9.0, 1e9, 0.0
    max_dd = 0.0
    while t <= end:
        if not any(a <= t < b for a, b in down):
            v.now = t
            st = eng().run(t)
            bc = st["pf"]["BC"]
            r = bf.margin_ratio(bc, v.price(t))
            if r is not None:
                min_ratio = min(min_ratio, r)
            eq = bf.equity(bc, v.price(t), v.price(t))
            peak = max(peak, eq)
            max_dd = min(max_dd, eq / peak - 1)
        t += timedelta(minutes=step_min)
    bc = st["pf"]["BC"]
    recs = [json.loads(x) for x in (tmp / "fw" / "ledger.jsonl").read_text().splitlines()]
    for r in recs:                                       # the ratio seen before each emergency response counts too
        if r.get("type") == "rebalance" and r.get("margin_ratio_before") is not None:
            min_ratio = min(min_ratio, r["margin_ratio_before"])
        if r.get("type") == "liquidation":
            min_ratio = min(min_ratio, 0.0)
    eq = bf.equity(bc, v.price(v.now), v.price(v.now))
    return {"scenario": name, "note": note, "liquidated": bc["margin_breaches"] > 0, "halted": bc["halted"],
            "emergency_reductions": sum(1 for r in recs if r.get("type") == "rebalance" and "below" in r.get("why", "")),
            "transfers": sum(1 for r in recs if r.get("type") == "transfer_arrived"),
            "min_margin_ratio_futures_only": None if min_ratio == 9.0 else round(min_ratio, 3),
            "end_equity": round(eq, 2), "pnl": round(eq - 10000, 2), "max_drawdown_pct": round(max_dd * 100, 2),
            "fees": round(bc["fees"], 2), "funding": round(bc["funding"], 2), "in_trade_at_end": bc["in_trade"],
            "hedge_btc_end": round(-bc["perp_qty"], 4)}


def scenarios():
    s0 = T0 + timedelta(hours=2)
    out = []
    # 1. worst one-day rally of the development period (19 Mar 2020: close +18.2%, intraday high +20.8%)
    out.append(run("Worst 1-day rally, 5-minute runs", ramp(s0, 24, 0.182), step_min=5, hours=30,
                   spike=lambda t: 0.02 if s0 + timedelta(hours=11) <= t < s0 + timedelta(hours=12) else 0.0,
                   note="+18.2% close, +20.8% intraday peak (19 Mar 2020)"))
    out.append(run("Worst 1-day rally, engine down 6 h over the peak", ramp(s0, 24, 0.182), step_min=5, hours=30,
                   spike=lambda t: 0.02 if s0 + timedelta(hours=11) <= t < s0 + timedelta(hours=12) else 0.0,
                   down=[(s0 + timedelta(hours=8), s0 + timedelta(hours=14))], note="same path, no runs for 6 hours"))
    # 2. worst 7-day and 30-day rallies
    out.append(run("Worst 7-day rally", ramp(s0, 24 * 7, 0.389), hours=24 * 9, note="+38.9% (Jan 2021)"))
    out.append(run("Worst 30-day rally", ramp(s0, 24 * 30, 1.204), hours=24 * 32, note="+120% (Dec 2020 - Jan 2021)"))
    # 3. instant gaps while the engine is down (no chance to react)
    for g in (0.20, 0.25, 0.30, 0.33, 0.40):
        out.append(run(f"Gap +{int(g * 100)}% while engine is down", ramp(s0, 1, g), hours=12,
                       down=[(s0 - timedelta(minutes=30), s0 + timedelta(hours=2))], note="jump between two runs"))
    # 4. funding reversals
    out.append(run("Funding reversal (FTX-like)", lambda t: P0, hours=24 * 10,
                   funding=lambda t: F_IN if t < s0 else -0.188 / 8760, note="-18.8%/yr for 10 days (Nov 2022 proxy)"))
    out.append(run("Funding shock: -93%/yr for a day, then -19%/yr", lambda t: P0, hours=24 * 10,
                   funding=lambda t: F_IN if t < s0 else (-0.93 / 8760 if t < s0 + timedelta(days=1) else -0.19 / 8760),
                   note="worst single proxy day, then the worst week"))
    # 5. crash (short gains, futures wallet swells, excess moves to spot only after the transfer delay)
    out.append(run("Crash -37% in a day", ramp(s0, 24, -0.37), hours=24 * 4, note="12 Mar 2020"))
    # 6. rally then give-back (whipsaw costs)
    out.append(run("Rally +30% then back -23%", ramp(s0, 24 * 3, 0.30, back=0.23), hours=24 * 8, note="up 3 days, down 3 days"))
    # 7. delayed decisions: engine down for the whole first day after a rally starts
    out.append(run("Rally +25% with a 24-hour outage", ramp(s0, 24, 0.25), hours=24 * 3,
                   down=[(s0, s0 + timedelta(hours=24))], note="first run after the outage sees the whole move"))
    return out


def main():
    res = scenarios()
    here = Path(__file__).resolve().parent
    (here / "CARRY_STRESS.json").write_text(json.dumps(res, indent=1))
    lines = ["# Carry stress test (paper/btc_forward.py, rules " + bf.RULES["version"] + ")", "",
             "Generated by `research/forward/stress_carry.py`. It runs the real Carry code on synthetic adverse paths",
             "sized from the worst moves of the development period (2020-01 to 2025-06). The holdout period is not used.",
             "Start: in the trade with $10,000 (about $7,500 of BTC spot, $2,500 in the futures wallet, 1/3 margin).",
             "Margin is the futures wallet alone. Unrealised spot gains never count; money reaches the futures wallet",
             "only by a simulated transfer that takes 60 minutes. Spot prices are estimates (index plus or minus 0.05%).", "",
             "| Scenario | Path | Liquidated | Emergency cuts | Min margin (futures only) | Worst drop | P&L | Fees | Funding | End hedge (BTC) |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        lines.append(f"| {r['scenario']} | {r['note']} | {'**yes**' if r['liquidated'] else 'no'} | {r['emergency_reductions']} | "
                     f"{r['min_margin_ratio_futures_only'] if r['min_margin_ratio_futures_only'] is not None else '–'} | "
                     f"{r['max_drawdown_pct']}% | ${r['pnl']:,.2f} | ${r['fees']:,.2f} | ${r['funding']:,.2f} | {r['hedge_btc_end']} |")
    (here / "CARRY_STRESS.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
