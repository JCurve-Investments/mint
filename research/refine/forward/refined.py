#!/usr/bin/env python3
"""FWD-REFINED: a $10,000 paper account that holds MINT's own positions in the cheaper, safer form (version 2). Rules in RULES.md.
Paper only: public prices and Best MINT's log in, rows out. No account, login or order exists in this code.

  refined.py run      once a day: save what each finished day needs to log/inputs.jsonl, then write its rows to log/daily.csv
  refined.py verify   the chains, the frozen rules, and every row worked out again from the saved inputs
  refined.py report   totals so far, no verdict
  refined.py look     the registered comparison, only after 12, 24 and 36 complete months
  refined.py check    do the sources answer? nothing is saved
  refined.py freeze   once, before the first day
Standard library only. An unknown price is never filled: the day waits. The first value saved stays."""
import csv, fcntl, hashlib, io, json, math, os, statistics, subprocess, sys, time, urllib.error, urllib.request
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = f"{HERE}/log"
UTC, NY, ONE = timezone.utc, ZoneInfo("America/New_York"), timedelta(days=1)
START, MONEY = date(2027, 1, 1), 10000.
V1 = dict(branch="claude/project-thread-1hg7pr", dir="research/ideal/forward/v14", rules="e5448aef620766fe", model="version 1", column="candidate")
L2 = dict(branch="claude/project-thread-5ehhq1", dir="research/dd/forward200", rules="5fb8b12e68380db5", model="Best MINT", column="champion")
V1_END, GIVEUP = "2027-12-22", 7                 # last of FWD-V1's 365 days; days of silence before the same rule is read from FWD-LONG200
BOOKS = ("refined", "refined, gold funds")       # the first is judged; the second holds real gold funds and is only shown
FUNDS = ("GLDM", "IAUM")
CHECK_HOUR = 16                                  # UTC, New York is open all year
LOOKS, PASS, OVERCHARGE = (12, 24, 36), .05 / 6, .38      # points a year by which Best MINT's log trails the same rules at true costs: .76 (review A) less .38 that the log leaves out

# Version 2 with the repairs of 25 December (../safe2/SPEC_V2.md, section K). Shares of the account unless said otherwise.
P = dict(coins=.375, at_ex=.24, zone_coins=.0375, zone_net=.02, zone_gold=.02, zone_dollars=.05, ex_low=.20, ex_high=.312, funds_first=True,
         value=.95, demand=.01,                                          # what an exchange counts a coin for, and what it asks for behind a contract
         contract=.0005, slip=.0003, slip_vol=.02, coin_ex=.0010, coin_fund=.0005, both=.0002,
         coin_fund_fee=.0025, gold_fee=.001, gold_trade=.0005, debt=.05)


class Halt(SystemExit):
    """Something was changed that must never change."""


class Late(Exception):
    """A source is not ready; the day waits."""


# ------------------------------------------------------------------ the account
class Account:
    """All amounts in dollars, contracts and coins in units of a Bitcoin. Order of work as in SPEC_V2 section C."""

    def __init__(self, money, p=P):
        self.p = p
        self.cash = money                        # T-bills at the broker
        self.dollars = 0.                        # won or owed at the exchanges
        self.cx = self.ck = self.q = 0.          # coins at the exchanges, coins in funds, contract
        self.g = self.gpx = 0.                   # gold units and their last close
        self.want_gold = self.w = 0.             # sizes last traded
        self.bare = False                        # closed by an exchange and not opened again yet
        self.due = None                          # hour number at which an ordered move arrives
        self.cost = 0.
        self.moves = self.closed = self.orders = 0
        self.low = 9.

    def value(self, px):
        return self.cash + self.dollars + (self.cx + self.ck) * px + self.g * self.gpx

    def set_up(self, px, gold=None):
        """Coins to their places, then the short against them (C1), gold as Best MINT holds it."""
        p, E = self.p, self.cash
        self.cx, self.ck = p["at_ex"] * E / px, (p["coins"] - p["at_ex"]) * E / px
        k = p["at_ex"] * E * (p["coin_ex"] + p["both"]) + (p["coins"] - p["at_ex"]) * E * (p["coin_fund"] + p["both"])
        self.cash -= p["coins"] * E + k
        c = p["coins"] * E * p["contract"]
        self.q, self.dollars = -p["coins"] * E / px, -c           # the short against them; the first Bitcoin orders then add the bet
        self.cost += k + c
        self.orders += 3
        if gold:
            self.gpx = gold[0]
            self.gold(px, gold[1])

    def gold(self, px, w):
        """After a finished gold session, at its close."""
        T = .5 * w * self.value(px)
        now = self.g * self.gpx
        if w != self.want_gold or abs(now - T) > self.p["zone_gold"] * self.value(px):
            k = abs(T - now) * self.p["gold_trade"]
            self.cash -= T - now + k
            self.g = T / self.gpx
            self.cost += k
            self.orders += abs(T - now) > 1e-9
            self.want_gold = w

    def bitcoin(self, px, w, vol, midnight, gap=None):
        """Correction of the coins (00:00 only), then the contract. gap: price really paid over the slot's price, if Best MINT traded."""
        p, E = self.p, self.value(px)
        S, tc = (self.cx + self.ck) * px, 0.
        if midnight and abs(S - p["coins"] * E) > p["zone_coins"] * E:
            tc = p["coins"] * E - S
            k = abs(tc) * (p["coin_ex"] + p["both"])
            if tc > 0:
                fb = max(tc - max(self.dollars, 0.), 0.)                      # what the dollars there do not cover is bought in the funds
            elif p["funds_first"]:                                            # the exchanges give up only what stands above their usual coins: they secure the short
                fb = -min(-tc - min(-tc, max(self.cx * px - p["at_ex"] * E, 0.)), self.ck * px)
            else:
                fb = 0.
            self.dollars -= tc - fb + k
            self.cx += (tc - fb) / px
            self.ck += fb / px
            self.cash -= fb
            self.cost += k
            self.orders += 1
            if self.cx < 0:                                                   # fewer coins there than must be sold: the rest leaves the funds
                self.ck += self.cx
                self.cash -= self.cx * px
                self.dollars += self.cx * px
                self.cx = 0.
            S = (self.cx + self.ck) * px
        X = .5 * w * E
        off = abs(S + self.q * px - tc - X) > p["zone_net"] * E
        if w != self.w or tc or self.bare or (midnight and off):
            if tc and w == self.w and not off and not self.bare:
                X = S + self.q * px - tc                                      # only the pair changes, not the bet
            t = X - S - self.q * px
            net = t + tc
            worse = net * gap if gap is not None and w != self.w else abs(net) * (p["slip"] + p["slip_vol"] * vol)
            k = abs(t) * p["contract"] + worse
            self.dollars -= k
            self.q += t / px
            self.cost += k
            self.orders += abs(t) > 1e-9
            self.w = w
            self.bare = False

    def check(self, hour, px, arrives):
        """Once a day: order a move when coins or dollars at the exchanges are out of range (C5)."""
        p, E = self.p, self.value(px)
        out = abs(self.dollars) > p["zone_dollars"] * E or not p["ex_low"] * E <= self.cx * px <= p["ex_high"] * E
        if out and self.due is None:
            self.due = arrives

    def deliver(self, hour, px):
        p = self.p
        if self.due is None or hour < self.due:
            return
        E, self.due = self.value(px), None
        if abs(self.dollars) > p["zone_dollars"] * E:
            self.cash += self.dollars
            self.dollars = 0.
            self.moves += 1
        if not p["ex_low"] * E <= self.cx * px <= p["ex_high"] * E:
            t = min(p["at_ex"] * E / px - self.cx, self.ck)
            k = abs(t) * px * (p["coin_ex"] + p["coin_fund"])
            self.cx += t
            self.ck -= t
            self.cash -= k
            self.cost += k
            self.moves += 1
            self.orders += 2

    def hour(self, px, nx, m, mx, high, low, bill, fund):
        """px, nx: Bitcoin now and an hour later; m, mx, high, low: the contract's own price. bill, fund: a day's T-bill income, a year's funding."""
        p = self.p
        if self.q:
            x = high if self.q < 0 else low
            eq = p["value"] * self.cx * x * px / m + self.dollars + self.q * (x - m)
            cover = eq / (abs(self.q) * x)
            self.low = min(self.low, cover)
            if cover < p["demand"]:                                           # the exchange closes the contract at the worst price of the hour
                self.closed += 1
                k = abs(self.q) * x * p["contract"]
                self.dollars += self.q * (x - m) - k
                self.cost += k
                self.q = 0.
                self.bare = True
        self.dollars += self.q * (mx - m) - self.q * m * fund / 8760
        self.cash += self.cash * bill / 24 - self.ck * px * p["coin_fund_fee"] / 8760 - self.g * self.gpx * p["gold_fee"] / 8760
        if self.dollars < 0:
            self.dollars += self.dollars * (bill / 24 + p["debt"] / 8760)
        if self.cash < 0:                                                     # only after a jump far beyond the past: money owed at the broker costs the same
            self.cash += self.cash * p["debt"] / 8760

    def exchange_loss(self, px, m):
        """Points lost if one of the two exchanges fails whole and the price falls 25% while its half of the short is bare."""
        return (100 * (self.cx * px + max(self.dollars, 0.)) / 2 + 12.5 * max(-self.q * m, 0.)) / self.value(px)


# ------------------------------------------------------------------ New York sessions (for moves that need the funds to be open)
def nyse(d):
    if d.weekday() > 4:
        return False
    y = d.year
    nth = lambda m, wd, n: date(y, m, 1) + timedelta((wd - date(y, m, 1).weekday()) % 7 + 7 * (n - 1))  # noqa: E731
    a, b, c = y % 19, y // 100, y % 100
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    k = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    m = (a + 11 * h + 22 * k) // 451
    q = h + k - 7 * m + 114
    move = lambda x: x - ONE if x.weekday() == 5 else x + ONE if x.weekday() == 6 else x  # noqa: E731
    ny, last = date(y, 1, 1), date(y, 5, 31)
    return d not in {ny + ONE if ny.weekday() == 6 else ny, nth(1, 0, 3), nth(2, 0, 3), date(y, q // 31, q % 31 + 1) - 2 * ONE,
                     last - timedelta(last.weekday()), move(date(y, 6, 19)), move(date(y, 7, 4)), nth(9, 0, 1), nth(11, 3, 4), move(date(y, 12, 25))}


def arrival(d):
    """Day on which a move ordered on day d arrives: the next New York session."""
    d += ONE
    while not nyse(d):
        d += ONE
    return d


# ------------------------------------------------------------------ chained files
def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:32]


def read_inputs():
    f = f"{LOG}/inputs.jsonl"
    if not os.path.exists(f):
        return []
    t = open(f).read()
    if t and not t.endswith("\n"):
        raise Halt("STOP: inputs.jsonl ends in half a line")
    out, prev = [], "0" * 32
    for i, line in enumerate(t.splitlines(), 1):
        r = json.loads(line)
        h = r.pop("hash")
        if r["prev"] != prev or h != digest(r) or r["day"] != str(START + (i - 1) * ONE):
            raise Halt(f"STOP: inputs.jsonl line {i} was altered, removed or moved")
        prev = r["hash"] = h
        out.append(r)
    return out


def add_input(old, r):
    r["prev"] = old[-1]["hash"] if old else "0" * 32
    r["hash"] = digest(r)
    os.makedirs(LOG, exist_ok=True)
    with open(f"{LOG}/inputs.jsonl", "a") as f:
        f.write(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n")
        f.flush()
        os.fsync(f.fileno())
    old.append(r)


COLUMNS = ["day", "book", "equity", "return", "best_mint", "gap", "cost", "cost_to_date", "coins_at_exchanges", "dollars_at_exchanges", "coins_in_funds", "contract", "gold", "t_bills",
           "lowest_cover", "closed_by_exchange", "moves", "orders", "one_exchange_loss", "funding", "note"]


def walk(inputs):
    """Rows of every saved day, worked out from the first day on."""
    first = inputs[0]
    acc = {b: Account(MONEY) for b in BOOKS}
    pending = {b: None for b in BOOKS}
    last = dict.fromkeys(BOOKS, MONEY)
    for i, r in enumerate(inputs):
        d = date.fromisoformat(r["day"])
        for b in BOOKS:
            a = acc[b]
            before = (a.cost, a.closed, a.moves, a.orders)
            a.low = 9.
            p, m = r["price"], r["contract"]
            if i == 0:
                g = first["gold_before"] if b == BOOKS[0] else first["funds_before"]
                a.set_up(p[0], (g[1], g[2]))
            elif pending[b] is not None:
                a.gold(p[0], pending[b])
            pending[b] = None
            for h in range(24):
                if h % 6 == 0:
                    a.bitcoin(p[h], r["size"][h // 6], r["vol"][h // 6], h == 0, r["gap"][h // 6])
                if h == CHECK_HOUR:
                    a.check(24 * i + h, p[h], 24 * (i + (arrival(d) - d).days) + h)
                a.deliver(24 * i + h, p[h])
                a.hour(p[h], p[h + 1], m[h], m[h + 1], r["high"][h], r["low"][h], r["bill"], r["funding"])
            old = a.gpx
            sessions = r["gold"] if b == BOOKS[0] else r["funds"]
            for k, (s, close, w) in enumerate(sessions):
                a.gpx = close
                if k < len(sessions) - 1:                                    # Best MINT booked several sessions at once: each trades at its own close
                    a.gold(p[24], w)
                else:
                    pending[b] = w                                           # the usual case: first work of the next day
            E = a.value(p[24])
            ret = E / last[b] - 1
            last[b] = E
            note = r["notes"] + (r["fund_notes"] if b == BOOKS[1] else [])
            if a.due is not None:
                note.append("a move is on its way")
            if old and abs(a.gpx / old - 1) > .1:
                note.append("gold moved over 10%")
            share = lambda x: f"{x / E:.5f}"  # noqa: E731
            yield dict(day=r["day"], book=b, equity=f"{E:.6f}", **{"return": f"{ret:.10f}"}, best_mint=f"{r['best_mint']:.10f}", gap=f"{ret - r['best_mint']:.10f}",
                       cost=f"{a.cost - before[0]:.6f}", cost_to_date=f"{a.cost:.6f}", coins_at_exchanges=share(a.cx * p[24]), dollars_at_exchanges=share(a.dollars),
                       coins_in_funds=share(a.ck * p[24]), contract=share(a.q * m[24]), gold=share(a.g * a.gpx), t_bills=share(a.cash), lowest_cover=f"{a.low:.4f}",
                       closed_by_exchange=str(a.closed - before[1]), moves=str(a.moves - before[2]), orders=str(a.orders - before[3]),
                       one_exchange_loss=f"{a.exchange_loss(p[24], m[24]):.2f}", funding=f"{r['funding']:.6f}", note="; ".join(note))


def read_rows():
    f = f"{LOG}/daily.csv"
    if not os.path.exists(f):
        return []
    with open(f, newline="") as x:
        s = x.read()
    return list(csv.DictReader(io.StringIO(s[:s.rfind("\n") + 1])))           # a line cut off by a crash is worked out again


def write_rows(old, rows):
    """Every old row must come out again exactly; the file is replaced in one step."""
    if len(old) > len(rows) or any(a != b for a, b in zip(old, rows)):
        i = next((i for i, (a, b) in enumerate(zip(old, rows)) if a != b), len(rows))
        raise Halt(f"STOP: row {i + 2} of daily.csv does not follow from the saved inputs")
    f = f"{LOG}/daily.csv"
    with open(f + ".new", "w", newline="") as x:
        w = csv.DictWriter(x, COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
        x.flush()
        os.fsync(x.fileno())
    os.replace(f + ".new", f)


# ------------------------------------------------------------------ sources
def git(*a):
    r = subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True, timeout=300)
    if r.returncode:
        raise Late(f"git {a[0]}: {r.stderr.strip()[-120:]}")
    return r.stdout


def paper_test(T):
    """Decisions, days and gold closes of a running test, after checking its rules and its chain. Read only."""
    ref = "refs/refined/" + T["branch"].split("-")[-1]
    git("fetch", "-q", "--depth=1", "--filter=blob:none", "origin", f"+refs/heads/{T['branch']}:{ref}")
    show = lambda f: git("show", f"{ref}:{T['dir']}/{f}")  # noqa: E731
    c = json.loads(show("log/config.json"))
    frozen = c.pop("frozen")
    if c["rules_hash"] != T["rules"] or frozen != hashlib.sha256(json.dumps(c, sort_keys=True).encode()).hexdigest()[:16]:
        raise Halt(f"STOP: the rules of {T['branch']} were changed")
    out = []
    for n in ("decisions.csv", "daily.csv"):
        R, prev = list(csv.DictReader(io.StringIO(show("log/" + n)))), "0" * 16
        for i, r in enumerate(R, 2):
            if r["prev"] != prev or r["hash"] != hashlib.sha256(json.dumps([str(r[k]) for k in r if k != "hash"]).encode()).hexdigest()[:16]:
                raise Halt(f"STOP: {T['branch']} {n} line {i} is altered")
            prev = r["hash"]
        out.append(R)
    return dict(decisions=[r for r in out[0] if r["model"] == T["model"]], days={r["day"]: r for r in out[1]}, gold=json.loads(show("data/gold.json")), column=T["column"])


def web(u):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=40) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429 or i == 3:
                raise Late(f"{u.split('/')[2]} answers {e.code}") from e
        except (OSError, ValueError) as e:
            if i == 3:
                raise Late(f"{u.split('/')[2]}: {type(e).__name__}") from e
        time.sleep(2 * i + 1)


def stamp(d):
    return int(datetime(d.year, d.month, d.day, tzinfo=UTC).timestamp())


def coin_prices(d, patient=True):
    """Coinbase, 25 marks from 00:00 to 00:00: last trade before each hour. Not patient (3 days on): a longer silence keeps the trade before it."""
    a = stamp(d)
    f = lambda t: datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: E731
    r = web(f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=3600&start={f(a - 3600 * 48)}&end={f(a + 3600 * 24)}")
    try:
        c = {x[0] + 3600: float(x[4]) for x in r if x[4] and 0 < float(x[4]) < math.inf}      # empty, zero, negative or no number: no price
    except (KeyError, IndexError, TypeError, ValueError) as e:
        raise Late("Coinbase's answer can't be read") from e
    out = []
    for k in range(25):
        v = next((c[a + 3600 * (k - j)] for j in range(4 if patient else 48) if a + 3600 * (k - j) in c), None)       # an hour without a trade: the trade before it
        if v is None:
            raise Late(f"Coinbase has no price for {d} {k}:00")
        out.append(v)
    if patient and a + 3600 * 24 not in c:
        raise Late(f"Coinbase has not finished {d}")
    return out


def contract_prices(d, coin=None):
    """Kraken Futures' own closing price (mark), hourly: 25 marks, highs and lows, missing hours. With coin (3 days on): a missing hour follows the coin price."""
    a = stamp(d)
    try:
        r = web(f"https://futures.kraken.com/api/charts/v1/mark/PF_XBTUSD/1h?from={a - 3600}&to={a + 3600 * 24}")
        c = {x["time"] // 1000: x for x in r.get("candles", []) if all(0 < float(x[n]) < math.inf for n in ("close", "high", "low"))}
    except (Late, AttributeError, KeyError, TypeError, ValueError) as e:      # a dead or changed source, too, must not end the test after 3 days
        if coin is None:
            raise Late(f"Kraken's prices: {e}") from e
        c = {}
    gone = sum(a + 3600 * k not in c for k in range(-1, 24))
    if gone and coin is None:
        raise Late(f"Kraken lacks an hour of {d}")
    m, basis = [], 1.
    for k in range(25):
        x = c.get(a + 3600 * (k - 1))
        m.append(float(x["close"]) if x else coin[k] * basis)
        if coin:
            basis = m[k] / coin[k]
    edge = lambda k, n, f: f([float(c[a + 3600 * k][n])] if a + 3600 * k in c else [], m[k], m[k + 1])  # noqa: E731
    return m, [edge(k, "high", lambda v, x, y: max(v + [x, y])) for k in range(24)], [edge(k, "low", lambda v, x, y: min(v + [x, y])) for k in range(24)], gone


def funding(d):
    """What a long contract paid over the day, as a yearly rate (Kraken, hourly)."""
    r = web("https://futures.kraken.com/derivatives/api/v3/historical-funding-rates?symbol=PF_XBTUSD")
    try:
        r = [float(x["relativeFundingRate"]) for x in r["rates"] if x["timestamp"][:10] == str(d)]
    except (KeyError, TypeError, ValueError) as e:                            # Kraken can send an error text as a good answer
        raise Late("Kraken's funding answer can't be read") from e
    return (sum(r) / len(r) * 8760 if len(r) >= 18 else None), len(r)


def yahoo(sym):
    r = web(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=2y&interval=1d")
    try:
        r = r["chart"]["result"][0]
        return {str(datetime.fromtimestamp(t, NY).date()): float(c) for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if c}
    except (KeyError, TypeError, IndexError) as e:
        raise Late(f"Yahoo has no prices for {sym}") from e


def size_at(T, t):
    """Average size and volatility of the four Bitcoin books after the decision at t, and the price really paid there."""
    now = [next((r for r in reversed(T["decisions"]) if r["book"] == f"btc {h:02d}" and r["decision_utc"] <= t), None) for h in (0, 6, 12, 18)]
    w = sum(float(r["held_weight"]) for r in now if r) / 4
    r = next((r for r in now if r and r["decision_utc"] == t), None)
    vols = [float(x["volatility"]) for x in now if x]
    gap = float(r["quote"]) / float(r["price"]) - 1 if r and r["quote"] else None
    return w, float(r["volatility"]) if r else (sum(vols) / len(vols) if vols else .04), gap


def gold_at(T, s):
    """Gold size that is filled at the close of session s: newest decision on an earlier session, logged by that day."""
    w = 0.
    for r in T["decisions"]:
        if r["book"] == "gold" and r["note"] < s and r["decision_utc"][:10] <= s:
            w = float(r["held_weight"])
    return w


def gather(d, old, tests, fund_px, bills, today):
    """Everything day d needs, or Late."""
    s, t0 = str(d), lambda h: f"{d}T{h:02d}:00:00Z"
    notes, fund_notes, patient = [], [], (today - d).days < 3
    moved = bool(old and old[-1]["source"] == "FWD-LONG200")
    T, source = None, "FWD-V1"
    if not moved and s <= V1_END:
        try:
            T = tests(source)
        except Late:
            if (today - d).days <= GIVEUP:
                raise
        if T and s not in T["days"]:
            if (today - d).days <= GIVEUP:
                raise Late(f"Best MINT's result for {s} is not there yet")
            T = None
    if T is None:
        source = "FWD-LONG200"
        T = tests(source)
        if s not in T["days"]:
            raise Late(f"Best MINT's result for {s} is not there yet")
        notes.append("same rule read from FWD-LONG200")
    day = T["days"][s]
    if day["void"]:
        notes.append("Best MINT marks the day as incomplete")
    until = day["note"].split("gold to ")[1][:10]
    since = old[-1]["gold_to"] if old else (d - ONE).isoformat()
    try:
        f, n = funding(d)
    except Late:
        if patient:
            raise
        f, n = None, 0
    if f is None:
        if patient:
            raise Late(f"only {n} hours of funding for {s}")
        f = 0.
        notes.append("no funding data")
    if any(k <= s for k in bills):
        bill = max(bills[max(k for k in bills if k <= s)] / 100 - .0025, 0.) / 365
    elif old and not patient:
        bill = old[-1]["bill"]
        notes.append("no T-bill rate, the last one kept")
    else:
        raise Late("no T-bill rate")
    try:
        price = coin_prices(d)
    except Late:
        if patient:
            raise
        price = coin_prices(d, False)
        notes.append("hours without a Coinbase price")
    contract, high, low, gone = contract_prices(d, None if patient else price)
    if gone:
        notes.append(f"{gone} hours without a Kraken price")
    if any(abs(x / y - 1) > .03 for x, y in zip(contract, price)) and patient:
        print(f"TELL: Coinbase and Kraken are over 3% apart on {s}; the day waits until it is 3 days old")
        raise Late(f"Coinbase and Kraken are over 3% apart on {s}")            # what is saved stays, so the sources get time to put it right
    if any(h > 1.25 * max(x, y) or lo < .75 * min(x, y) for h, lo, x, y in zip(high, low, contract, contract[1:])):
        notes.append("an hour's highest or lowest price is far from both its ends")
    L = [size_at(T, t0(h)) for h in (0, 6, 12, 18)]
    if not {t0(h) for h in (0, 6, 12, 18)} <= {r["decision_utc"] for r in T["decisions"] if r["book"].startswith("btc")}:
        notes.append("Best MINT missed a Bitcoin decision")
    both = {k: tuple(fund_px[y][k] for y in FUNDS) for k in fund_px["GLDM"] if k in fund_px["IAUM"]}
    if nyse(d) and s not in both:
        if patient:
            raise Late(f"no fund close for {s}")
        fund_notes.append("no fund close")
    base = old[0]["funds_base"] if old else None
    r = dict(day=s, source=source, source_hash=day["hash"], best_mint=float(day[T["column"]]), size=[x[0] for x in L], vol=[x[1] for x in L], gap=[x[2] for x in L],
             price=price, contract=contract, high=high, low=low, funding=f, bill=bill, gold_to=max(until, since),
             gold=[[k, v, gold_at(T, k)] for k, v in sorted(T["gold"].items()) if since < k <= until], notes=notes, fund_notes=fund_notes)
    if not old:
        k = max((k for k in both if k < s), default=None)
        if k is None:
            raise Late("no fund close before the first day")
        base = r["funds_base"] = list(both[k])
        g = max(k for k in T["gold"] if k < s)
        r["gold_before"] = [g, T["gold"][g], gold_at(T, g)]
        r["funds_before"] = [k, 1., gold_at(T, k)]
    r["funds"] = [[s, sum(x / y for x, y in zip(both[s], base)) / 2, gold_at(T, s)]] if s in both else []
    if any(abs(x / y - 1) > .03 for x, y in zip(contract, price)):
        r["notes"].append("contract over 3% away from Bitcoin")
    r["seen"] = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    return r


# ------------------------------------------------------------------ commands
def rules():
    return {n: hashlib.sha256(open(f"{HERE}/{n}", "rb").read()).hexdigest() for n in ("RULES.md", "refined.py")}


def guard():
    f = f"{LOG}/frozen.json"
    if not os.path.exists(f):
        raise Halt("STOP: not frozen yet")
    if json.load(open(f))["files"] != rules():
        raise Halt("STOP: the rules or the program were changed")


def run():
    guard()
    now = datetime.now(UTC)
    today = now.date()
    if today <= START:
        print(f"NOTHING TO DO before {START + ONE}")
        return
    lock = open(f"{LOG}/.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("ANOTHER RUN IS GOING ON, nothing done")
        return
    old = read_inputs()
    d = START + len(old) * ONE
    added, loaded = 0, {}

    def tests(name):
        if name not in loaded:
            loaded[name] = paper_test(dict([("FWD-V1", V1), ("FWD-LONG200", L2)])[name])
        return loaded[name]

    try:
        if d < today:
            gone = set()
            for r in old:
                if r["source"] in gone:
                    continue
                try:
                    x = tests(r["source"])["days"].get(r["day"])
                except Late as e:                                             # a test that has ended may disappear; one that still feeds this record may not
                    if r["source"] == old[-1]["source"] and (today - d).days <= GIVEUP:
                        raise
                    print(f"NOTE: {r['source']} can't be read again: {e}")
                    gone.add(r["source"])
                    continue
                if not x or x["hash"] != r["source_hash"]:
                    raise Halt(f"STOP: Best MINT's day {r['day']} was changed after it was read")
            fund_px = {}
            for y in FUNDS:
                try:
                    fund_px[y] = yahoo(y)
                except Late as e:                                             # only the second account needs the funds
                    print(f"NOTE: {e}")
                    fund_px[y] = {}
                time.sleep(2)
            try:
                bills = yahoo("%5EIRX")
            except Late:
                if (today - d).days < 3:
                    raise
                bills = {}
        while d < today:
            add_input(old, gather(d, old, tests, fund_px, bills, today))
            added += 1
            d += ONE
    except Late as e:
        print(("LATE: " if (today - d).days >= 3 else "WAITING: ") + str(e))
    if not old:
        return
    was = read_rows()
    rows = list(walk(old))
    write_rows(was, rows)
    for r in rows[len(was):]:
        if r["book"] == BOOKS[0] and r["closed_by_exchange"] != "0":
            print(f"TELL: on {r['day']} an exchange would have closed the bet against Bitcoin")
        if r["book"] == BOOKS[0] and float(r["one_exchange_loss"]) > 25:
            print(f"TELL: on {r['day']} one failing exchange could have cost {r['one_exchange_loss']} points, above the 25 planned")
        if r["book"] == BOOKS[0] and any(x in r["note"] for x in ("contract over 3%", "gold moved over", "far from both its ends")):
            print(f"TELL: odd price on {r['day']} ({r['note']})")
    print(f"SAVED {added} days, last {old[-1]['day']}")


def months(rows):
    """Growth of the judged account less Best MINT, for every complete month, in points."""
    M = {}
    for r in rows:
        if r["book"] == BOOKS[0]:
            a = M.setdefault(r["day"][:7], [0, 1., 1.])
            a[0] += 1
            a[1] *= 1 + float(r["return"])
            a[2] *= 1 + float(r["best_mint"])
    full = lambda m: (date(int(m[:4]) + (m[5:] == "12"), int(m[5:]) % 12 + 1, 1) - date(int(m[:4]), int(m[5:]), 1)).days  # noqa: E731
    return [(m, 100 * (a[1] - a[2])) for m, a in sorted(M.items()) if a[0] == full(m)]


def upper_tail(t, n):
    """P(Student t with n degrees of freedom > t), by Simpson's rule."""
    c = math.gamma((n + 1) / 2) / math.gamma(n / 2) / math.sqrt(n * math.pi)
    f = lambda x: c * (1 + x * x / n) ** (-(n + 1) / 2)  # noqa: E731
    k, a = 2000, abs(t)
    s = a / k / 3 * sum(f(a * i / k) * (1 if i in (0, k) else 4 if i % 2 else 2) for i in range(k + 1))
    return .5 - s if t > 0 else .5 + s


def judge(gaps):
    """The two registered questions on monthly gaps in points."""
    n, out = len(gaps), {}
    e = statistics.stdev(gaps) / math.sqrt(n)
    for name, less in (("cheaper than the record", 0.), ("real new money", OVERCHARGE / 12)):
        m = statistics.mean(gaps) - less
        p = upper_tail(m / e, n - 1)
        out[name] = dict(points_a_year=round(12 * m, 2), error=round(12 * e, 2), p=round(p, 5), verdict="PASS" if p < PASS else "WORSE" if 1 - p < PASS else "not proven")
    return out


def look():
    verify()
    rows = read_rows()
    g = months(rows)
    n = max((k for k in LOOKS if k <= len(g)), default=None)
    if n is None:
        print(f"NO LOOK: {len(g)} complete months, the first look is after {LOOKS[0]}")
        return
    days = [r for r in rows if r["book"] == BOOKS[0] and r["day"][:7] <= g[n - 1][0]]
    bad = sum(bool(r["note"].replace("same rule read from FWD-LONG200", "").replace("a move is on its way", "").strip("; ")) for r in days)
    print(f"LOOK after {n} months; days with a remark: {bad} of {len(days)}")
    if bad > .05 * len(days):
        print("INVALID: more than 5% of days carry a remark")
        return
    print(json.dumps(judge([x for _, x in g[:n]]), indent=1))


def verify():
    guard()
    old = read_inputs()
    rows = read_rows()
    again = list(walk(old)) if old else []
    if rows != again:
        raise Halt("STOP: daily.csv does not follow from the saved inputs")
    print(f"records and rules unchanged: {len(old)} days")


def report():
    verify()
    rows = read_rows()
    for b in BOOKS:
        R = [r for r in rows if r["book"] == b]
        if not R:
            continue
        peak = fall = 0.
        for r in R:
            peak = max(peak, float(r["equity"]), MONEY)
            fall = max(fall, 1 - float(r["equity"]) / peak)
        mint = math.prod(1 + float(r["best_mint"]) for r in R)
        print(json.dumps(dict(account=b, days=len(R), money=round(float(R[-1]["equity"]), 2), best_mint=round(MONEY * mint, 2), worst_fall_pct=round(100 * fall, 2), costs=float(R[-1]["cost_to_date"]),
                              moves=sum(int(r["moves"]) for r in R), closed_by_exchange=sum(int(r["closed_by_exchange"]) for r in R),
                              largest_loss_one_exchange=max(float(r["one_exchange_loss"]) for r in R), lowest_cover=min(float(r["lowest_cover"]) for r in R))))


def check():
    d = datetime.now(UTC).date() - ONE
    for name, f in (("Best MINT's log", lambda: paper_test(V1)["days"]), ("the same rule's log", lambda: paper_test(L2)["days"]), ("Coinbase", lambda: coin_prices(d)), ("Kraken prices", lambda: contract_prices(d)[0]),
                    ("Kraken funding", lambda: [funding(d)[1]] * funding(d)[1]), ("GLDM", lambda: yahoo("GLDM")), ("IAUM", lambda: yahoo("IAUM")), ("T-bills", lambda: yahoo("%5EIRX"))):
        try:
            print(f"{name}: {len(f())} values")
        except Late as e:
            print(f"{name}: LATE, {e}")


def freeze():
    if os.path.exists(f"{LOG}/inputs.jsonl"):
        raise Halt("STOP: the test has begun")
    if datetime.now(UTC).date() >= START:
        raise Halt("STOP: too late to freeze")
    os.makedirs(LOG, exist_ok=True)
    with open(f"{LOG}/frozen.json", "w") as f:
        json.dump(dict(frozen=datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), files=rules()), f, indent=1)
    print("frozen")


if __name__ == "__main__":
    C = dict(run=run, verify=verify, report=report, look=look, check=check, freeze=freeze)
    if len(sys.argv) != 2 or sys.argv[1] not in C:
        raise SystemExit(__doc__)
    try:
        C[sys.argv[1]]()
    except Exception as e:                                                    # said with STOP, because the scheduled task reports only that word
        raise SystemExit(f"STOP: the program broke off, {type(e).__name__}: {e}") from e
