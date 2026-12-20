"""Bitcoin forward portfolios (paper/btc_forward.py): frozen rules, carry accounting, momentum, no look-ahead."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from paper import btc_forward as bf

CFG = json.loads((Path(__file__).resolve().parents[1] / "config.json").read_text())
T0 = datetime(2027, 1, 10, 0, 2, tzinfo=timezone.utc)


class Venue:
    """Minimal fake of the public Kraken Futures API, fully controllable."""

    def __init__(self, price=50000.0, funding=2e-5, closes=None):
        self.mark = self.index = price
        self.funding = funding                       # relative rate per hour, constant unless rates is set
        self.rates = None
        self.closes = closes                         # {day: close}
        self.highs = []
        self.now = T0
        self.urls = []

    def ticker(self, sym):
        return {"mark": self.mark, "index": self.index, "bid": self.mark - 1, "ask": self.mark + 1,
                "funding_rel_current": self.funding}

    def funding_history(self, sym):
        if self.rates is not None:
            return self.rates, 1.0
        start = self.now.replace(minute=0, second=0, microsecond=0) - timedelta(days=10)
        return [(start + timedelta(hours=h), self.funding) for h in range(24 * 10 + 1)], 1.0

    def order_book(self, sym):
        m = self.mark
        return {"bids": [(m - 1 - i, 5.0) for i in range(50)], "asks": [(m + 1 + i, 5.0) for i in range(50)]}

    def candles(self, sym, res, start, end):
        return [(start, self.mark, h, self.mark, self.mark) for h in self.highs]

    def get(self, url, **_):
        self.urls.append(url)
        to = int(url.split("to=")[1])
        out = [{"time": int(d.timestamp() * 1000), "open": c, "high": c, "low": c, "close": str(c)}
               for d, c in sorted(self.closes.items()) if d.timestamp() <= to]
        return {"candles": out}


def closes(trend, n=200, end=T0, vol=0.02):
    """Daily closes up to and including the day before 'end', plus one for 'end' itself (still forming)."""
    d0 = end.replace(hour=0, minute=0) - timedelta(days=n)
    out, p = {}, 40000.0
    for i in range(n + 1):
        out[d0 + timedelta(days=i)] = p
        p *= 1 + trend + (vol if i % 2 else -vol)
    return out


def eng(tmp, v):
    return bf.Forward(CFG, v, tmp / "forward", tmp / "docs", sleep=lambda s: None)


def launch(tmp, v, at=T0 - timedelta(hours=1)):
    """Launch the day before, so the next run (after 00:00) is a decision."""
    v.now = at
    return eng(tmp, v).run(at)


def test_rules_frozen_hash_stops_portfolios(tmp_path, monkeypatch):
    v = Venue(closes=closes(0.01))
    launch(tmp_path, v)
    monkeypatch.setitem(bf.RULES["carry"], "enter_above", 0.01)
    st = eng(tmp_path, v).run(T0)
    assert all("rules changed" in p["halted"] for p in st["pf"].values())
    assert all(p["trades"] == 0 for p in st["pf"].values())


def test_no_decision_on_launch_day(tmp_path):
    v = Venue(funding=5e-5, closes=closes(0.01))
    st = launch(tmp_path, v)
    assert all(p["trades"] == 0 for p in st["pf"].values())


def test_carry_entry_costs_both_legs_and_collateral(tmp_path):
    v = Venue(funding=2e-5, closes=closes(0.0))       # 2e-5/h = 17.5%/yr > 5%
    launch(tmp_path, v)
    v.now = T0
    st = eng(tmp_path, v).run(T0)
    bc = st["pf"]["BC"]
    assert bc["in_trade"] and bc["spot_qty"] > 0 and bc["perp_qty"] == -bc["spot_qty"]
    eq = bf.equity(bc, v.mark, v.index)
    spot_val = bc["spot_qty"] * v.index
    assert 0.74 < spot_val / 10000 < 0.76               # 75% of capital in spot, the rest is perp collateral
    assert bc["cash"] / (-bc["perp_qty"] * v.mark) > 0.30
    # spot taker 0.40% + 5 bp on 7,500, perp taker 0.05% + 3 bp + 1$ half-spread on 7,500
    assert 30 + 3.75 + 3.75 < 10000 - eq < 30 + 3.75 + 3.75 + 2.25 + 0.5 + 2
    assert bc["fees"] > 30


def test_carry_funding_sign_and_reversal_exit(tmp_path):
    v = Venue(funding=2e-5, closes=closes(0.0))
    launch(tmp_path, v)
    v.now = T0
    e = eng(tmp_path, v)
    e.run(T0)
    st = e.run(T0 + timedelta(hours=10))
    bc = st["pf"]["BC"]
    q = -bc["perp_qty"]
    assert bc["funding"] == pytest.approx(q * v.mark * 2e-5 * 10, rel=0.01)  # short receives
    # funding turns negative: the short now pays, and the 7-day mean eventually falls below 0 -> exit at a daily decision
    v.funding = -3e-5
    t1 = T0 + timedelta(days=1)
    v.now = t1
    st = eng(tmp_path, v).run(t1)
    assert st["pf"]["BC"]["funding"] < bc["funding"] + 1e-9        # paid over the last 14 h
    assert not st["pf"]["BC"]["in_trade"]                          # constant history now -3e-5 -> mean < 0
    assert st["pf"]["BC"]["spot_qty"] == 0 and st["pf"]["BC"]["perp_qty"] == 0


def test_carry_stays_between_thresholds(tmp_path):
    v = Venue(funding=2e-5, closes=closes(0.0))
    launch(tmp_path, v)
    v.now = T0
    eng(tmp_path, v).run(T0)
    v.funding = 2e-6                                   # 1.75%/yr: below entry, above exit -> stay in
    t1 = T0 + timedelta(days=1)
    v.now = t1
    st = eng(tmp_path, v).run(t1)
    assert st["pf"]["BC"]["in_trade"] and st["pf"]["BC"]["trades"] == 1


def test_margin_rebalance_on_rally(tmp_path):
    v = Venue(funding=2e-5, closes=closes(0.0))
    launch(tmp_path, v)
    v.now = T0
    eng(tmp_path, v).run(T0)
    v.mark = v.index = 50000 * 1.12                    # +12%: short loses, margin ratio ~ 0.33-0.12 / 1.12 < 0.20
    st = eng(tmp_path, v).run(T0 + timedelta(minutes=5))
    bc = st["pf"]["BC"]
    assert bc["rebalances"] == 1 and bc["perp_qty"] == -bc["spot_qty"]
    assert 0.30 < bc["cash"] / (-bc["perp_qty"] * v.mark) < 0.36
    assert bc["halted"] is None


def test_liquidation_on_gap_is_kill(tmp_path):
    v = Venue(funding=2e-5, closes=closes(0.0))
    launch(tmp_path, v)
    v.now = T0
    eng(tmp_path, v).run(T0)
    v.highs = [50000 * 1.40]                           # intrahour spike +40% between runs
    v.mark = v.index = 50000 * 1.05
    st = eng(tmp_path, v).run(T0 + timedelta(minutes=5))
    bc = st["pf"]["BC"]
    assert bc["margin_breaches"] == 1 and "margin breach" in bc["halted"]
    assert bc["perp_qty"] == 0 and bc["spot_qty"] == 0


def test_momentum_long_when_trending_up_sized_by_vol(tmp_path):
    v = Venue(funding=0.0, closes=closes(0.005))
    launch(tmp_path, v)
    v.now = T0
    st = eng(tmp_path, v).run(T0)
    bm, bv = st["pf"]["BM"], st["pf"]["BV"]
    w, info = bf.momentum_weight(bf.index_daily(v, T0, 200))
    assert info["momentum_30d"] > 0 and 0 < w <= 1
    assert bm["weight"] == pytest.approx(w) and bm["perp_qty"] > 0
    assert bv["weight"] == pytest.approx(w)           # benchmark holds the same size without the filter


def test_momentum_flat_when_trending_down_benchmark_still_long(tmp_path):
    v = Venue(funding=0.0, closes=closes(-0.005))
    launch(tmp_path, v)
    v.now = T0
    st = eng(tmp_path, v).run(T0)
    assert st["pf"]["BM"]["perp_qty"] == 0 and st["pf"]["BM"]["weight"] == 0
    assert st["pf"]["BV"]["perp_qty"] > 0


def test_momentum_ignores_todays_forming_candle(tmp_path):
    c = closes(0.0)
    c[T0.replace(hour=0, minute=0)] = 1.0              # absurd value for today's (forming) candle
    v = Venue(closes=c)
    got = bf.index_daily(v, T0, 200)
    assert got[-1][0] < T0.replace(hour=0, minute=0) and all(x > 100 for _, x in got)


def test_carry_signal_uses_only_completed_periods():
    day = T0.replace(hour=0, minute=0)
    rates = [(day - timedelta(hours=h), 1e-5) for h in range(1, 24 * 8)] + [(day, 1.0)]  # future/forming rate is huge
    sig, n = bf.carry_signal(rates, 1.0, day)
    assert n == 168 and sig == pytest.approx(1e-5 * 8760)


def test_one_decision_per_day_and_long_pays_funding(tmp_path):
    v = Venue(funding=1e-5, closes=closes(0.005))
    launch(tmp_path, v)
    v.now = T0
    e = eng(tmp_path, v)
    e.run(T0)
    st = e.run(T0 + timedelta(hours=5))
    assert st["pf"]["BM"]["trades"] == 1 and st["pf"]["BM"]["funding"] < 0
    recs = [json.loads(x) for x in (tmp_path / "forward" / "ledger.jsonl").read_text().splitlines()]
    assert sum(1 for r in recs if r.get("type") == "decision" and r["pf"] == "BM") == 1


def test_page_and_files_only_in_own_folders(tmp_path):
    v = Venue(funding=2e-5, closes=closes(0.005))
    launch(tmp_path, v)
    v.now = T0
    eng(tmp_path, v).run(T0)
    files = sorted(str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*") if p.is_file())
    assert files == ["docs/forward.json", "forward/ledger.jsonl", "forward/state.json"]
    page = json.loads((tmp_path / "docs" / "forward.json").read_text())
    assert page["paper_only"] and page["metrics"]["days"] == 0 and "note" in page["metrics"]
    assert set(page["portfolios"]) == {"BC", "BM", "BV"} and page["hold"]["equity"] > 0


def test_metrics_and_evaluate_need_enough_days(tmp_path):
    daily = [{"d": str(i), "hold": 10000 * (1.001 ** i) * (1.01 if i % 2 else 0.99), "BC": 10000 * 1.0002 ** i,
              "BM": 10000 * 1.0008 ** i, "BV": 10000 * 1.0005 ** i} for i in range(40)]
    m = bf.metrics(daily)
    assert m["days"] == 39 and m["BC"]["sharpe"] is not None and "beta" in m["BM"]
    assert bf.metrics(daily[:10])["days"] == 9 and "BC" not in bf.metrics(daily[:10])
    st = {"daily": daily, "pf": {k: {"halted": None, "margin_breaches": 0} for k in ("BC", "BM", "BV")}}
    (tmp_path / "s.json").write_text(json.dumps(st))
    ev = bf.evaluate(tmp_path / "s.json", 0.04)
    assert ev["verdict"]["BC"]["result"].startswith("INCONCLUSIVE")
    assert ev["verdict"]["BM"]["result"].startswith("INCONCLUSIVE")
