#!/usr/bin/env python3
"""FWD-COMPARE: three $10,000 paper accounts beside Best MINT and refined MINT, from 1 January 2027 00:00 UTC. Rules in RULES.md.
Paper only: public prices and the logs of other paper tests in, rows out. No account, login or order exists in this code.

  compare.py run      write down new decisions, then every day whose inputs are complete
  compare.py verify   frozen rules, all chains, and every row and trade worked out again from the saved inputs
  compare.py look     the registered comparison, only after 12, 24 and 36 complete months
  compare.py check    can all logs be read? nothing is saved
  compare.py freeze   once, before the first day
refined.py and mix.py are unchanged copies of the frozen programs of FWD-REFINED and FWD-MIX; their ledger arithmetic and readers are used from here.
Standard library only. A missing input makes the day wait; what was read once is saved and stays."""
import csv, fcntl, hashlib, io, json, math, os, statistics, sys
from datetime import date, datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mix as X  # noqa: E402
import refined as F  # noqa: E402

LOG = f"{HERE}/log"
UTC, ONE = timezone.utc, timedelta(days=1)
Halt, Late = F.Halt, F.Late
START, MONEY = date(2027, 1, 1), 10000.
FROZEN = ("RULES.md", "compare.py", "refined.py", "mix.py")
L200 = F.L2 | dict(model="200-day rule", column="candidate")
REF = dict(branch="claude/project-thread-xkvkx8", dir="research/refine/forward",
           files={"RULES.md": "c4b2622888f63e96b0f15e93db891fe255ee299b30cccbcc0ad2d9e425eefc02", "refined.py": "ce0afd3ed667be4420fab8efe75252a497ba2226e8b6eee10583cfa14df3a0a3"})
MIX = dict(branch="claude/project-thread-vfmj4x", dir="research/grand3/forward_mix",
           files={"RULES.md": "e2f3aba6639bdba2af71426bd1bb3d6e0ecfbc839db61e7441e715d6dc8ac6ed", "mix.py": "4ec10ecfd22f47c8162e8bd4494d2ba9d110bf799a43d540d0a310e5b562bf14"})
GROWTH, FULL, CORE = "refined GROWTH", "full trend, corrected brake, crash orders", "refined CORE without the insurance fund"
BOOKS = (GROWTH, FULL, CORE)
SIZE = {GROWTH: .90, FULL: 1.}                    # size of the trend; crash dollars are .10 in all three
CRASH = .10
SCALE = {GROWTH: .867, FULL: .983, CORE: .576}    # planned swing over Best MINT's 14.26 (12.37, 14.02, 8.21; research/round4), fixed here
LOOKS, PASS, MAX_BAD = (12, 24, 36), .05 / 9, .05
ON_TIME = 60                                      # minutes
FUNDS = ("IBIT", "BITI", "GLDM")
LATE_TRADE, NO_QUOTE = "a trade was written down late", "a trade had no live quote, so the modelled price was used"
ALARM = {GROWTH: 25., FULL: 25., CORE: 15.}       # fall from the best close, in percent, that is reported at once
HURDLE = .38                                      # points a year that Best MINT's log charges too much (FWD-REFINED's rules), times the account's share
CORE_POOLS = dict(trend=.60, res=.20, bill=.10, crash=.10)
CORE_BTC, CORE_GOLD, ZONE, BILL_FEE = .0008, .0005, .02, .0025


def utcnow():
    return datetime.now(UTC)


def stamp(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def when(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


# ------------------------------------------------------------------ the corrected brake (candidate 6 of Round IV, "EVENT")
def wish(on, vol, target, days, low, brake):
    """Size halved first, capped at .85 afterwards."""
    return min(on * min(target / (vol * math.sqrt(days)), 1.) * (.5 if low else 1.) * (.5 if brake else 1.), .85)


def trades_now(w, held, low, was_low, brake, was_brake):
    """More than 20 points off, an exit, a crossing of the 200-day average; and, the correction, every entry and every switch of the brake."""
    return abs(w - held) > .2 or (w == 0 and held > 0) or (low != was_low and w != held) or (w > 0 and (held == 0 or brake != was_brake))


DEC = ["decision_utc", "logged_utc", "on_time", "account", "book", "signal", "price", "volatility", "below_200", "brake", "index", "peak", "wished", "held_before", "held_weight", "quote", "session", "reason",
       "source_hash", "prev", "hash"]


def own_decisions(rows, log, closes, now, quote):
    """New rows of the full-trend account, worked out from what FWD-LONG200 wrote down before the outcome. rows: its "200-day rule" decisions. log: own rows, oldest first."""
    new = []
    mine = lambda: [r for r in log + new if r["account"] == FULL]  # noqa: E731
    if not mine():                                                            # the books begin as the 200-day account holds them
        old = [r for r in rows if r["decision_utc"] < f"{START}T00:00:00Z"]
        for b in ("btc 00", "btc 06", "btc 12", "btc 18", "gold"):
            r = next((r for r in reversed(old) if r["book"] == b), None)
            if r is None:
                raise Late(f"FWD-LONG200 has no decision for {b} before the start")
            e, k = float(r["book_equity"]), float(r["book_peak"])
            was = repr(F.gold_at(dict(decisions=old), r["note"])) if b == "gold" else r["held_weight"]      # what gold's running session still holds
            new.append(dict(decision_utc=r["decision_utc"], logged_utc=stamp(now), on_time=1, account=FULL, book=b, signal=r["signal"], price=r["price"], volatility=r["volatility"],
                            below_200=int("below 200" in r["reason"]), brake=int(e < .85 * k), index=repr(e), peak=repr(k), wished=r["target_weight"], held_before=was, held_weight=r["held_weight"],
                            quote="", session=r["note"] if b == "gold" else "", reason="start: taken over from the 200-day account", source_hash=r["hash"]))
    have = {(r["decision_utc"], r["book"]) for r in mine()}
    for r in rows:
        if r["decision_utc"] < f"{START}T00:00:00Z" or (r["decision_utc"], r["book"]) in have:
            continue
        gold, o = r["book"] == "gold", next(x for x in reversed(mine()) if x["book"] == r["book"])
        px, v, on, held = float(r["price"]), float(r["volatility"]), int(r["signal"]), float(o["held_weight"])
        fresh = r["reason"] != "no new session"
        low = "below 200" in r["reason"]
        if gold:                                                              # index over sessions; a size decided at one close is held from the next close on
            s0 = next(x for x in mine() if x["book"] == "gold")
            e, k = float(s0["index"]), float(s0["peak"])
            days = sorted(d for d in closes if s0["session"] <= d <= r["note"])
            for a, b in zip(days, days[1:]):
                e *= 1 + F.gold_at(dict(decisions=[dict(book="gold", note="", decision_utc="", held_weight=s0["held_before"])] + [dict(book="gold", note=x["session"], decision_utc=x["decision_utc"], held_weight=x["held_weight"]) for x in mine() if x["book"] == "gold"]), a) * (closes[b] / closes[a] - 1)
                k = max(k, e)
        else:
            e = float(o["index"]) * (1 + held * (px / float(o["price"]) - 1))
            k = max(float(o["peak"]), e)
        brake = e < .85 * k
        w = wish(on, v, .12 if gold else .40, 252 if gold else 365, low, brake)
        go = fresh and trades_now(w, held, low, bool(int(o["below_200"])), brake, bool(int(o["brake"])))
        size = w if go else held
        t = when(r["decision_utc"])
        late = now - t > timedelta(minutes=ON_TIME)
        q = ""
        if size != held and not gold and not late:
            try:
                q = repr(quote(size > held))
            except (Late, KeyError, TypeError, ValueError):
                pass                                                          # no quote: the modelled slippage is charged
        new.append(dict(decision_utc=r["decision_utc"], logged_utc=stamp(now), on_time=int(not late), account=FULL, book=r["book"], signal=on, price=r["price"], volatility=r["volatility"], below_200=int(low), brake=int(brake),
                        index=repr(e), peak=repr(k), wished=repr(round(w, 6)), held_before=o["held_weight"], held_weight=repr(round(size, 6)), quote=q, session=r["note"] if gold else "", reason=r["reason"], source_hash=r["hash"]))
    return new


def live_quote(buy):
    q = F.web("https://api.exchange.coinbase.com/products/BTC-USD/ticker")
    p = float(q["ask"] if buy else q["bid"])
    if not 0 < p < math.inf:
        raise ValueError
    return p


def core_signal(ny15, ny16):
    """The Bitcoin book of CORE: ny15 and ny16 lists of (day, price), the warm-up days first. Yields one state a day."""
    s, p = X.Signal(30), []
    for (d, a), (_, b) in zip(ny15, ny16):
        p.append(a)
        if d < str(START):
            continue
        day = date.fromisoformat(d)
        before, live, eq, pk = s.h, X.nyse(day) and not X.half(day), s.eq, s.pk
        low, v = a < math.fsum(p[-200:]) / 200, X.swing(p[-300:])
        if s.px:                                                              # the brake looks at the price of 15:00, the one known when it decides
            s.eq *= 1 + s.h * (a / s.px - 1)
            s.pk = max(s.pk, s.eq)
        seen, best = s.eq, s.pk
        brake = seen < .85 * best
        if live:
            s.decide(p, low, v * 365 ** .5)
        now, s.h, s.eq, s.pk = s.h, before, eq, pk
        if b is not None:                                                     # None: the close is still to come
            s.grow(b)
        s.h = now
        yield dict(day=d, live=live, before=before, held=s.h, low=low, brake=brake, vol=v, price=a, signal=int(p[-1] > p[-31]), index=seen, peak=best, wished=wish(int(p[-1] > p[-31]), v, .40, 365, low, brake))


def price_at_three(d):
    """Coinbase's last trade before 15:00 New York, the price FWD-MIX saves for that mark a day later."""
    t = int(datetime(d.year, d.month, d.day, 15, tzinfo=X.NY).timestamp())
    f = lambda x: datetime.fromtimestamp(x, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: E731
    c = {x[0] + 3600: float(x[4]) for x in F.web(f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=3600&start={f(t - 14400)}&end={f(t)}")}
    if t not in c or t - 3600 not in c or not 0 < c[t] < math.inf or abs(c[t] / c[t - 3600] - 1) > .25:
        raise Late(f"Coinbase has no price for 15:00 New York on {d} yet")
    return c[t]


def core_days(K, log, now):
    """Prices CORE decides on: FWD-MIX's, but 15:00 as it was read and written down here before the close; today's 15:00 while the close is still to come."""
    seen = {r["session"]: float(r["price"]) for r in log if r["account"] == CORE}
    ny = [(d, seen.get(d, a), b) for d, a, b in ny_prices(K, now.date() - ONE)]
    n = now.astimezone(X.NY)
    d = n.date()
    if n.hour == 15 and d >= START and X.nyse(d) and not X.half(d) and str(d) not in seen and ny and ny[-1][0] == str(d - ONE):
        try:
            ny.append((str(d), price_at_three(d), None))
        except (Late, KeyError, IndexError, TypeError, ValueError):
            pass                                                              # worked out the next day from FWD-MIX's saved price, and marked late
    return ny


def core_decisions(states, log, now, hashes):
    have, new = {r["decision_utc"] for r in log if r["account"] == CORE}, []
    for z in states:
        d = date.fromisoformat(z["day"])
        t = datetime(d.year, d.month, d.day, 15, tzinfo=X.NY).astimezone(UTC)
        if not z["live"] or stamp(t) in have:
            continue
        close = datetime(d.year, d.month, d.day, 16, tzinfo=X.NY)
        new.append(dict(decision_utc=stamp(t), logged_utc=stamp(now), on_time=int(now < close), account=CORE, book="btc 15:00 New York", signal=z["signal"], price=repr(z["price"]), volatility=repr(round(z["vol"], 8)), below_200=int(z["low"]),
                        brake=int(z["brake"]), index=repr(z["index"]), peak=repr(z["peak"]), wished=repr(round(z["wished"], 6)), held_before=repr(z["before"]), held_weight=repr(z["held"]), quote="", session=z["day"],
                        reason=("trend up" if z["signal"] else "no trend") + (", below 200-day average" if z["low"] else ", above 200-day average"), source_hash=hashes.get(z["day"], "")))
    return new


# ------------------------------------------------------------------ profit by part, average cost, and a list of trades
class Notes:
    """What every account writes down beside its ledger."""

    def start(self):
        self.part = dict(bitcoin=0., gold=0., other=0.)
        self.sum = dict(cost=0., fees=0., funding=0., interest=0., crash=0., realised_bitcoin=0., realised_gold=0.)
        self.held = dict(bitcoin=[0., 0.], gold=[0., 0.])                     # units, average price
        self.trades = []

    def trade(self, at, asset, leg, cause, units, price, cost, book="", kind="model"):
        if abs(units * price) < .005:
            return
        self.trades.append(dict(t=at, asset=asset, leg=leg, cause=cause, book=book, side="buy" if units > 0 else "sell", units=units, price=price, value=abs(units * price), cost=cost, price_kind=kind))

    def average(self, asset, units, price):
        """Net units change by `units` at `price`: realised profit by average cost."""
        n, a = self.held[asset]
        won = 0.
        if n * units >= 0:
            a = (n * a + units * price) / (n + units) if abs(n + units) > 1e-15 else 0.
        else:
            c = min(abs(units), abs(n)) * (1 if n > 0 else -1)
            won = c * (price - a)
            if abs(units) > abs(n):
                a = price
        self.sum["realised_" + asset] += won
        self.held[asset] = [n + units, a]
        return won


class Trend(F.Account, Notes):
    """The ledger of FWD-REFINED with a smaller size, crash dollars, and one repaired rule: after a forced closing the contract is opened again only when the refill has arrived."""

    def __init__(self, money, size=1., crash=0., repaired=True):
        p = dict(F.P)
        for k in ("coins", "at_ex", "zone_coins", "zone_net", "zone_gold", "zone_dollars", "ex_low", "ex_high"):
            p[k] *= size
        super().__init__(money, p)
        self.size, self.want_crash, self.repaired = size, crash, repaired
        self.K, self.at, self.stay, self.next_arrival = 0., "", -1, 0
        self.start()

    def value(self, px):
        return super().value(px) + self.K

    def begin(self, at, px, close, w):
        self.at = at
        v = self.value(px)
        super().set_up(px)
        self.part["bitcoin"] += self.value(px) - v
        self.sum["cost"] += v - self.value(px)
        k = (v - self.value(px)) / 3
        self.trade(at, "bitcoin", "coins at the exchanges", "start", self.cx, px, k)
        self.trade(at, "bitcoin", "coins in funds", "start", self.ck, px, k)
        self.trade(at, "bitcoin", "contract", "start", self.q, px, k)
        self.gpx = close
        self.gold(px, w, "start")
        self.K = self.want_crash * v
        self.cash -= self.K

    def gold(self, px, w, cause=None):
        v, g, w = self.value(px), self.g, w * self.size
        cause = cause or ("decision" if w != self.want_gold else "daily reset")
        super().gold(px, w)
        k = v - self.value(px)
        self.part["gold"] -= k
        self.sum["cost"] += k
        if self.g != g:
            self.average("gold", self.g - g, self.gpx)
            self.trade(self.at, "gold", "gold", cause, self.g - g, self.gpx, k, "gold", "close")

    def bitcoin(self, px, w, vol, midnight, gap=None, book=""):
        if self.repaired and self.bare and self.now < self.stay:
            return
        w *= self.size
        v, was, cause = self.value(px), (self.cx, self.ck, self.q), "reopened after the refill" if self.bare else "start" if self.now == 0 else "decision" if w != self.w else "daily reset"
        super().bitcoin(px, w, vol, midnight, gap)
        k = v - self.value(px)
        self.part["bitcoin"] -= k
        self.sum["cost"] += k
        d = [a - b for a, b in zip((self.cx, self.ck, self.q), was)]
        if any(d):
            won = self.average("bitcoin", sum(d), px)
            whole, real = sum(map(abs, d)), gap is not None and cause == "decision"
            moved = "coins back to their share"
            for n, leg in zip(d, ("coins at the exchanges", "coins in funds", "contract")):
                self.trade(self.at, "bitcoin", leg, moved if leg != "contract" or cause == "daily reset" and (d[0] or d[1]) else cause, n, px * (1 + gap) if real and leg == "contract" else px, k * abs(n) / whole, book, "quote" if real and leg == "contract" else "model")
            if self.trades and won:
                self.trades[-1]["realised"] = won

    def deliver(self, hour, px):
        v, was = self.value(px), (self.cx, self.ck)
        super().deliver(hour, px)
        k = v - self.value(px)
        self.part["bitcoin"] -= k
        self.sum["cost"] += k
        for n, leg in ((self.cx - was[0], "coins at the exchanges"), (self.ck - was[1], "coins in funds")):
            self.trade(self.at, "bitcoin", leg, "refill", n, px, k / 2)

    def crash_dollars(self, px, buy_gold):
        """Last in line for cash: what is ready is a tenth of the account, less if the trend needs the money."""
        E = self.value(px)
        need = max(.5 * buy_gold * self.size * E - self.g * self.gpx, 0.) if buy_gold is not None else 0.
        t = max(min(self.want_crash * E, self.cash + self.K + min(self.dollars, 0.) - need - .01 * E), 0.)
        if abs(t - self.K) > .01 * E or (t < self.K and self.cash < 0):
            self.cash += self.K - t
            self.K = t
            self.moves += 1

    def crash_income(self, start_value, share):
        """share: result of the crash record as a part of an account with a tenth ready."""
        g = start_value * share * min(1., self.K / (self.want_crash * start_value))
        self.K += g
        self.part["other"] += g
        self.sum["crash"] += g

    def hour(self, px, nx, m, mx, high, low, bill, fund):
        v, cash, closed, q = self.value(px), self.cash, self.closed, self.q
        super().hour(px, nx, m, mx, high, low, bill, fund)
        ck, gold = self.ck * px * self.p["coin_fund_fee"] / 8760, self.g * self.gpx * self.p["gold_fee"] / 8760
        interest = self.cash - cash + ck + gold
        self.part["gold"] -= gold
        self.part["other"] += interest
        self.part["bitcoin"] += self.value(nx) - v + gold - interest
        self.sum["fees"] += ck + gold
        self.sum["interest"] += interest
        self.sum["funding"] -= self.q * m * fund / 8760
        if self.closed > closed:
            x = high if q < 0 else low
            self.sum["cost"] += abs(q) * x * self.p["contract"]
            self.average("bitcoin", -q, x * px / m)
            self.trade(self.at, "bitcoin", "contract", "closed by the exchange", -q, x, abs(q) * x * self.p["contract"])
            if self.repaired:
                self.due = self.next_arrival if self.due is None else self.due
                self.stay = self.due

    def exchange_loss(self, px, m):
        return super().exchange_loss(px, m) + 100 * self.K / 3 / self.value(px)


DAILY = ["day", "account", "equity", "return", "best_mint", "bills", "bitcoin", "gold", "other", "cost", "fees", "funding", "interest", "crash", "realised", "unrealised", "btc_units", "btc_mark", "gold_units", "gold_mark", "places",
         "free_cash", "lowest_cover", "closed_by_exchange", "one_exchange_loss", "orders", "note", "prev", "hash"]
TRADES = ["n", "account", "t", "asset", "leg", "cause", "book", "side", "units", "price", "price_kind", "value", "cost", "realised", "prev", "hash"]
f6 = lambda x: f"{x + 0.:.6f}" if abs(x) >= 5e-7 else "0.000000"  # noqa: E731


def row(day, name, E, last, best, bills, before, now, sums, unreal, extra, note):
    d = {k: now[k] - before[k] for k in now}
    if abs(E - last - sum(d.values())) > 1e-6 * MONEY:
        raise Halt(f"STOP: {name} on {day}: the parts do not add up")
    profit = E - MONEY
    return dict(day=day, account=name, equity=f6(E), **{"return": f"{E / last - 1:.10f}"}, best_mint=f"{best:.10f}", bills=f"{bills:.10f}", **{k: f6(v) for k, v in d.items()}, **{k: f6(sums[k]) for k in ("cost", "fees", "funding", "interest", "crash")},
                realised=f6(profit - unreal), unrealised=f6(unreal), **extra, note="; ".join(note))


def trend_walk(name, days, acc=None):
    """Rows and trades of a trend account from saved days. Same order of work as FWD-REFINED; crash dollars are set at 06:00, when gold's size of the day is known."""
    a = acc or Trend(MONEY, SIZE[name], CRASH)
    pending, last = None, MONEY
    for i, r in enumerate(days):
        d, S = date.fromisoformat(r["day"]), {k: r[k] for k in ("price", "contract", "high", "low")}
        p, m = S["price"], S["contract"]
        before, count = dict(a.part), (a.closed, a.orders)
        a.low, n0 = 9., len(a.trades)
        a.at = f"{d}T00:00:00Z"
        if i == 0:
            a.begin(a.at, p[0], r["gold_before"][1], r["gold_before"][2])
            open_value = MONEY
        else:
            if pending is not None:
                a.gold(p[0], pending[1])
                for t in a.trades[n0:]:
                    t["t"] = pending[0]
            open_value = last
        pending = None
        sizes = [w for _, _, w in r["gold"]]
        for h in range(24):
            a.at, a.now, a.next_arrival = f"{d}T{h:02d}:00:00Z", 24 * i + h, 24 * (i + (F.arrival(d) - d).days) + F.CHECK_HOUR
            if h % 6 == 0:
                a.bitcoin(p[h], r["size"][h // 6], r["vol"][h // 6], h == 0, r["gap"][h // 6], f"btc {h:02d}")
            if h == 6 and a.want_crash:
                a.crash_dollars(p[h], sizes[-1] if sizes else None)
            if h == F.CHECK_HOUR:
                a.check(24 * i + h, p[h], a.next_arrival)
            a.deliver(24 * i + h, p[h])
            a.hour(p[h], p[h + 1], m[h], m[h + 1], S["high"][h], S["low"][h], r["bill"], r["funding"])
        old = a.gpx
        for k, (s, close, w) in enumerate(r["gold"]):
            v = a.value(p[24])
            a.gpx = close
            a.part["gold"] += a.value(p[24]) - v
            if k < len(r["gold"]) - 1:
                a.at = f"{s}T22:00:00Z"
                a.gold(p[24], w)
            else:
                pending = (f"{s}T22:00:00Z", w)
        if a.want_crash:
            a.crash_income(open_value, r["crash"])
        E, note = a.value(p[24]), list(r["notes"])
        if a.due is not None:
            note.append("a move is on its way")
        if old and abs(a.gpx / old - 1) > .1:
            note.append("gold moved over 10%")
        if a.cash < 0:
            note.append("money owed at the broker")
        unreal = a.held["bitcoin"][0] * (p[24] - a.held["bitcoin"][1]) + a.held["gold"][0] * (a.gpx - a.held["gold"][1])
        places = dict(coins_at_exchanges=a.cx * p[24], coins_in_funds=a.ck * p[24], dollars_at_exchanges=a.dollars, contract=a.q * m[24], gold=a.g * a.gpx, cash=a.cash, crash_dollars=a.K)
        extra = dict(btc_units=f"{a.cx + a.ck + a.q:.10f}", btc_mark=f6(p[24]), gold_units=f"{a.g:.10f}", gold_mark=f6(a.gpx), places=json.dumps({k: round(v, 4) for k, v in places.items()}, separators=(",", ":")),
                     free_cash=f"{(a.cash + min(a.dollars, 0.)) / E:.5f}", lowest_cover=f"{a.low:.4f}", closed_by_exchange=str(a.closed - count[0]), one_exchange_loss=f"{a.exchange_loss(p[24], m[24]):.2f}", orders=str(a.orders - count[1]))
        yield row(r["day"], name, E, last, r["best_mint"], r["bill"], before, a.part, a.sum, unreal, extra, note), a.trades[n0:]
        last = E


class Core(X.Fund, Notes):
    """CORE in funds: one trend pool of .60 (half Bitcoin, half gold, put back when over 2 points off), the fund reserve, T-bills, crash dollars. Whole shares."""

    def __init__(self, whole=True):
        X.Fund.__init__(self, CORE_POOLS, whole)
        self.start()
        self.cause = {}

    def trade(self, k, y, t, dollars, rate, cause="decision"):                # X.Fund's trade, written down
        n = self.sh[k].get((y, t), 0.)
        c = self.cost
        X.Fund.trade(self, k, y, t, dollars, rate)
        u = self.sh[k].get((y, t), 0.) - n
        if u:
            asset = "bitcoin" if t == "btc" else "gold" if t == "gold" else "other"
            won = self.average_of((y, t), u, self.last[y])
            Notes.trade(self, self.at, asset, y, cause, u, self.last[y], self.cost - c, "", "close")
            if self.trades and won:
                self.trades[-1]["realised"] = won

    def average_of(self, key, u, p):
        self.held.setdefault(key, [0., 0.])
        self.sum.setdefault(f"realised_{key}", 0.)
        n, a = self.held[key]
        won = 0.
        if u > 0:
            a = (n * a + u * p) / (n + u)
        else:
            won = -u * (p - a)
        self.held[key] = [n + u, a if n + u > 1e-12 else 0.]
        return won

    def split(self, y, ratio):
        for k in list(self.held):
            if isinstance(k, tuple) and k[0] == y and ratio != 1:
                self.held[k] = [self.held[k][0] * ratio, self.held[k][1] / ratio]


def core_walk(days, whole=True, states=None):
    """days: saved inputs of CORE; the first one carries the warm-up prices."""
    f, res, last, month = Core(whole), X.Reserve(), MONEY, None
    warm = days[0]["warm"] if days else {}
    states = states or {z["day"]: z for z in core_signal([(d, a) for d, a, _ in warm["ny"]] + [(r["day"], r["ny15"]) for r in days], [(d, b) for d, _, b in warm["ny"]] + [(r["day"], r["ny16"]) for r in days])}
    res.b = list(warm.get("premium", []))
    lastw, mark16 = None, None
    for r in days:
        d, z, before, n0 = date.fromisoformat(r["day"]), states[r["day"]], dict(f.part), len(f.trades)
        rb = max(r["bill"] - BILL_FEE, 0.) / 365                           # as in the other accounts
        f.part, f.cost, E0 = {}, 0., f.total()
        t = datetime(d.year, d.month, d.day, 13 if X.half(d) else 16, tzinfo=X.NY).astimezone(UTC)
        f.at = stamp(t)
        for k in CORE_POOLS:
            if k != "crash":
                i = f.cash[k] * rb
                f.cash[k] += i
                f.book("interest", i)
        f.cash["crash"] += E0 * r["crash"]
        f.book("crash", E0 * r["crash"])
        note = list(r["notes"])
        if X.nyse(d):
            res.session(d, r["future"], r["ny16"], r["bill"])
            open_ = [y for y in FUNDS if r["px"].get(y)]
            for y in open_:
                px, div, sp = r["px"][y]
                f.split(y, sp)
                f.close(y, px, div, sp)
            if len(open_) < len(FUNDS):
                note.append("no close at the source for " + " ".join(y for y in FUNDS if y not in open_))
            if (d.year, d.month) != month and len(open_) == len(FUNDS):       # first session of a month: the four pools back to their shares
                E, month = f.total(), (d.year, d.month)
                for k, w in CORE_POOLS.items():
                    f.cash[k] += E * w - f.val(k)
                f.resize = {"res"}
            V, wb, (wg, vg) = f.val("trend"), z["held"], r["gold"]
            plan = []
            for y, tag, w, rate, was in (("IBIT", "btc", wb, CORE_BTC + .02 * z["vol"], lastw and lastw[0]), ("GLDM", "gold", wg, CORE_GOLD, lastw and lastw[1])):
                if y in open_:
                    off = .5 * w * V - f.sh["trend"].get((y, tag), 0.) * f.last[y]
                    if w != (was or 0.) or abs(off) > ZONE * V:
                        plan.append((off, y, tag, .5 * w * V, rate, "decision" if w != (was or 0.) else "back to its share"))
            for off, y, tag, want, rate, cause in sorted(plan):               # sales first
                f.trade("trend", y, tag, want, rate, cause)
            keep = lastw or (0., 0.)
            lastw = (wb if "IBIT" in open_ else keep[0], wg if "GLDM" in open_ else keep[1])
            if {"IBIT", "BITI"} <= set(open_):                                # the fund reserve, as in FWD-MIX
                a, q = (f.sh["res"].get((y, "reserve"), 0.) * f.last[y] for y in ("IBIT", "BITI"))
                if res.act:
                    m = f.cash["res"] + a + q
                    if (not q and m > 100) or "res" in f.resize or q and abs(a - q) / (a + q) > .05 + 60 / (a + q):
                        for y in sorted(("IBIT", "BITI"), key=lambda y: -f.sh["res"].get((y, "reserve"), 0.) * f.last[y]):
                            f.trade("res", y, "reserve", m / 2 * .999, X.PAIR, "reserve on")
                elif a or q:
                    f.trade("res", "IBIT", "reserve", 0, X.PAIR, "reserve off")
                    f.trade("res", "BITI", "reserve", 0, X.PAIR, "reserve off")
                f.resize.discard("res")
            mark16 = r["ny16"]
        E, P = f.total(), f.part
        if abs(E - E0 - sum(P.values())) > 1e-6 * MONEY:
            raise Halt(f"STOP: CORE on {r['day']}: the parts do not add up")
        f.part = dict(bitcoin=before["bitcoin"] + P.get("btc", 0.), gold=before["gold"] + P.get("gold", 0.), other=before["other"] + P.get("interest", 0.) + P.get("crash", 0.) + P.get("reserve", 0.))
        f.sum["cost"] += f.cost
        f.sum["interest"] += P.get("interest", 0.)
        f.sum["crash"] += P.get("crash", 0.)
        unreal = sum(n * (f.last[k[0]] - a) for k, (n, a) in f.held.items() if isinstance(k, tuple) and n)
        s = lambda k, y, t: f.sh[k].get((y, t), 0.) * f.last.get(y, 0.)  # noqa: E731
        long, short, own = s("trend", "IBIT", "btc") + s("res", "IBIT", "reserve"), s("res", "BITI", "reserve"), s("trend", "GLDM", "gold")
        places = dict(coins_in_funds=long, short_fund=short, gold=own, cash=f.cash["trend"] + f.cash["res"] + f.cash["bill"], crash_dollars=f.cash["crash"])
        extra = dict(btc_units=f"{(long - short) / mark16 if mark16 else 0.:.10f}", btc_mark=f6(mark16 or r["ny16"]), gold_units=f"{f.sh['trend'].get(('GLDM', 'gold'), 0.):.10f}", gold_mark=f6(f.last.get("GLDM", 0.)),
                     places=json.dumps({k: round(v, 4) for k, v in places.items()}, separators=(",", ":")), free_cash=f"{f.cash['trend'] / E:.5f}", lowest_cover="", closed_by_exchange="0", one_exchange_loss=f"{100 * f.cash['crash'] / 3 / E:.2f}", orders=str(len(f.trades) - n0))
        yield row(r["day"], CORE, E, last, r["best_mint"], rb, before, f.part, f.sum, unreal, extra, note), f.trades[n0:]
        last = E


# ------------------------------------------------------------------ chained files
def digest(x):
    return F.digest({k: v for k, v in x.items() if k != "hash"})


def read_csv(name, cols):
    f = f"{LOG}/{name}.csv"
    if not os.path.exists(f):
        return []
    t = open(f, newline="").read()
    if t and not t.endswith("\n"):
        raise Halt(f"STOP: {name}.csv ends in half a line")
    R, prev = list(csv.DictReader(io.StringIO(t))), "0" * 32
    for i, r in enumerate(R, 2):
        if list(r) != cols or r["prev"] != prev or r["hash"] != digest(r):
            raise Halt(f"STOP: {name}.csv line {i} was altered, removed or moved")
        prev = r["hash"]
    return R


def add_csv(name, cols, old, new):
    if not new:
        return
    prev, s = old[-1]["hash"] if old else "0" * 32, io.StringIO()
    w = csv.DictWriter(s, cols, lineterminator="\n")
    if not old:
        w.writeheader()
    for r in new:
        r = {c: str(r.get(c, "")) for c in cols}
        r["prev"] = prev
        prev = r["hash"] = digest(r)
        w.writerow(r)
        old.append(r)
    save(f"{LOG}/{name}.csv", s.getvalue())


def read_days(name):
    f = f"{LOG}/{name}.jsonl"
    if not os.path.exists(f):
        return []
    t, out, prev = open(f).read(), [], "0" * 32
    if t and not t.endswith("\n"):
        raise Halt(f"STOP: {name}.jsonl ends in half a line")
    for i, x in enumerate(t.splitlines()):
        r = json.loads(x)
        if r["prev"] != prev or r["hash"] != digest(r) or r["day"] != str(START + i * ONE):
            raise Halt(f"STOP: {name}.jsonl line {i + 1} was altered, removed or moved")
        prev = r["hash"]
        out.append(r)
    return out


def add_day(name, old, r):
    r = json.loads(json.dumps(r))
    r["prev"] = old[-1]["hash"] if old else "0" * 32
    r["hash"] = digest(r)
    save(f"{LOG}/{name}.jsonl", json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n")
    old.append(r)


def save(f, text):
    os.makedirs(LOG, exist_ok=True)
    old = open(f, newline="").read() if os.path.exists(f) else ""
    with open(f + ".new", "w", newline="") as x:                              # replaced in one step, so a broken run can't leave half a line
        x.write(old + text)
        x.flush()
        os.fsync(x.fileno())
    os.replace(f + ".new", f)


# ------------------------------------------------------------------ the other tests' logs, read only
def branch(T):
    ref = "refs/compare/" + T["branch"].split("-")[-1]
    F.git("fetch", "-q", "--depth=1", "--filter=blob:none", "origin", f"+refs/heads/{T['branch']}:{ref}")

    def show(f, need=True):
        try:
            return F.git("show", f"{ref}:{T['dir']}/{f}")
        except Late:
            if need:
                raise
            return ""
    z = json.loads(show("log/frozen.json"))
    if z.get("files", z) != T["files"]:
        raise Halt(f"STOP: the rules of {T['branch']} were changed")
    return show


def refined_days():
    out, prev = {}, "0" * 32
    for line in branch(REF)("log/inputs.jsonl", False).splitlines():
        r = json.loads(line)
        if r["prev"] != prev or r["hash"] != digest(r):
            raise Halt("STOP: the inputs of FWD-REFINED were altered")
        prev = r["hash"]
        out[r["day"]] = r
    return out


def mix_inputs():
    R, prev = list(csv.DictReader(io.StringIO(branch(MIX)("log/inputs.csv", False)))), "0" * 32
    for i, r in enumerate(R, 2):
        if r["prev"] != prev or r["hash"] != X.digest(r, X.IN):
            raise Halt(f"STOP: the inputs of FWD-MIX were altered, line {i}")
        prev = r["hash"]
    return X.Known(R)


def crash_of(K, day, old):
    """Crash income of a day, each sale once; a sale that becomes known late counts on the next day. None: not known yet."""
    if not K.has("crashto", day):
        return None
    used = {i for r in old for i in r["crash_ids"]}
    new = {i: float(r["value"]) for (i, _), r in K.d.get("crash", {}).items() if i not in used and json.loads(r["extra"])["day"] <= str(day)}
    return sum(new.values()), sorted(new), [] if K.num("crashto", day) else ["no crash record"]


# ------------------------------------------------------------------ one day's inputs
TREND_IN = {GROWTH: "growth", FULL: "full"}
MARKET = ("price", "contract", "high", "low", "funding", "bill", "best_mint")


def gather_trend(d, old, T, mine, ref, K):
    s = str(d)
    if s not in ref:
        raise Late(f"FWD-REFINED has not saved {s} yet")
    if s not in T["days"]:
        raise Late(f"FWD-LONG200 has no result for {s} yet")
    c = crash_of(K, d, old)
    if c is None:
        raise Late(f"FWD-MIX has not read the crash record of {s} yet")
    r, notes = ref[s], [n for n in ref[s]["notes"]] + c[2]
    slots = [f"{s}T{h:02d}:00:00Z" for h in (0, 6, 12, 18)]
    have = {x["decision_utc"] for x in T["decisions"] if x["book"] != "gold"}
    if T["days"][s]["void"] or not set(slots) <= have:
        notes.append("FWD-LONG200 missed a decision")
    moved = [x for x in mine["rows"] if x["decision_utc"][:10] == s and x["held_weight"] != x["held_before"]]
    said = {GROWTH: [NO_QUOTE] * any(x["decision_utc"][:10] == s and x["book"] != "gold" and x["action"] != "none" and not x["quote"] for x in T["decisions"]),
            FULL: [LATE_TRADE] * any(x["on_time"] == "0" for x in moved) + [NO_QUOTE] * any(x["book"] != "gold" and not x["quote"] for x in moved)}
    out = dict(day=s, ref_hash=r["hash"], crash=c[0], crash_ids=c[1], notes=notes, **{k: r[k] for k in MARKET})
    for name, S in ((GROWTH, T), (FULL, mine)):
        L = [F.size_at(S, t) for t in slots]
        o = dict(said=said[name], size=[x[0] for x in L], vol=[x[1] for x in L], gap=[x[2] for x in L], gold=[[g, close, F.gold_at(S, g)] for g, close, _ in r["gold"]])
        if not old:
            o["gold_before"] = [*r["gold_before"][:2], F.gold_at(S, r["gold_before"][0])]
        out[TREND_IN[name]] = o
    return out


def as_days(saved, name):
    return [{k: r[k] for k in ("day", "crash", *MARKET)} | r[TREND_IN[name]] | dict(notes=r["notes"] + r[TREND_IN[name]]["said"]) for r in saved]


def own_book(rows):
    return dict(rows=[r for r in rows if r["account"] == FULL], decisions=[dict(book=r["book"], decision_utc=r["decision_utc"], held_weight=r["held_weight"], volatility=r["volatility"], quote=r["quote"], price=r["price"], note=r["session"]) for r in rows if r["account"] == FULL])


def ny_prices(K, until):
    d, out = START - timedelta(X.WARM), []
    while d <= until:
        a, b = K.num("ny", d, "15"), K.num("ny", d, "16")
        if a is None or b is None:
            if d >= START:
                break
        else:
            out.append((str(d), a, b))
        d += ONE
    return out


def core_source(K, s):
    """Fingerprint of the prices FWD-MIX saved for the day. Without the T-bill rate: the day's own rate is published later and is not used for it."""
    return digest({f"{k} {y}": [K.num(k, s, y), K.ex(k, s, y)] for k, y in (("ny", "15"), ("ny", "16"), *(("px", y) for y in (*FUNDS, "BTC=F")))})


def gather_core(d, old, K, best, log):
    s, live = str(d), X.nyse(d)
    seen = {r["session"]: r for r in log if r["account"] == CORE}
    if not (K.has("ny", d, "15") and K.has("ny", d, "16")):
        raise Late(f"FWD-MIX has no Bitcoin price for {s} yet")
    if (d - ONE).weekday() < 5 and not K.has("bill", d - ONE):
        raise Late(f"FWD-MIX has no T-bill rate for {d - ONE} yet")
    gone = [y for y in (*FUNDS, "BTC=F") if live and not K.has("px", d, y)]
    if gone:
        raise Late(f"FWD-MIX has no close of {gone[0]} for {s} yet")
    if not K.has("l2", d) or s not in best:
        raise Late(f"the result of the running tests for {s} is not there yet")
    c = crash_of(K, d, old)
    if c is None:
        raise Late(f"FWD-MIX has not read the crash record of {s} yet")
    notes = c[2]
    if K.ex("l2", d).get("void"):
        notes.append("FWD-LONG200 marks the day as missing")
    for h in ("15", "16"):
        x = K.ex("ny", d, h)
        if x.get("odd") or x.get("hole"):
            notes.append("a Bitcoin price was replaced by the trade before it")
    px = {}
    for y in FUNDS:
        if live and K.num("px", d, y):
            x = K.ex("px", d, y)
            px[y] = [K.num("px", d, y), x.get("div", 0.), x.get("split", 1.)]
            if x.get("odd"):
                notes.append(f"{y} moved over 40% without a split")
    golds = X.logged(K)[1]
    g = next((z for z in reversed(golds) if z[0] <= s and z[1] < s), None)
    if s in seen:
        if seen[s]["on_time"] == "0" and seen[s]["held_weight"] != seen[s]["held_before"]:
            notes.append(LATE_TRADE)
        if abs(float(seen[s]["price"]) / K.num("ny", d, "15") - 1) > .005:
            notes.append("the 15:00 price saved later differs by over half a percent")
    r = dict(day=s, ny15=float(seen[s]["price"]) if s in seen else K.num("ny", d, "15"), ny16=K.num("ny", d, "16"), px=px, future=K.num("px", d, "BTC=F") if live else None, bill=X.bill(K, d), gold=[g[2], g[3]] if g else [0., .01], crash=c[0], crash_ids=c[1], best_mint=best[s], notes=notes)
    r["source"] = core_source(K, s)
    if not old:
        ny = ny_prices(K, d - ONE)
        if len(ny) < 300:
            raise Late("the price history of FWD-MIX is not complete")
        R, e = X.Reserve(), START - timedelta(X.WARM)                          # premiums before the start, for the middle of five only
        while e < START:
            if X.nyse(e) and K.num("px", e, "BTC=F") and K.has("ny", e, "16"):
                R.session(e, K.num("px", e, "BTC=F"), K.num("ny", e, "16"), X.bill(K, e) if K.num("bill", e - ONE) is not None else 0.)
            e += ONE
        r["warm"] = dict(ny=ny, premium=R.b[-5:])
    return r


# ------------------------------------------------------------------ commands
def rules():
    return {n: hashlib.sha256(open(f"{HERE}/{n}", "rb").read()).hexdigest() for n in FROZEN}


def guard():
    f = f"{LOG}/frozen.json"
    if not os.path.exists(f):
        raise Halt("STOP: not frozen yet")
    if json.load(open(f))["files"] != rules():
        raise Halt("STOP: the rules or the program were changed")


def build(trend, core):
    """All rows and trades from the saved inputs: two files of rows, because CORE's prices arrive later."""
    R, T = [], []
    for name in (GROWTH, FULL):
        for a, b in trend_walk(name, as_days(trend, name)):
            R.append(a)
            T += [dict(t_, account=name, day=a["day"]) for t_ in b]
    R.sort(key=lambda r: (r["day"], BOOKS.index(r["account"])))
    T.sort(key=lambda t_: (t_["day"], BOOKS.index(t_["account"])))
    C, U = [], []
    if core:
        for a, b in core_walk(core):
            C.append(a)
            U += [dict(t_, account=CORE, day=a["day"]) for t_ in b]
    flat = lambda L: [dict(n=i, account=t_["account"], t=t_["t"], asset=t_["asset"], leg=t_["leg"], cause=t_["cause"], book=t_["book"], side=t_["side"], units=f"{t_['units']:.10f}", price=f6(t_["price"]), price_kind=t_["price_kind"],  # noqa: E731
                           value=f6(t_["value"]), cost=f6(t_["cost"]), realised=f6(t_["realised"]) if "realised" in t_ else "") for i, t_ in enumerate(L, 1)]
    return dict(trend_daily=(DAILY, R), trend_trades=(TRADES, flat(T)), core_daily=(DAILY, C), core_trades=(TRADES, flat(U)))


def same(a, b):
    for k, v in b.items():
        x, y = a.get(k, ""), str(v)
        if x != y:
            try:
                if abs(float(x) - float(y)) > 2e-5 * max(1., abs(float(y))):
                    return False
            except ValueError:
                if k != "places":
                    return False
                p, q = json.loads(x), json.loads(y)
                if p.keys() != q.keys() or any(abs(p[z] - q[z]) > 1e-2 for z in p):
                    return False
    return True


def settle(trend, core, write):
    for name, (cols, new) in build(trend, core).items():
        old = read_csv(name, cols)
        if len(old) > len(new) or not all(same(a, b) for a, b in zip(old, new)):
            i = next((i for i, (a, b) in enumerate(zip(old, new)) if not same(a, b)), len(new))
            raise Halt(f"STOP: line {i + 2} of {name}.csv does not follow from the saved inputs")
        if write:
            n = len(old)
            add_csv(name, cols, old, new[n:])
            if name.endswith("daily"):
                for r in new[n:]:
                    if r["closed_by_exchange"] != "0":
                        print(f"TELL: on {r['day']} an exchange would have closed the bet against Bitcoin of {r['account']}")
                    top = max([MONEY] + [float(x["equity"]) for x in new if x["account"] == r["account"] and x["day"] <= r["day"]])
                    if 100 * (1 - float(r["equity"]) / top) >= ALARM[r["account"]]:
                        print(f"TELL: on {r['day']} {r['account']} stood {100 * (1 - float(r['equity']) / top):.1f}% under its best close")
                    if float(r["free_cash"]) < 0:
                        print(f"TELL: on {r['day']} {r['account']} had no free cash left")
        elif len(old) != len(new):
            raise Halt(f"STOP: {name}.csv lacks rows")


def run():
    guard()
    now = utcnow()
    if now.date() < START:
        print(f"NOTHING TO DO before {START}")
        return
    os.makedirs(LOG, exist_ok=True)
    lock = open(f"{LOG}/.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("ANOTHER RUN IS GOING ON, nothing done")
        return
    said, log = [], read_csv("decisions", DEC)
    T = F.paper_test(L200)
    n = len(log)
    source = {(r["decision_utc"], r["book"]): r["hash"] for r in T["decisions"]}
    if any(source.get((r["decision_utc"], r["book"])) != r["source_hash"] for r in log if r["account"] == FULL):
        raise Halt("STOP: a decision of FWD-LONG200 was changed after it was read")
    add_csv("decisions", DEC, log, own_decisions(T["decisions"], log, T["gold"], now, live_quote))
    trend, core, today = read_days("trend_inputs"), read_days("core_inputs"), now.date()
    K = ref = None
    try:
        K = mix_inputs()
        ref = refined_days()
    except Late as e:
        said.append(str(e))
    if K is not None and ref is not None:
        for r in trend:
            if ref.get(r["day"], {}).get("hash") != r["ref_hash"]:
                raise Halt(f"STOP: FWD-REFINED's day {r['day']} was changed after it was read")
        for r in core:
            if r["source"] != core_source(K, r["day"]):
                raise Halt(f"STOP: FWD-MIX's prices of {r['day']} were changed after they were read")
        ny = core_days(K, log, now)
        if ny and ny[-1][0] >= str(START):
            Z = list(core_signal([(d, a) for d, a, _ in ny], [(d, b) for d, _, b in ny]))
            add_csv("decisions", DEC, log, core_decisions(Z, log, now, {d: core_source(K, d) for d, _, b in ny if b is not None}))
        mine = own_book(log)
        best = {s: r["best_mint"] for s, r in ref.items()}
        for name, saved, g in (("trend_inputs", trend, lambda d: gather_trend(d, trend, T, mine, ref, K)), ("core_inputs", core, lambda d: gather_core(d, core, K, best, log))):
            d = START + len(saved) * ONE
            while d < today:
                try:
                    add_day(name, saved, g(d))
                except Late as e:
                    said.append(("LATE: " if (today - d).days > 5 else "waits: ") + str(e))
                    break
                d += ONE
    settle(trend, core, True)
    agree(core, log)
    print(f"{len(log) - n} decisions written down; trend accounts {len(trend)} days, CORE {len(core)} days" + "".join(f"\n{x}" for x in said))


def agree(core, log):
    """CORE's size written down after the close must be the one its days use."""
    if not core:
        return
    w = {r["session"]: r for r in log if r["account"] == CORE}
    warm = core[0]["warm"]["ny"]
    for z in core_signal([(d, a) for d, a, _ in warm] + [(r["day"], r["ny15"]) for r in core], [(d, b) for d, _, b in warm] + [(r["day"], r["ny16"]) for r in core]):
        if z["live"] and (z["day"] not in w or abs(float(w[z["day"]]["held_weight"]) - z["held"]) > 1e-9):
            raise Halt(f"STOP: CORE's size on {z['day']} is not the one written down")


def verify():
    guard()
    trend, core, log = read_days("trend_inputs"), read_days("core_inputs"), read_csv("decisions", DEC)
    settle(trend, core, False)
    agree(core, log)
    print(f"records and rules unchanged: {len(log)} decisions, {len(trend)} and {len(core)} days")


def counted(note):
    """A remark that counts toward the 5%."""
    return any(x and x not in (LATE_TRADE, NO_QUOTE, "no crash record", "a move is on its way", "same rule read from FWD-LONG200", "money owed at the broker") for x in note.split("; "))


def judge(rows, name, n):
    M = {}
    for r in rows:
        if r["account"] == name:
            a = M.setdefault(r["day"][:7], [1., 1.])
            a[0] *= 1 + float(r["return"])
            a[1] *= 1 + SCALE[name] * float(r["best_mint"]) + (1 - SCALE[name]) * float(r["bills"])
    v = [100 * (M[m][0] - M[m][1]) - HURDLE * SCALE[name] / 12 for m in sorted(M)][:n]
    a = statistics.mean(v)
    link = sum((x - a) * (y - a) for x, y in zip(v, v[1:])) / (sum((x - a) ** 2 for x in v) or 1.)
    e = statistics.stdev(v) / math.sqrt(len(v)) * math.sqrt((1 + max(link, 0.)) / (1 - max(link, 0.)))      # months that lean on each other prove less
    p = F.upper_tail(statistics.mean(v) / e, len(v) - 1) if e else .5
    return dict(months=len(v), points_a_year=round(12 * statistics.mean(v), 2), error=round(12 * e, 2), link=round(link, 2), p=round(p, 5))


def look():
    verify()
    R = read_csv("trend_daily", DAILY) + read_csv("core_daily", DAILY)
    for b in BOOKS:                                                           # each account by its own days, so one silent source can't block the others
        S = [r for r in R if r["account"] == b]
        e = date.fromisoformat(S[-1]["day"]) + ONE if S else START
        n = (e.year - START.year) * 12 + e.month - START.month
        m = max((k for k in LOOKS if k <= n), default=None)
        if m is None:
            print(f"{b}: NO LOOK, {n} complete months, the first look is after {LOOKS[0]}")
            continue
        S = [r for r in S if r["day"] < str(date(START.year + m // 12, 1, 1))]
        bad, late = sum(counted(r["note"]) for r in S), sum(LATE_TRADE in r["note"] for r in S)
        j = judge(S, b, m)
        word = f"NO VERDICT, {bad} of {len(S)} days carry a remark" if bad > MAX_BAD * len(S) else "PASS" if j["p"] < PASS else "WORSE" if 1 - j["p"] < PASS else "not proven"
        print(f"{b}, {m} months, against {SCALE[b]:.3f} Best MINT and T-bills, less {HURDLE * SCALE[b]:.2f} a year: {json.dumps(j)} {word}; days with a late trade: {late}; closed by an exchange: {sum(int(r['closed_by_exchange']) for r in S)}")


def check():
    for name, f in (("FWD-LONG200", lambda: f"{len(F.paper_test(L200)['decisions'])} decisions"), ("FWD-REFINED", lambda: f"{len(refined_days())} days"), ("FWD-MIX", lambda: f"{len(mix_inputs().rows)} inputs"), ("Coinbase quote", lambda: f"{live_quote(True) > 0}")):
        try:
            print(f"{name}: {f()}")
        except Late as e:
            print(f"{name}: LATE, {e}")


def freeze():
    if os.path.exists(f"{LOG}/decisions.csv") or utcnow().date() >= START:
        raise Halt("STOP: too late to freeze")
    os.makedirs(LOG, exist_ok=True)
    with open(f"{LOG}/frozen.json", "w") as f:
        json.dump(dict(frozen=stamp(utcnow()), files=rules()), f, indent=1)
    print("frozen")


if __name__ == "__main__":
    C = dict(run=run, verify=verify, look=look, check=check, freeze=freeze)
    if len(sys.argv) != 2 or sys.argv[1] not in C:
        raise SystemExit(__doc__)
    try:
        C[sys.argv[1]]()
    except Late as e:
        print(f"waits: {e}")
    except Exception as e:                                                    # said with STOP, so that a broken run is seen
        raise SystemExit(f"STOP: the program broke off, {type(e).__name__}: {e}") from e
