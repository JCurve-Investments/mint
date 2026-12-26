"""Made-up worlds with planted faults. python3 -B -m pytest -q test_compare.py"""
import copy, json, math, os, random, sys
from datetime import date, datetime, timedelta, timezone
import pytest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare as C
F, X = C.F, C.X
UTC, ONE, H = timezone.utc, timedelta(days=1), timedelta(hours=1)
T0 = datetime(2027, 1, 1, tzinfo=UTC)


class World:
    """Hourly Bitcoin and daily gold with trends; the logs of the three tests as they would stand at any moment."""

    def __init__(self, seed=1, days=80, spike=None, bend=None, drifts=(-.0006, .0009, .0012), shake=.006):
        g = random.Random(seed)
        self.days, warm = days, 335
        p, x, drift = [], 40000., 0.
        for i in range(24 * (warm + days) + 1):
            if i % (24 * 25) == 0:
                drift = g.choice(drifts)
            x *= math.exp(drift + g.gauss(0, shake))
            if bend and i > 24 * (warm + bend):                                 # the mark at the end of day `bend` itself is still the same
                x *= 1.0004
            p.append(x)
        p = [49000 * x / p[24 * warm] for x in p]                             # a price of today's size at the start, so that whole fund shares can be bought
        self.p, self.t0 = p, T0 - warm * ONE
        self.hi = [max(a, b) for a, b in zip(p, p[1:])]
        if spike:
            self.hi[24 * (warm + spike) + 9] = 3.5 * p[24 * (warm + spike) + 9]
        self.gold, z = {}, 3000.
        for k in range(-420, days):
            d = C.START + k * ONE
            z *= math.exp(.0006 + g.gauss(0, .007))
            if X.nyse(d):
                self.gold[str(d)] = z
        self.g = g
        self.drop, self.crash, self.silent, self.bill_lag = set(), {}, None, 0
        self._decide()

    def at(self, t):
        return self.p[int((t - self.t0) / H)]

    def _decide(self):
        """FWD-LONG200's own rows (the original brake is not needed for the tests)."""
        R, held = [], {}
        for k in range(-3, self.days):
            d = C.START + k * ONE
            for h in (0, 6, 12, 18):
                t = datetime(d.year, d.month, d.day, h, tzinfo=UTC)
                q = [self.at(t - i * ONE) for i in range(300, -1, -1)]
                v, low, on = X.swing(q), q[-1] < sum(q[-200:]) / 200, q[-1] > q[-31]
                R.append(self._row(t, f"btc {h:02d}", int(on), q[-1], v, "no trend" * (not on) + "trend up" * on + (", below 200-day average" if low else ", above 200-day average"), "", held, C.wish(int(on), v, .4, 365, low, False)))
                if h == 6:
                    s = [x for x in sorted(self.gold) if x < str(d)]
                    c = [self.gold[x] for x in s][-300:]
                    on = sum(c[-50:]) / 50 > sum(c[-200:]) / 200
                    last = next((r for r in reversed(R) if r["book"] == "gold"), None)
                    fresh = not last or last["note"] < s[-1]
                    v = X.swing(c)
                    R.append(self._row(t, "gold", int(on), c[-1], v, ("trend up" if on else "no trend") if fresh else "no new session", s[-1], held, C.wish(int(on), v, .12, 252, False, False) if fresh else held.get("gold", 0.)))
        self.rows = R

    def _row(self, t, book, on, px, v, reason, note, held, w):
        n = w if abs(w - held.get(book, 0.)) > .2 or w == 0 else held.get(book, 0.)
        before = held.get(book, 0.)
        held[book] = n
        return dict(decision_utc=C.stamp(t), book=book, model="200-day rule", signal=str(on), price=repr(px), volatility=repr(round(v, 8)), reason=reason, note=note, held_weight=repr(round(n, 6)), target_weight=repr(round(w, 6)), book_equity="1.0", book_peak="1.0", quote="", action="none" if n == before else "trade", hash=f"h{C.stamp(t)}{book}{px:.6f}")

    # what the logs hold at `now`
    def long200(self, now):
        R = [r for r in self.rows if r["decision_utc"] <= C.stamp(now - timedelta(minutes=10)) and r["decision_utc"] not in self.drop]
        D = {str(C.START + k * ONE): dict(void="", hash="x") for k in range(-3, self.days) if T0 + (k + 1) * ONE + 6 * H < now}
        return dict(decisions=R, days=D, gold={k: v for k, v in self.gold.items() if k < str(now.date()) and k > "2026-12-10"})

    def refined(self, now):
        out, base = {}, self.long200(now)
        for k in range(self.days):
            d = C.START + k * ONE
            if T0 + (k + 1) * ONE + 13 * H > now or self.silent and str(d) >= self.silent:
                break
            t = T0 + k * ONE
            i = int((t - self.t0) / H)
            r = dict(day=str(d), price=self.p[i:i + 25], contract=[1.0005 * x for x in self.p[i:i + 25]], high=[1.0005 * x for x in self.hi[i:i + 24]], low=[1.0005 * min(a, b) for a, b in zip(self.p[i:i + 24], self.p[i + 1:i + 25])], funding=.03, bill=.04 / 365, best_mint=.001, notes=[],
                     gold=[[str(d), self.gold[str(d)], .5]] if str(d) in self.gold else [])
            if k == 0:
                s = max(x for x in self.gold if x < str(d))
                r["gold_before"] = [s, self.gold[s], .5]
            r["hash"] = C.digest(r)
            out[str(d)] = r
        return out

    def mix(self, now):
        K = X.Known()
        for k in range(-330, self.days):
            d = C.START + k * ONE
            if datetime(d.year, d.month, d.day, tzinfo=UTC) + ONE + 12 * H + H / 2 > now:
                break
            for h in (15, 16):
                t = datetime(d.year, d.month, d.day, h, tzinfo=X.NY).astimezone(UTC)
                K.add("ny", d, str(h), self.at(t))
            if d.weekday() < 5 and datetime(d.year, d.month, d.day, tzinfo=UTC) + ONE + 12 * H + H / 2 + self.bill_lag * ONE <= now:      # FRED publishes a day's rate a day or more later
                K.add("bill", d, "", 4.2 + .01 * (k % 7))
            if X.nyse(d) and k > -25:
                c = K.num("ny", d, "16")
                K.add("px", d, "BTC=F", c * (1.02 if k % 40 > 15 else 1.001))
                if k >= 0:
                    K.add("px", d, "IBIT", c / 1700)
                    K.add("px", d, "BITI", 2e6 / c)
                    K.add("px", d, "GLDM", self.gold[str(d)] / 50, **({"div": .1} if k == 20 else {}))
            if k >= 0:
                K.add("l2", d, "", .001)
                K.add("crashto", d, "", 1)
        for i, (day, seen, v) in self.crash.items():
            if seen <= now:
                K.add("crash", i, "", v, day=day)
        for r in self.long200(now)["decisions"]:
            if r["book"] == "gold":
                K.add("gold", r["decision_utc"][:10], "", float(r["held_weight"]), v=float(r["volatility"]), note=r["note"])
        return K


@pytest.fixture
def live(monkeypatch, tmp_path):
    def go(w, times, folder="a", quote=lambda buy: None):
        monkeypatch.setattr(C, "LOG", str(tmp_path / folder))
        monkeypatch.setattr(C, "guard", lambda: None)
        for now in times:
            monkeypatch.setattr(C, "utcnow", lambda now=now: now)
            monkeypatch.setattr(F, "paper_test", lambda T, now=now: w.long200(now))
            monkeypatch.setattr(C, "refined_days", lambda now=now: w.refined(now))
            monkeypatch.setattr(C, "mix_inputs", lambda now=now: w.mix(now))
            monkeypatch.setattr(C, "live_quote", lambda buy, now=now: w.at(now.replace(minute=0)) * (1.0004 if buy else .9996))
            monkeypatch.setattr(C, "price_at_three", lambda d: w.at(datetime(d.year, d.month, d.day, 15, tzinfo=X.NY).astimezone(UTC)))
            C.run()
        return {n: C.read_csv(n, c) for n, c in (("trend_daily", C.DAILY), ("core_daily", C.DAILY), ("trend_trades", C.TRADES), ("core_trades", C.TRADES), ("decisions", C.DEC))}
    return go


def every(days, hours=(0, 6, 12, 18), minute=24):
    return [T0 + k * ONE + h * H + timedelta(minutes=minute) for k in range(days) for h in hours] + [T0 + k * ONE + 13 * H + timedelta(minutes=5) for k in range(days)] + [T0 + k * ONE + 20 * H + timedelta(minutes=15) for k in range(days)]


def test_every_run_equals_the_last_run(live):
    w = World(3, 45)
    a = live(w, sorted(every(45)))
    C.verify()
    assert len(a["trend_daily"]) == 2 * 44 and len(a["core_daily"]) == 44
    assert len(a["decisions"]) > 5 * 44
    assert any(r["held_weight"] != r["held_before"] for r in a["decisions"])
    assert all(r["on_time"] == "1" for r in a["decisions"])
    assert all(r["logged_utc"] < r["decision_utc"][:11] + "21:00:00Z" for r in a["decisions"] if r["account"] == C.CORE)      # before New York's close, where it fills
    assert all(r["quote"] for r in a["decisions"] if r["book"].startswith("btc 0") and r["held_weight"] != r["held_before"])
    b = live(w, [T0 + 45 * ONE], "b")                                          # everything at once, late: same sizes, no quotes
    s = lambda z: [(r["decision_utc"], r["book"], r["held_weight"]) for r in z["decisions"]]
    assert sorted(s(a)) == sorted(s(b)) and any(r["on_time"] == "0" for r in b["decisions"] if r["account"] == C.CORE)
    assert all(abs(float(x["equity"]) - float(y["equity"])) < 40 for x, y in zip(a["trend_daily"], b["trend_daily"]))
    assert any("written down late" in r["note"] for r in b["trend_daily"])
    for x, y in zip(a["core_daily"], b["core_daily"]):
        assert x["equity"] == y["equity"]


def test_parts_and_places_add_up(live):
    a = live(World(5, 60), sorted(every(60)))
    for f in ("trend_daily", "core_daily"):
        e = {}
        for r in a[f]:
            v = e.get(r["account"], 10000.) + float(r["bitcoin"]) + float(r["gold"]) + float(r["other"])
            assert abs(v - float(r["equity"])) < 1e-3
            e[r["account"]] = float(r["equity"])
            z = json.loads(r["places"])
            assert abs(sum(v for k, v in z.items() if k != "contract") - float(r["equity"])) < .01
            assert abs(float(r["realised"]) + float(r["unrealised"]) - float(r["equity"]) + 10000) < 1e-4
    n = {}
    for t in a["trend_trades"] + a["core_trades"]:                             # units bought less sold are the units held
        k = t["account"], t["asset"] if t["asset"] != "other" else t["leg"]
        n[k] = n.get(k, 0.) + float(t["units"])
    last = {r["account"]: r for r in a["trend_daily"] + a["core_daily"]}
    for b in (C.GROWTH, C.FULL):
        assert abs(n[b, "bitcoin"] - float(last[b]["btc_units"])) < 1e-6
        assert abs(n[b, "gold"] - float(last[b]["gold_units"])) < 1e-5
    assert abs(n.get((C.CORE, "gold"), 0) - float(last[C.CORE]["gold_units"])) < 1e-6


def test_later_prices_change_nothing_before(live):
    a, b = live(World(7, 40), sorted(every(40))), live(World(7, 40, bend=30), sorted(every(40)), "b")
    x, y = a["trend_daily"][:2 * 30], b["trend_daily"][:2 * 30]
    assert [r["equity"] for r in x] == [r["equity"] for r in y]
    assert a["trend_daily"][-1]["equity"] != b["trend_daily"][-1]["equity"]


def test_forced_closing_stays_closed_until_the_refill(live, capsys):
    a = live(World(9, 20, spike=8), sorted(every(20)))
    t = [r for r in a["trend_trades"] if r["account"] == C.FULL]
    c = [r for r in t if r["cause"] == "closed by the exchange"]
    o = [r for r in t if r["cause"] == "reopened after the refill"]
    assert len(c) == 1 and c[0]["t"] == "2027-01-09T09:00:00Z" and o          # a Saturday: money arrives on Monday 16:00
    assert o[0]["t"] == "2027-01-11T18:00:00Z"
    assert not [r for r in t if r["leg"] == "contract" and c[0]["t"] < r["t"] < o[0]["t"]]
    assert "would have closed" in capsys.readouterr().out


def test_crash_income_counts_once_also_when_late(live):
    w = World(9, 20)
    w.crash = {"a": ("2027-01-05", T0 + 5 * ONE, .01), "b": ("2027-01-06", T0 + 9 * ONE, .02)}
    a = live(w, sorted(every(20)))
    for b in C.BOOKS:
        R = [r for r in a["trend_daily"] + a["core_daily"] if r["account"] == b]
        d = {r["day"]: float(r["crash"]) for r in R}
        assert d["2027-01-04"] == 0 and d["2027-01-05"] > 80 and d["2027-01-07"] == d["2027-01-05"]
        assert d["2027-01-08"] == d["2027-01-07"] and d["2027-01-09"] > d["2027-01-08"] + 150 and d["2027-01-19"] == d["2027-01-09"], b


def test_missed_decision_is_said(live):
    w = World(3, 12)
    w.drop = {"2027-01-05T12:00:00Z"}
    a = live(w, sorted(every(12)))
    n = {r["day"]: r["note"] for r in a["trend_daily"]}
    assert "missed a decision" in n["2027-01-05"] and "missed" not in n["2027-01-06"]


def test_a_silent_source_makes_the_day_wait(live, capsys):
    w = World(3, 12)
    w.silent = "2027-01-06"
    a = live(w, sorted(every(12)))
    assert a["trend_daily"][-1]["day"] == "2027-01-05" and a["core_daily"][-1]["day"] == "2027-01-05"
    assert "LATE" in capsys.readouterr().out
    w.silent = None
    a = live(w, [T0 + 12 * ONE])
    assert a["trend_daily"][-1]["day"] == "2027-01-11"


@pytest.mark.parametrize("lag", [1, 2, 4])
def test_a_rate_published_later_stops_nothing(live, lag):
    w = World(3, 25)
    w.bill_lag = lag
    a = live(w, sorted(every(25)))
    assert len(a["core_daily"]) >= 24 - lag - 3 and len(a["trend_daily"]) == 48
    C.verify()


@pytest.mark.parametrize("name", ["trend_daily", "core_trades", "decisions", "trend_trades"])
def test_altered_row_stops(live, name):
    w = World(3, 12)
    live(w, sorted(every(12)))
    f = f"{C.LOG}/{name}.csv"
    s = open(f).read().splitlines(keepends=True)
    for bad in (s[:3] + s[4:], s[:3] + [s[3].replace("2027-01", "2027-02", 1)] + s[4:], s[:-1] + [s[-1][:20]]):
        open(f, "w").writelines(bad)
        with pytest.raises(SystemExit) as e:
            C.verify()
        assert "STOP" in str(e.value)


def test_upstream_change_stops(live):
    w = World(3, 12)
    live(w, sorted(every(6)))
    i = int((T0 + 3 * ONE + 5 * H - w.t0) / H)
    w.p[i] *= 1.01
    with pytest.raises(SystemExit) as e:
        live(w, [T0 + 8 * ONE])
    assert "changed after it was read" in str(e.value)


def test_brake_is_the_corrected_one():
    assert C.trades_now(.3, .4, False, False, True, False)                     # a switch of the brake trades at once
    assert not C.trades_now(.3, .4, False, False, False, False)
    assert C.trades_now(.1, 0., False, False, False, False)                    # every entry trades
    assert C.wish(1, .01, .40, 365, False, False) == .85 and C.wish(1, .01, .40, 365, False, True) == .5


def test_refined_mint_is_reproduced():
    """The same class at full size, without crash dollars and without the repair, is FWD-REFINED's own account to the last digit."""
    w = World(3, 40, spike=25)
    L = w.long200(T0 + 60 * ONE)
    D = [w.refined(T0 + 60 * ONE)[str(C.START + k * ONE)] for k in range(40)]
    for r in D:
        S = [F.size_at(L, f"{r['day']}T{h:02d}:00:00Z") for h in (0, 6, 12, 18)]
        r |= dict(size=[x[0] for x in S], vol=[x[1] for x in S], gap=[x[2] for x in S], fund_notes=[], funds=[], funds_before=["", 1., 0.], crash=0.)
    theirs = [r for r in F.walk(copy.deepcopy(D)) if r["book"] == "refined"]
    mine = [a for a, _ in C.trend_walk("x", D, C.Trend(C.MONEY, 1., 0., repaired=False))]
    assert max(abs(float(a["equity"]) - float(b["equity"])) for a, b in zip(mine, theirs)) < 1e-5


def test_a_late_core_leaves_the_trend_accounts_alone(live):
    w = World(3, 40)
    a = live(w, [t for t in sorted(every(40)) if t.hour != 20])                # CORE's own time before the close is never met
    n = {b: sum(C.LATE_TRADE in r["note"] for r in a["trend_daily"] + a["core_daily"] if r["account"] == b) for b in C.BOOKS}
    assert n[C.CORE] > 0 and n[C.GROWTH] == n[C.FULL] == 0
    assert not any(C.counted(C.LATE_TRADE) for _ in "1")
    assert all(r["source_hash"] for r in a["decisions"])


def test_changed_fund_price_stops(live):
    w = World(3, 12)
    live(w, sorted(every(6)))
    d = str(C.START + 3 * ONE)
    w.gold[d] *= 1.05
    with pytest.raises(SystemExit) as e:
        live(w, [T0 + 8 * ONE])
    assert "changed after" in str(e.value)


def test_look_judges_each_account(live, monkeypatch, capsys):
    R = []
    g = random.Random(4)
    for k in range(400):
        for b in C.BOOKS:
            if b == C.CORE and k > 200:
                continue
            m = g.gauss(.0004, .01)
            R.append(dict(day=str(C.START + k * ONE), account=b, **{"return": m * C.SCALE[b] + (.002 if b == C.FULL else 0) + g.gauss(0, .001)}, best_mint=m, bills=0., note=C.LATE_TRADE if k % 3 else "", closed_by_exchange="0"))
    monkeypatch.setattr(C, "verify", lambda: None)
    monkeypatch.setattr(C, "read_csv", lambda n, c: [r for r in R if (r["account"] == C.CORE) == (n == "core_daily")])
    C.look()
    o = capsys.readouterr().out.splitlines()
    assert "not proven" in o[0] and "PASS" in o[1] and "NO LOOK" in o[2]
