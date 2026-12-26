#!/usr/bin/env python3
"""FWD-MIX: paper accounts of $10,000 from 1 January 2027 00:00 UTC. Rules in RULES.md. Paper only: public prices and other tests' logs in, rows out; no account, login or order.

  mix.py run      once a day: save what is newly known to log/inputs.csv, then write one row a day and account to log/daily.csv for every day whose inputs are complete
  mix.py report   accounts side by side, costs, worst falls, largest share at one company (no verdict)
  mix.py look     the registered comparison; only after 12, 24 and 36 months
  mix.py verify   both chains, and every row worked out again from the saved inputs
  mix.py check    do the sources answer? names and dates only, nothing is saved
  mix.py freeze   once, before the first day
Standard library only. An unknown price is never filled: the day waits. The first value seen stays."""
import calendar, csv, glob, hashlib, http.client, io, json, math, os, statistics, subprocess, sys, time, urllib.error, urllib.request
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
H = os.path.dirname(os.path.abspath(__file__)); LOG = f"{H}/log"; CRASHLOG = f"{H}/../record_job/log/crash"; NY = ZoneInfo("America/New_York"); UTC = timezone.utc; ONE = timedelta(days=1)
START = date(2027, 1, 1); MONEY = 10000.; WARM = 330                      # days of Bitcoin prices before the first day, for the averages only
V1 = dict(branch="claude/project-thread-1hg7pr", dir="research/ideal/forward/v14/log", rules="e5448aef620766fe", mint="version 1")
L2 = dict(branch="claude/project-thread-5ehhq1", dir="research/dd/forward200/log", rules="5fb8b12e68380db5", mint="Best MINT", new="200-day rule")
FUNDS = ("IBIT", "FBTC", "BITI", "GLDM", "PHYS", "SHRIX"); SYMS = FUNDS[:-1] + ("BTC=F", "SHRIX"); COINS6 = ("00", "06", "12", "18"); LOOKS = (15, 30, 60, 120)
COMPANY = {"IBIT": "Coinbase (keeps IBIT's coins)", "FBTC": "Fidelity (FBTC)", "BITI": "ProShares (BITI)", "GLDM": "JPMorgan (keeps GLDM's gold)", "PHYS": "Royal Canadian Mint (keeps PHYS's gold)", "SHRIX": "Stone Ridge (SHRIX)"}
BOOKS = ("Best MINT", "MINT + 200-day", "60% Best MINT + T-bills", "GROWTH", "CORE", "CORE without SHRIX", "SPREAD")
# account weights. btc: trend in the Bitcoin fund, idle money in the reserve; gold; res: fund reserve; cat: catastrophe fund; crash: ready dollars; ex: coins on an exchange; fb: trend at four speeds in two funds; bill: T-bills
MIX = {"CORE": dict(btc=.30, gold=.30, res=.20, cat=.10, crash=.10), "CORE without SHRIX": dict(btc=.30, gold=.30, res=.20, bill=.10, crash=.10), "SPREAD": dict(ex=.25, fb=.25, gold2=.50)}
SHARE = {"GROWTH": ("MINT + 200-day", .90), "60% Best MINT + T-bills": ("Best MINT", .60)}
SWING = {"CORE without SHRIX": 8.7, "CORE": 8.7, "GROWTH": 12.3, "SPREAD": 12.8, "Best MINT": 14.2}; SCALE = {k: round(SWING[k] / SWING["Best MINT"], 3) for k in ("CORE without SHRIX", "GROWTH", "CORE", "SPREAD")}       # planned yearly swings, fixed here
JUDGED = ("CORE without SHRIX", "GROWTH")                                  # AP, 25 December 2026: the form an ordinary account can hold is judged; CORE with the insurance fund runs beside it for comparison
NEED = {b: FUNDS if "cat" in w else tuple(y for y in FUNDS if y != "SHRIX") for b, w in MIX.items()}      # closes a monthly reset waits for
STOP = {"CORE": (.10, .15), "CORE without SHRIX": (.10, .15), "GROWTH": (.15, .20), "SPREAD": (.15, .18)}; LIMITS = (.25, .10, .05); LOOK = (12, 24, 36); PASS = .05 / 6
TB_FEE = .001; COIN_FUND = .0005; COIN_EX = .0008; GOLD = .0032; PAIR = .0005; ENTER = .10; GIVEUP = 7; V1_END = "2027-12-22"      # last of FWD-V1's 365 days
IN = ["kind", "key", "sym", "value", "extra", "seen", "prev", "hash"]
OUT = ["day", "book", "equity", "return", "mint", "btc", "gold", "reserve", "catastrophe", "crash", "bills", "cost", "cost_to_date", "coin_share", "gold_share", "company", "company_share", "at", "tbill", "note", "prev", "hash"]
PARTS = ("mint", "btc", "gold", "reserve", "catastrophe", "crash", "bills")
class Halt(SystemExit): pass
def clock(): return datetime.now(UTC)


# ------------------------------------------------------------------ calendar
def nyse(d):
    """is it a New York session day? (known holidays; an unplanned closing shows as 'noclose')"""
    if d.weekday() > 4: return False
    y = d.year; nth = lambda m, wd, n: date(y, m, 1) + timedelta((wd - date(y, m, 1).weekday()) % 7 + 7 * (n - 1)); a, b, c = y % 19, y // 100, y % 100; h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30; l = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7; m = (a + 11 * h + 22 * l) // 451; q = h + l - 7 * m + 114
    move = lambda x: x - ONE if x.weekday() == 5 else x + ONE if x.weekday() == 6 else x; ny = date(y, 1, 1); last = date(y, 5, 31)
    return d not in {ny + ONE if ny.weekday() == 6 else ny, nth(1, 0, 3), nth(2, 0, 3), date(y, q // 31, q % 31 + 1) - 2 * ONE, last - timedelta(last.weekday()), move(date(y, 6, 19)), move(date(y, 7, 4)), nth(9, 0, 1), nth(11, 3, 4), move(date(y, 12, 25))}
def half(d):
    """New York closes at 13:00: the day after Thanksgiving, 24 December, 3 July"""
    return nyse(d) and (d.month == 11 and d.weekday() == 4 and not nyse(d - ONE) or (d.month, d.day) in ((12, 24), (7, 3)))
def expiry(d):
    """last Friday of the month on which the CME month contract ends (or the session before); from the day after it, next month's"""
    def e(y, m):
        x = date(y, m, calendar.monthrange(y, m)[1])
        while x.weekday() != 4: x -= ONE
        while not nyse(x): x -= ONE
        return x
    z = e(d.year, d.month); return z if d <= z else e(d.year + (d.month == 12), d.month % 12 + 1)
D = date.fromisoformat; mark = lambda d, h: f"{d}T{h}"; utc = lambda s: datetime.strptime(s, "%Y-%m-%dT%H").replace(tzinfo=UTC)


# ------------------------------------------------------------------ chained files
digest = lambda r, cols: hashlib.sha256(json.dumps([str(r[c]) for c in cols if c != "hash"]).encode()).hexdigest()[:32]
def read(name, cols):
    f = f"{LOG}/{name}.csv"
    if not os.path.exists(f): return []
    t = open(f, newline="").read()
    if t and not t.endswith("\n"): raise Halt(f"STOP: {name}.csv ends in half a line; put back the last committed file")
    R = list(csv.DictReader(io.StringIO(t))); prev = "0" * 32
    for i, r in enumerate(R, 2):
        if list(r) != cols or r["prev"] != prev or r["hash"] != digest(r, cols): raise Halt(f"STOP: {name}.csv line {i} was altered, removed or moved")
        prev = r["hash"]
    return R
def append(name, cols, old, new):
    if not new: return
    prev = old[-1]["hash"] if old else "0" * 32
    for r in new: r["prev"] = prev; r["hash"] = prev = digest(r, cols)
    s = io.StringIO(); w = csv.DictWriter(s, cols, lineterminator="\n")
    if not old: w.writeheader()
    w.writerows(new); os.makedirs(LOG, exist_ok=True)
    with open(f"{LOG}/{name}.csv", "a", newline="") as f: f.write(s.getvalue()); f.flush(); os.fsync(f.fileno())
class Known:
    """everything saved so far, by kind"""
    def __init__(s, rows=()): s.rows = list(rows); s.new = []; s.d = {}; [s.put(r) for r in s.rows]
    def put(s, r): s.d.setdefault(r["kind"], {})[r["key"], r["sym"]] = r
    def has(s, kind, key, sym=""): return (str(key), sym) in s.d.get(kind, {})
    def add(s, kind, key, sym, value, **extra):
        if s.has(kind, key, sym): return False
        r = dict(kind=kind, key=str(key), sym=sym, value="" if value is None else repr(value) if isinstance(value, float) else str(value), extra=json.dumps(extra, sort_keys=True, separators=(",", ":")) if extra else "", seen=datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")); s.new.append(r); s.put(r); return True
    def num(s, kind, key, sym=""): r = s.d.get(kind, {}).get((str(key), sym)); return float(r["value"]) if r and r["value"] != "" else None
    def ex(s, kind, key, sym=""): r = s.d.get(kind, {}).get((str(key), sym)); return json.loads(r["extra"]) if r and r["extra"] else {}
    def last(s, kind, sym=""): return max((k for k, y in s.d.get(kind, {}) if y == sym), default=None)


# ------------------------------------------------------------------ rules
def swing(p):
    v = None
    for a, b in zip(p, p[1:]): r = b / a - 1; v = r * r if v is None else .5 ** .05 * v + (1 - .5 ** .05) * r * r
    return math.sqrt(v)
class Signal:
    """one Bitcoin book: above the price `look` days ago; 40% / swing, half below the 200-day average, half while 15% under its best, at most 85%; moves only for 20 points, a switch off or a crossing"""
    def __init__(s, look): s.look = look; s.h = 0.; s.eq = s.pk = 1.; s.low = False; s.px = None
    def grow(s, px):
        if s.px: s.eq *= 1 + s.h * (px / s.px - 1); s.pk = max(s.pk, s.eq)
        s.px = px
    def decide(s, p, low, v):
        w = min(min(1., .4 / v) * (.5 if low else 1.) * (.5 if s.eq < .85 * s.pk else 1.), .85) if p[-1] > p[-1 - s.look] else 0.
        if (w == 0 and s.h > 0) or abs(w - s.h) > .2 or (low != s.low and w != s.h): s.h = w
        s.low = low
class Reserve:
    """on when the middle value of five sessions of the yearly CME premium is above 10%, off below the T-bill rate; a session's signal acts at the next close"""
    def __init__(s): s.b = []; s.on = s.act = False
    def session(s, d, future, coin, bill):
        s.act = s.on; n = (expiry(d) - d).days
        if n >= 5 and future: s.b.append((future / coin - 1) * 365 / n)
        if len(s.b) >= 5: m = statistics.median(s.b[-5:]); s.on = m >= bill if s.on else m > ENTER
class Fund:
    """an account of pools; each pool has dollars and shares by (symbol, purpose). Trades at the close, whole shares (SHRIX in thousandths)."""
    def __init__(s, w, whole=True): s.w = w; s.whole = whole; s.cash = {k: MONEY * v for k, v in w.items()}; s.sh = {k: {} for k in w}; s.last = {}; s.want = {}; s.coins = 0.; s.cpx = 0.; s.exw = 0.; s.resize = set(w); s.part = {}; s.cost = 0.
    def val(s, k): return s.cash[k] + sum(n * s.last[y] for (y, t), n in s.sh[k].items()) + (s.coins * s.cpx if k == "ex" else 0.)
    def total(s): return sum(s.val(k) for k in s.w)
    def book(s, part, x): s.part[part] = s.part.get(part, 0.) + x
    def close(s, y, px, div, split):
        old = s.last.get(y); s.last[y] = px
        for k in s.w:
            for (z, t), n in list(s.sh[k].items()):
                if z == y: s.sh[k][z, t] = n * split; s.cash[k] += n * split * div; s.book(t, n * split * (px + div) - n * old)      # the source gives payouts per new share
    def trade(s, k, y, t, dollars, rate):
        """sets the holding to the whole shares that fit in `dollars`"""
        p = s.last[y]; n = max(dollars, 0.) / p; n = math.floor(n + 1e-9) if s.whole and y != "SHRIX" else math.floor(n * 1000) / 1000 if s.whole else n; o = s.sh[k].get((y, t), 0.); c = abs(n - o) * p * rate
        s.cash[k] -= (n - o) * p + c; s.book(t, -c); s.cost += c; s.sh[k][y, t] = n
        if not n: del s.sh[k][y, t]
def account(fund, vb, wb, wfb, wg, vg, pair, open_, first):
    """decisions of one session at its close. open_: symbols with a close today"""
    if first:                                                          # first session of a month (and the very first): pools back to their weights
        E = fund.total()
        for k in fund.w: fund.cash[k] += E * fund.w[k] - fund.val(k)
        fund.resize = set(fund.w)
    def go(k, want, syms, tag, rate):
        if not all(y in open_ for y in syms): return False
        if fund.want.get(k) != want or k in fund.resize:
            v = fund.val(k)
            for y in sorted(syms, key=lambda y: v * want / len(syms) - fund.sh[k].get((y, tag), 0.) * fund.last[y]): fund.trade(k, y, tag, v * want / len(syms), rate)
            fund.want[k] = want; fund.resize.discard(k); return True
        return False
    cb = COIN_FUND + .02 * vb; cg = GOLD + .02 * vg
    if "btc" in fund.w:
        if fund.sh["btc"].get(("BITI", "reserve")) and (fund.want.get("btc") != wb or "btc" in fund.resize) and "BITI" in open_ and "IBIT" in open_: fund.trade("btc", "IBIT", "reserve", 0, PAIR); fund.trade("btc", "BITI", "reserve", 0, PAIR)
        go("btc", wb, ("IBIT",), "btc", cb)
    if "gold" in fund.w: go("gold", wg, ("GLDM",), "gold", cg)
    if "fb" in fund.w: go("fb", wfb, ("IBIT", "FBTC"), "btc", cb)
    if "gold2" in fund.w: go("gold2", wg, ("GLDM", "PHYS"), "gold", cg)
    if "cat" in fund.w: go("cat", 1., ("SHRIX",), "catastrophe", 0.)
    for k in ("btc", "res"):                                           # the fund reserve: half Bitcoin fund, half BITI
        if k not in fund.w or not {"IBIT", "BITI"} <= set(open_): continue
        a, q = (fund.sh[k].get((y, "reserve"), 0.) * fund.last[y] for y in ("IBIT", "BITI"))
        if pair:
            m = fund.cash[k] + a + q
            if (not q and m > 100) or "res" in fund.resize and k == "res" or q and abs(a - q) / (a + q) > .05 + 60 / (a + q): [fund.trade(k, y, "reserve", m / 2 * .999, PAIR) for y in sorted(("IBIT", "BITI"), key=lambda y: -fund.sh[k].get((y, "reserve"), 0.) * fund.last[y])]
        elif a or q: fund.trade(k, "IBIT", "reserve", 0, PAIR); fund.trade(k, "BITI", "reserve", 0, PAIR)
        if k == "res": fund.resize.discard("res")
    for k in ("bill", "crash"): fund.resize.discard(k)


# ------------------------------------------------------------------ one day after the other
def missing(K, d, session=nyse):
    """what the day still needs"""
    M = [n for n, k in (("FWD-V1's result", "v1"), ("FWD-LONG200's result", "l2"), ("the crash record", "crashto")) if not K.has(k, d)]
    if (d - ONE).weekday() < 5 and not K.has("bill", d - ONE): M.append("the T-bill rate")
    if not all(K.has("cb", mark(d, h)) for h in COINS6) or not K.has("cb", mark(d + ONE, "00")) or not all(K.has("ny", d, h) for h in ("15", "16")): M.append("Bitcoin's price")
    if session(d): M += [f"the close of {y}" for y in SYMS if not K.has("px", d, y)]
    return M
def bill(K, d):
    for i in range(1, 12):
        v = K.num("bill", d - i * ONE)
        if v is not None: return v / 100
    raise Halt(f"STOP: no T-bill rate before {d}")
def logged(K):
    """decisions of the two tests: Bitcoin weights in force at 00:00 of a day, gold weights at a session's close"""
    B = {}; G = []
    for (t, y), r in K.d.get("dec", {}).items(): B.setdefault(y, []).append((t, float(r["value"]), json.loads(r["extra"])["v"]))
    for y in B: B[y].sort()
    for (t, y), r in K.d.get("gold", {}).items(): G.append((t, json.loads(r["extra"])["note"], float(r["value"]), json.loads(r["extra"])["v"]))
    G.sort(); return B, G
def walk(K, start=START, stop=None, session=nyse, whole=True, books=None, warm=None):
    """rows of every day from start on, until something is missing"""
    if not K.d.get("bill"): return                                     # no T-bill rate at all yet: wait, do not stop
    decs, golds = logged(K); eq = {b: MONEY for b in BOOKS}; two = {b: [MONEY * w, MONEY * (1 - w)] for b, (_, w) in SHARE.items()}; F = {b: Fund(w, whole) for b, w in MIX.items()}; paid = dict.fromkeys(BOOKS, 0.)
    ex = {(l, h): Signal(l) for l in LOOKS for h in COINS6}; fb = {l: Signal(l) for l in LOOKS}; res = Reserve(); six = {h: [] for h in COINS6}; p15 = []; low = {}; vol = {}; booked = {}
    for (i, y), r in K.d.get("crash", {}).items(): booked.setdefault(json.loads(r["extra"])["day"], []).append(float(r["value"]))
    d = start - timedelta(WARM)
    while d < start:                                                   # prices before the start: averages and the premium only; every book starts in cash
        for h in COINS6:
            if K.has("cb", mark(d, h)): six[h].append(K.num("cb", mark(d, h)))
        if K.has("ny", d, "15"): p15.append(K.num("ny", d, "15"))
        if warm and d >= warm:                                         # only for the replay: books that already run
            for h in COINS6: step6(ex, h, six[h])
            step15(fb, p15, K.num("ny", d, "16"), session(d))
        if session(d) and K.num("px", d, "BTC=F") and K.has("ny", d, "16"): res.session(d, K.num("px", d, "BTC=F"), K.num("ny", d, "16"), bill(K, d))
        d += ONE
    if warm is None: res.on = res.act = False
    d = start; month = None; gmonth = dict.fromkeys(F)
    while (stop is None or d <= stop) and not missing(K, d, session):
        rb = (bill(K, d) - TB_FEE) / 365; note = []; new_month = month is not None and d.month != month; month = d.month; row = {}; s = str(d); t0 = mark(d, "00")
        r1, r2 = K.num("v1", d), K.num("l2", d); x1, x2 = K.ex("v1", d), K.ex("l2", d); crash = sum(booked.get(s, []))
        for x, n in ((x1, "FWD-V1"), (x2, "FWD-LONG200")):
            if x.get("void"): note.append(f"{n} marks the day as missing")
            if x.get("from"): note.append(f"{n} {'over' if s > V1_END else 'silent'}: {x['from']}")
        if K.num("crashto", d) == 0: note.append("no crash record")
        if any(K.ex("cb", mark(d, h)).get("odd") for h in COINS6) or any(K.ex("ny", d, h).get("odd") for h in ("15", "16")): note.append("an odd Bitcoin price was left out")
        if any(K.ex("cb", mark(d, h)).get("hole") for h in COINS6) or any(K.ex("ny", d, h).get("hole") for h in ("15", "16")): note.append("hours without a Coinbase price")
        for y in FUNDS:
            if K.ex("px", d, y).get("odd"): note.append(f"{y} moved over 40% without a split")
        def held(model):                                               # Bitcoin weight, gold weight and their swings now, in a MINT account
            L = [z for z in decs.get(model, []) if z[0] <= t0][-4:]; g = next((z for z in reversed(golds) if z[0] < s), None); return (sum(z[1] for z in L) / 4, (sum(z[2] for z in L) / len(L)) if L else .04, g[2] if g else 0., g[3] if g else .01)
        # ---- copies and mixes of the two running tests
        for b, r, x, m in (("Best MINT", r1, x1, V1["mint"]), ("MINT + 200-day", r2, x2, L2["new"])):
            e = eq[b]; eq[b] = e * (1 + r); c = e * x.get("cost", 0.); paid[b] += c; wb, _, wg, _ = held(m); row[b] = dict(mint=e * r, cost=c, xc=wb / 2, xg=wg / 2, at={"the exchange": .5, "gold fund": wg / 2, "T-bills": (1 - wg) / 2})
        for b, (src, w) in SHARE.items():
            a, q = two[b]; c = 0.; wb, vb, wg, vg = held(L2["new"] if b == "GROWTH" else V1["mint"])
            if new_month:
                move = w * (a + q) - a; c = abs(move) * (.5 * wb * (COIN_EX + .02 * vb) + .5 * wg * (GOLD + .02 * vg)); a += move - c; q -= move
            E = a + q; m = a * (r2 if b == "GROWTH" else r1); i = 0. if b == "GROWTH" else q * rb; k = E * crash if b == "GROWTH" else 0.; c0 = a * (x2 if b == "GROWTH" else x1).get("cost", 0.); a += m; q += i + k; two[b] = [a, q]; paid[b] += c + c0; f = a / (a + q)
            at = {"the exchange": f * .5 + ((1 - f) if b == "GROWTH" else 0.), "gold fund": f * wg / 2, "T-bills": f * (1 - wg) / 2 + (0. if b == "GROWTH" else 1 - f)}; row[b] = dict(mint=m - c, bills=i, crash=k, cost=c + c0, xc=f * wb / 2, xg=f * wg / 2, at=at); eq[b] = a + q
        # ---- own accounts
        for b, f in F.items():
            f.part = {}; f.cost = 0.; E0 = f.total(); f.E0 = E0
            for k in f.w:
                if k not in ("crash", "ex"): i = f.cash[k] * rb; f.cash[k] += i; f.book("bills", i)
            if "crash" in f.w: f.cash["crash"] += E0 * crash; f.book("crash", E0 * crash)
            if "ex" in f.w: k = E0 * crash * min(1., max(0., f.cash["ex"]) / (.10 * E0)); f.cash["ex"] += k; f.book("crash", k)
        for h, nx in zip(COINS6, ("06", "12", "18", None)):            # four marks: decide, trade, hold six hours
            p = K.num("cb", mark(d, h)); six[h].append(p); step6(ex, h, six[h]); w = sum(x.h for x in ex.values()) / 16; f = F["SPREAD"]; v = swing(six[h][-300:]); f.cpx = p
            if w != f.exw or ("ex" in f.resize and h == "00"): u = f.val("ex"); o = f.coins * p; c = abs(u * w - o) * (COIN_EX + .02 * v); f.coins = u * w / p; f.cash["ex"] = u - u * w - c; f.book("btc", -c); f.cost += c; f.exw = w; f.resize.discard("ex")
            q = K.num("cb", mark(d, nx)) if nx else K.num("cb", mark(d + ONE, "00")); f.book("btc", f.coins * (q - p)); f.cpx = q
        p15.append(K.num("ny", d, "15")); live = session(d); step15(fb, p15, K.num("ny", d, "16"), live and not half(d))      # on a half day the funds close before 15:00: no new size
        if live:
            res.session(d, K.num("px", d, "BTC=F"), K.num("ny", d, "16"), bill(K, d)); open_ = [y for y in FUNDS if K.num("px", d, y)]
            for y in FUNDS:
                if K.ex("px", d, y).get("late"): note.append(f"payout of {y} from {', '.join(K.ex('px', d, y)['late'])} booked late")
            if len(open_) < len(FUNDS): note.append("no close at the source for " + " ".join(y for y in FUNDS if y not in open_))
            g = next((z for z in reversed(golds) if z[0] <= s and z[1] < s), None); wg, vg = (g[2], g[3]) if g else (0., .01); vb = swing(p15[-300:])
            for b, f in F.items():
                for y in open_: z = K.ex("px", d, y); f.close(y, K.num("px", d, y), z.get("div", 0.), z.get("split", 1.))
                full = gmonth[b] != (d.year, d.month) and set(NEED[b]) <= set(open_)
                if full: gmonth[b] = (d.year, d.month)
                if "ex" in f.w: keep = f.cpx; f.cpx = K.num("cb", mark(d, "18"))
                account(f, vb, fb[30].h, sum(x.h for x in fb.values()) / 4, wg, vg, res.act, open_, full)
                if "ex" in f.w: f.cpx = keep
        for b, f in F.items():
            E = f.total(); paid[b] += f.cost; at = {}; coin = f.coins * f.cpx / E; gold = 0.
            for k in f.w:
                x = f.cash[k] + (f.coins * f.cpx if k == "ex" else 0.); n = "the exchange (not Coinbase)" if k == "ex" else COMPANY["IBIT"] if k == "crash" else "T-bills"; at[n] = at.get(n, 0.) + x / E
                for (y, t), n_ in f.sh[k].items(): z = n_ * f.last[y] / E; at[COMPANY[y]] = at.get(COMPANY[y], 0.) + z; coin += z * (1 if y in ("IBIT", "FBTC") else -1 if y == "BITI" else 0); gold += z * (y in ("GLDM", "PHYS"))
            row[b] = dict(**{p: f.part.get(p, 0.) for p in PARTS}, cost=f.cost, xc=coin, xg=gold, at=at); assert abs(E - f.E0 - sum(f.part.values())) < 1e-6, (d, b, E - f.E0, f.part); eq[b] = E
        for b in BOOKS:
            r = row[b]; top = max((x for x in r["at"].items() if x[0] != "T-bills"), key=lambda x: x[1]); gain = sum(r.get(p, 0.) for p in PARTS)
            yield dict(day=s, book=b, equity=f"{eq[b]:.6f}", **{"return": f"{gain / (eq[b] - gain):.10f}"}, **{p: f"{r.get(p, 0.):.6f}" for p in PARTS}, cost=f"{r['cost']:.6f}", cost_to_date=f"{paid[b]:.6f}", coin_share=f"{r['xc']:.5f}", gold_share=f"{r['xg']:.5f}", company=top[0], company_share=f"{top[1]:.5f}", at=json.dumps({k: round(v, 4) for k, v in sorted(r["at"].items()) if abs(v) > 5e-5}, separators=(",", ":")), tbill=f"{rb:.10f}", note="; ".join(note))
        d += ONE
def step6(ex, h, p):
    if len(p) <= 200: return
    low = p[-1] < math.fsum(p[-200:]) / 200; v = swing(p[-300:]) * 365 ** .5
    for l in LOOKS: ex[l, h].grow(p[-1]); ex[l, h].decide(p, low, v)
def step15(fb, p, fill, live):
    if len(p) <= 200: return
    low = p[-1] < math.fsum(p[-200:]) / 200; v = swing(p[-300:]) * 365 ** .5
    for l in LOOKS:
        fb[l].grow(fill)
        if live: fb[l].decide(p, low, v)


# ------------------------------------------------------------------ sources
class Late(Exception): pass
def git(*a, ok=True):
    r = subprocess.run(["git", "-C", H, *a], capture_output=True, text=True, timeout=300)
    if r.returncode and ok: raise Late(f"git {a[0]}: {r.stderr.strip()[-120:]}")
    return r.stdout
def tests(T):
    """decisions and days of one running test, after checking its frozen rules and its own chain"""
    ref = "refs/mix/" + T["branch"].split("-")[-1]; git("fetch", "-q", "--depth=1", "--filter=blob:none", "origin", f"+refs/heads/{T['branch']}:{ref}"); show = lambda f: git("show", f"{ref}:{T['dir']}/{f}"); c = json.loads(show("config.json")); z = c.pop("frozen")
    if c["rules_hash"] != T["rules"] or z != hashlib.sha256(json.dumps(c, sort_keys=True).encode()).hexdigest()[:16]: raise Halt(f"STOP: the rules of {T['branch']} were changed")
    out = []
    for n in ("decisions.csv", "daily.csv"):
        R = list(csv.DictReader(io.StringIO(show(n)))); prev = "0" * 16
        for i, r in enumerate(R, 2):
            if r["prev"] != prev or r["hash"] != hashlib.sha256(json.dumps([str(r[k]) for k in r if k != "hash"]).encode()).hexdigest()[:16] or (n[1] == "e" and r["rules_hash"] != T["rules"]): raise Halt(f"STOP: {T['branch']} {n} line {i} is altered")
            prev = r["hash"]
        out.append(R)
    return out
def own_cost(R, model, day):
    """costs that one model's decisions of a day booked, as a share of its account"""
    return sum(float(r["cost_actual"] or 0) * (.5 if r["book"] == "gold" else .125) for r in R if r["model"] == model and r["decision_utc"][:10] == day)
def from_logs(K, today, done=START - ONE):
    dec2, day2 = tests(L2); d1 = done + ONE
    try: dec1, day1 = tests(V1)
    except Late:                                                        # FWD-V1's branch can't be read: like silence, a week's wait, then the same rule in FWD-LONG200
        if (today - d1).days <= GIVEUP and str(d1) <= V1_END and not K.ex("v1", done).get("from"): raise
        dec1 = day1 = None
    for old, R in (("v1", day1), ("l2", day2)):
        if R is None: continue
        H_ = {r["day"]: r["hash"] for r in R}
        for (k, _), r in K.d.get(old, {}).items():
            h = json.loads(r["extra"]).get("hash")
            if h and H_.get(k) != h: raise Halt(f"STOP: the day {k} of {old} was changed after it was read")
    dec1, day1 = dec1 or [], day1 or []; void = lambda R, m, r: r["void"] or ("" if len({x["decision_utc"] for x in R if x["model"] == m and x["book"] != "gold" and x["decision_utc"][:10] == r["day"]}) == 4 else "1")      # a missed Bitcoin decision counts as a missing day, as in the test itself
    for T, R in ((V1, dec1), (L2, dec2)):
        for r in R:
            if done >= START and r["decision_utc"][:10] <= str(done): continue      # known only after its day was written: written rows never change
            if r["model"] == (T["mint"] if T is V1 else L2["new"]) and r["book"] != "gold": K.add("dec", f"{r['decision_utc'][:13]}", r["model"], float(r["held_weight"]), v=float(r["volatility"]))
            if T is L2 and r["model"] == L2["new"] and r["book"] == "gold": K.add("gold", r["decision_utc"][:10], "", float(r["held_weight"]), v=float(r["volatility"]), note=r["note"])
    A = {r["day"]: r for r in day1}; B = {r["day"]: r for r in day2}
    for s, r in B.items():
        if s < str(START): continue
        K.add("l2", s, "", float(r["candidate"]), hash=r["hash"], cost=own_cost(dec2, L2["new"], s), void=void(dec2, L2["new"], r))
        if s in A: K.add("v1", s, "", float(A[s]["candidate"]), hash=A[s]["hash"], cost=own_cost(dec1, V1["mint"], s), void=void(dec1, V1["mint"], A[s]))
        elif (today - D(s)).days > GIVEUP or s > V1_END or K.ex("v1", D(s) - ONE).get("from"): K.add("v1", s, "", float(r["champion"]), **{"from": "the same rule in FWD-LONG200"}, cost=own_cost(dec2, L2["mint"], s), void=void(dec2, L2["mint"], r))
def from_crash(K, today, done):
    """form C of the crash record, only whole blocks: an order counts with the share of $100 really tradable 5 seconds late, at .40 / .60% fees"""
    if not os.path.isdir(CRASHLOG): raise Halt("STOP: the folder of the crash record is not in this copy")
    R = [json.loads(l) for f in sorted(glob.glob(f"{CRASHLOG}/*.jsonl")) for l in open(f) if l.strip()]; end = max([i for i, r in enumerate(R) if r["type"] == "run"], default=-1); void = {n for r in R if r["type"] == "void" for n in r.get("lines", [])}; R = [r for r in R[:end + 1] if r["n"] not in void]
    for r in R:
        if len(r.get("hash", "")) == 64 and "form" in r and r["hash"] != hashlib.sha256(json.dumps({k: v for k, v in r.items() if k != "hash"}, sort_keys=True, separators=(",", ":")).encode()).hexdigest(): raise Halt(f"STOP: line {r['n']} of the crash record is altered")
    fill = {r["id"]: r for r in R if r["type"] == "fill"}; to = max([r["to_minute"] for r in R if r["type"] == "run" and r.get("ok")], default=0)
    for r in R:
        if r["type"] != "exit" or r["time"][:10] < str(START): continue
        t = fill.get(r["id"], {}).get("trades"); q = t["delay5"]["100"] if t else 0.; day = max(r["time"][:10], str(done + ONE)); K.add("crash", r["id"], "", q * r["weight"] * r["net_small_account"], day=day, sold=r["time"], research=round(q * r["weight"] * r["net_research"], 10), lowest=round(q * r["weight"] * r["net_lowest_tier"], 10))
    d = done + ONE
    while d < today:
        if to >= calendar.timegm((d + ONE).timetuple()) // 60: K.add("crashto", d, "", 1)
        elif not to or (today - d).days > GIVEUP or K.num("crashto", d - ONE) == 0: K.add("crashto", d, "", 0)      # not begun, or silent for a week: zero, said in the row
        d += ONE
def yahoo(y, a, b):
    """finished New York days a..b: {day: (close, payout, split)}"""
    e = lambda d: int(datetime(d.year, d.month, d.day, tzinfo=NY).timestamp()); u = f"https://query1.finance.yahoo.com/v8/finance/chart/{y.replace('=', '%3D')}?period1={e(a)}&period2={e(b + 2 * ONE)}&interval=1d&events=div,splits"
    try: r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read())["chart"]["result"][0]
    except urllib.error.HTTPError as x: raise Late(f"Yahoo answers {x.code}")
    except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException) as x: raise Late(f"Yahoo: {type(x).__name__}")
    n = lambda t: datetime.fromtimestamp(t, NY).date(); ev = r.get("events") or {}; dv = {}; sp = {}
    for x in (ev.get("dividends") or {}).values(): dv[n(x["date"])] = dv.get(n(x["date"]), 0.) + x["amount"]
    for x in (ev.get("splits") or {}).values(): sp[n(x["date"])] = x["numerator"] / x["denominator"]
    back = lambda d: math.prod(v for s, v in sp.items() if s > d)          # the source restates days before a split; here they get back the price and payout of their own day
    return {n(t): (c * back(n(t)), dv.get(n(t), 0.) * back(n(t)), sp.get(n(t), 1.)) for t, c in zip(r.get("timestamp") or [], r["indicators"]["quote"][0].get("close") or []) if c and a <= n(t) <= b}
def from_yahoo(K, today):
    said = []
    for y in SYMS:
        a = D(K.last("px", y)) + ONE if K.last("px", y) else START - timedelta(20) if y == "BTC=F" else START
        while a < today and not nyse(a): a += ONE
        if a >= today: continue
        try: X = yahoo(y, max(a - timedelta(20), START) if y != "BTC=F" else a, today - ONE)
        except Late as e:
            said.append(str(e))
            if y != "SHRIX": break                                      # refused or down: no further request in this run
            X = {}                                                      # the insurance fund, asked last, is in no judged account: after a week without it the others go on
        d = a
        while d < today:
            if nyse(d):
                if d in X:
                    c, div, sp = X[d]; old = next((v for v in (K.num("px", d - i * ONE, y) for i in range(1, 30)) if v), None); late = []
                    if y in FUNDS and old and not .6 < c * sp / old < 1.6 and (today - d).days <= 5: said.append(f"{y} on {d} moved over 40% and the source names no split: waits"); break
                    for q in sorted(X):                                     # payouts the source named only after their day was saved: booked now, once
                        if y in FUNDS and q < d and X[q][1] and K.has("px", q, y) and not K.ex("px", q, y).get("div") and not any(str(q) in K.ex("px", z, y).get("late", []) for z in X): late.append(str(q)); div += X[q][1] / math.prod(X[z][2] for z in X if q < z <= d)
                    K.add("px", d, y, float(c), **({"div": div} if div else {}), **({"split": sp} if sp != 1 else {}), **({"late": late} if late else {}), **({"odd": 1} if y in FUNDS and old and not .6 < c * sp / old < 1.6 else {}))
                elif any(z > d for z in X) and (today - d).days > 5 or y == "SHRIX" and (today - d).days > GIVEUP and K.num("px", d, "IBIT"): K.add("px", d, y, None)       # the source has later days but not this one: no close exists, nothing is traded in it
                else: break                                             # not there yet: later days wait too, so that the order stays
            d += ONE
        time.sleep(3)
    return said
def fred(a, b): return subprocess.run(["curl", "-sf", "-m", "60", "--retry", "2", f"https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd={a}&coed={b}"], capture_output=True, text=True).stdout       # FRED answers curl, not Python's own client
def from_fred(K, today):
    a = D(K.last("bill")) + ONE if K.last("bill") else START - timedelta(30)
    if a >= today: return
    o = fred(a, today)
    if "DTB3" not in o: raise Late("FRED does not answer")
    for r in list(csv.reader(io.StringIO(o)))[1:]:                      # asked for days it does not have yet, FRED sends its whole history: only new days count
        if r[0] >= str(a): K.add("bill", r[0], "", float(r[1]) if r[1] not in ("", ".") else None)
    for i in range(GIVEUP + 1, 15):                                     # a working day that the source leaves out for good
        d = today - i * ONE
        if d.weekday() < 5 and d >= START - ONE and not K.has("bill", d) and (K.last("bill") or "") > str(d): K.add("bill", d, "", None)
def candles(a, b):
    for i in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=3600&start={a:%Y-%m-%dT%H:%M:%SZ}&end={b:%Y-%m-%dT%H:%M:%SZ}", headers={"User-Agent": "python"}), timeout=40).read())
        except (OSError, ValueError, http.client.HTTPException) as e:
            if i == 3: raise Late(f"Coinbase: {type(e).__name__}")
            time.sleep(2 * i + 1)
def from_coinbase(K, now):
    last = K.last("cb"); a = utc(last) if last else datetime(START.year, START.month, START.day, tzinfo=UTC) - timedelta(WARM); a = (min(a, now - timedelta(days=2)) - timedelta(hours=12)).replace(minute=0, second=0, microsecond=0)
    for t in (datetime(START.year, START.month, START.day, tzinfo=UTC) + timedelta(hours=i) for i in range((now.date() - START).days * 24 + 24)):      # a mark that is still missing although later ones are saved: Coinbase had no trade for over 6 hours. It is asked for again
        if not last or t >= utc(last): break
        n = t.astimezone(NY)
        if t.hour % 6 == 0 and not K.has("cb", t.strftime("%Y-%m-%dT%H")) or n.hour in (15, 16) and not K.has("ny", n.date(), str(n.hour)): a = min(a, t - timedelta(hours=60)); break
    while a < now:
        b = min(a + timedelta(hours=299), now)
        r = candles(a, b)
        C = {t + 3600: float(c) for t, l, h, o, c, v in r if c and 0 < float(c) < math.inf}; odd = {t for t in C if t - 3600 in C and t + 3600 in C and min(abs(C[t] / C[t + z] - 1) for z in (-3600, 3600)) > .25}      # a single hour over 25% away from both its neighbours is no price: the trade before it, said in the row
        for t in odd: C[t] = C[t - 3600]
        e = a; top = datetime.fromtimestamp(max(C, default=0), UTC)
        while e <= min(b, now, top):                                       # price of the last trade before each mark; an hour without any trade has no candle, then the trade before it (at most 6 hours old)
            c = next((C[q] for q in range(int(e.timestamp()), int(e.timestamp()) - 7 * 3600, -3600) if q in C), None); n = e.astimezone(NY); late = e - a >= timedelta(hours=7)
            hole = c is None and now - e > timedelta(days=3)               # 3 days on, a longer silence keeps the trade before it (at most 48 hours old), said in the row
            if hole: c = next((C[q] for q in range(int(e.timestamp()), int(e.timestamp()) - 49 * 3600, -3600) if q in C), None)
            x = {"odd": 1} if e.timestamp() in odd else {"hole": 1} if hole else {}
            if c is not None and (int(e.timestamp()) in C or late):
                if e.hour % 6 == 0: K.add("cb", e.strftime("%Y-%m-%dT%H"), "", float(c), **x)
                if n.hour in (15, 16): K.add("ny", n.date(), str(n.hour), float(c), **x)
            e += timedelta(hours=1)
        a = b; time.sleep(.2)
def frozen(): return {f: hashlib.sha256(open(f"{H}/{f}", "rb").read()).hexdigest() for f in ("RULES.md", "mix.py")}
def guard():
    f = f"{LOG}/frozen.json"
    if not os.path.exists(f): raise Halt("STOP: not frozen yet")
    if json.load(open(f)) != frozen(): raise Halt("STOP: the rules or the program were changed after they were frozen")


# ------------------------------------------------------------------ commands
def same(old, new): return all(old[c] == new[c] if c in ("day", "book", "company", "at", "note") else abs(float(old[c]) - float(new[c])) < 2e-5 for c in OUT if c not in ("prev", "hash"))
def run():
    guard(); now = clock(); today = now.date()
    if today <= START: return print("not started: the first day is", START)
    I = read("inputs", IN); O = read("daily", OUT); K = Known(I); done = D(O[-1]["day"]) if O else START - ONE; said = []
    if len(O) % len(BOOKS): raise Halt("STOP: daily.csv ends inside a day; put back the last committed file")
    for f in (lambda: from_logs(K, today, done), lambda: from_crash(K, today, done), lambda: from_fred(K, today), lambda: from_coinbase(K, now), lambda: said.extend(from_yahoo(K, today))):
        try: f()
        except (Late, subprocess.TimeoutExpired) as e: said.append(str(e))
    append("inputs", IN, I, K.new); R = list(walk(K, stop=today - ONE))
    for a, b in zip(O, R):
        if not same(a, b): raise Halt(f"STOP: {a['book']} on {a['day']} comes out differently from the saved inputs")
    if len(R) < len(O): raise Halt("STOP: saved inputs no longer reach the written days")
    append("daily", OUT, O, R[len(O):]); end = D(R[-1]["day"]) if R else START - ONE; M = missing(K, end + ONE) if end + ONE < today else []
    print(f"{(len(R) - len(O)) // len(BOOKS)} days added, record ends {end}" + (f"; {end + ONE} waits for {', '.join(M)}" if M else "") + (f"; {'; '.join(said)}" if said else ""))
    if (today - end).days > 4: print("LATE: the record is more than three days behind")
    told = {(b, m) for b, w, m in marks(R[:len(O)])}
    for b, w, m in marks(R):
        if (b, m) not in told: print(f"{m}: {b} stands or stood {100 * w:.1f}% under its best")
def counted(r):
    """a remark that counts toward the 5%: not the same rule read from FWD-LONG200, not a silent crash record (booked as zero, never in favour of CORE or GROWTH), not the insurance fund, which no judged account holds"""
    return any(x and not x.endswith("the same rule in FWD-LONG200") and x not in ("no crash record", "no close at the source for SHRIX") and not x.startswith(("payout of SHRIX ", "SHRIX moved over 40%")) for x in r["note"].split("; "))
def marks(R):
    for b, (a, z) in STOP.items():
        pk = MONEY; w = 0.
        for r in R:
            if r["book"] == b: e = float(r["equity"]); pk = max(pk, e); w = max(w, 1 - e / pk)
        if w >= a: yield b, w, "STOP MARK" if w >= z else "REVIEW MARK"
def verify():
    guard(); K = Known(read("inputs", IN)); O = read("daily", OUT); R = list(walk(K, stop=D(O[-1]["day"]) if O else START - ONE)); bad = [a["day"] for a, b in zip(O, R) if not same(a, b)]
    if bad or len(R) < len(O): raise Halt(f"STOP: rows differ from {bad[:1]}")
    print(f"{len(K.rows)} inputs and {len(O)} rows checked, all right")
def report(O=None):
    O = O or read("daily", OUT); T = [r for r in O if r["book"] == "Best MINT"]
    if not O: return print("no day yet")
    print(f"{T[0]['day']} to {T[-1]['day']}, {len(T)} days. Paper money, $10,000 each. No verdict before 12 months.\n{'account':26s}{'dollars':>10s}{'worst fall':>12s}{'costs':>8s}{'swing/yr':>10s}  largest share at one company, now and most       over 25/10/5% now")
    for b in BOOKS:
        R = [r for r in O if r["book"] == b]; pk = MONEY; w = 0.
        for r in R: e = float(r["equity"]); pk = max(pk, e); w = max(w, 1 - e / pk)
        x = [float(r["return"]) - float(r["tbill"]) for r in R]; top = max(R, key=lambda r: float(r["company_share"])); at = {k: v for k, v in json.loads(R[-1]["at"]).items() if k != "T-bills"}
        print(f"{b:26s}{float(R[-1]['equity']):10.2f}{100 * w:11.2f}%{float(R[-1]['cost_to_date']):8.2f}{100 * statistics.pstdev(x) * 365 ** .5:9.1f}%  {R[-1]['company']} {100 * float(R[-1]['company_share']):.0f}%, most {100 * float(top['company_share']):.0f}%".ljust(118) + " / ".join(str(sum(v > l for v in at.values())) for l in LIMITS))
    n = sum(map(counted, T)); print(f"days with a remark: {sum(bool(r['note']) for r in T)}, of these counted: {n}" + (" - over 5%: the test does not count" if n > max(3, .05 * len(T)) else ""))
def tail(t, n):
    """one-sided p of Student's t with n degrees of freedom"""
    c = math.exp(math.lgamma((n + 1) / 2) - math.lgamma(n / 2)) / math.sqrt(n * math.pi); f = lambda x: c * (1 + x * x / n) ** (-(n + 1) / 2); a, m = abs(t), 4000; s = a / m * (f(0) + f(a) + sum((4 if i % 2 else 2) * f(i * a / m) for i in range(1, m))) / 3; return .5 - s if t > 0 else .5 + s
def judge(O, n=None):
    X = {}
    for r in O: X.setdefault(r["book"], []).append((r["day"], float(r["return"]), float(r["tbill"])))
    res = {}
    for b in SCALE:
        M = {}
        for (d, m, t), (_, c, _) in zip(X["Best MINT"], X[b]): k = SCALE[b]; M[d[:7]] = M.get(d[:7], 0.) + c - k * m - (1 - k) * t
        v = [M[k] for k in sorted(M)][:n]; se = statistics.stdev(v) / len(v) ** .5; p = tail(statistics.mean(v) / se, len(v) - 1); res[b] = dict(months=len(v), gain=1200 * statistics.mean(v), se=1200 * se, p=p)
    return res
def look():
    O = read("daily", OUT); d = D(O[-1]["day"]) if O else START; n = (d.year - START.year) * 12 + d.month - START.month + ((d + ONE).day == 1)
    if n < LOOK[0]: raise Halt(f"{n} months are complete; looks are allowed after 12, 24 and 36")
    verify(); m = max(x for x in LOOK if x <= n); T = [r for r in O if r["book"] == "Best MINT" and (int(r["day"][:4]) - START.year) * 12 + int(r["day"][5:7]) - START.month < m]; bad = sum(map(counted, T))
    if bad > max(3, .05 * len(T)): return print(f"NO VERDICT: {bad} of {len(T)} days carry a remark that counts, more than 5%")
    for b, r in judge(O, m).items(): print(f"{b} less Best MINT held at {SCALE[b]:.3f} with T-bills, first {m} months: {r['gain']:+.2f} points a year (error {r['se']:.2f}), p {r['p']:.4f}: " + ("for information only" if b not in JUDGED else "PASS" if r["p"] < PASS else "WORSE: stop" if 1 - r["p"] < PASS else "NOT PROVEN, end" if m == LOOK[-1] else "not proven, go on"))
def check():
    now = clock(); today = now.date(); a = today - timedelta(7); bad = 0
    def t(n, f):
        nonlocal bad
        try: print(f"{n}: {f()}")
        except (Late, Halt, OSError, ValueError, KeyError) as e: bad += 1; print(f"{n}: PROBLEM {e}")
    for n, T in (("FWD-V1", V1), ("FWD-LONG200", L2)): t(n, lambda: (lambda x: f"rules and chain right, {len(x[0])} decisions to {x[0][-1]['decision_utc']}, days to {x[1][-1]['day']}")(tests(T)))
    t("crash record", lambda: f"{len(glob.glob(CRASHLOG + '/*.jsonl'))} files" ); K = Known(); global START; keep = START; START = today - timedelta(3); t("T-bills, FRED", lambda: from_fred(K, today) or f"to {K.last('bill')}"); K2 = Known([dict(kind="cb", key=str(a) + "T00", sym="", value="1", extra="")]); t("Bitcoin, Coinbase", lambda: from_coinbase(K2, now) or f"to {K2.last('cb')}"); START = keep
    for y in SYMS: t(y, lambda: f"closes to {max(yahoo(y, a, today - ONE))}"); time.sleep(3)
    print("all sources answer" if not bad else f"{bad} problems"); return 1 if bad else 0
def freeze():
    if os.path.exists(f"{LOG}/frozen.json"): raise Halt("already frozen")
    os.makedirs(LOG, exist_ok=True); json.dump(frozen(), open(f"{LOG}/frozen.json", "w"), indent=1); print(open(f"{LOG}/frozen.json").read())
if __name__ == "__main__":
    C = dict(run=run, report=report, look=look, verify=verify, check=check, freeze=freeze)
    if len(sys.argv) != 2 or sys.argv[1] not in C: raise SystemExit(__doc__)
    try: sys.exit(C[sys.argv[1]]())
    except Exception as e: sys.exit(f"STOP: the program broke off, {type(e).__name__}: {e}")
