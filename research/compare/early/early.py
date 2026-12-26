#!/usr/bin/env python3
"""Two additions beside the frozen paper tests. Rules in RULES.md. Paper only: public prices and other tests' logs in, rows out.
  early      all five accounts from 26 December 2026, 18:00 UTC, to 1 January 2027, 00:00 UTC, before the official start
  official   the Bitcoin-only and gold-only accounts of the five from 1 January 2027 on
Both hold, for every one of the five, a $10,000 account in Bitcoin alone and one in gold alone. The early one also holds the five combined accounts.

  early.py run early|official      write down what is new
  early.py verify early|official   the frozen rules, all chains, and every row worked out again
  early.py freeze                  once, before the first moment
The ledgers are those of ../forward (compare.py, refined.py, mix.py), unchanged. This file only gives them another start, another end and another share of the money.
show.py turns the records into figures for the pages."""
import fcntl, hashlib, json, math, os, shutil, sys
from datetime import date, datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{HERE}/..", f"{HERE}/../forward"]
import compare as C  # noqa: E402

F, X, UTC, ONE = C.F, C.X, timezone.utc, timedelta(days=1)
EARLY = datetime(2026, 12, 26, 18, tzinfo=UTC)
OFFICIAL = datetime(2027, 1, 1, tzinfo=UTC)
MONEY, VIEWS = 10000., ("combined", "bitcoin", "gold")
MINT, BEST = "refined MINT", "Best MINT"
LEDGERS = (MINT, C.GROWTH, C.FULL, C.CORE)
FROZEN = ("RULES.md", "early.py")
DOUBLE = 2.                                       # the Bitcoin half and the gold half of a trend account, each grown to the whole $10,000


class Period:
    def __init__(self, name):
        self.name, self.early = name, name == "early"
        self.t0, self.t1 = (EARLY, OFFICIAL) if self.early else (OFFICIAL, None)
        self.log = f"{HERE}/log/{name}"
        self.views = VIEWS if self.early else VIEWS[1:]

    def set_up(self):
        """The frozen programs work with the early start and their own folder; for the official period nothing in them is changed."""
        if self.early:
            C.START = F.START = X.START = self.t0.date()
            C.LOG = F.LOG = X.LOG = self.log


# ------------------------------------------------------------------ the ledgers
class View(C.Trend):
    """FWD-COMPARE's trend ledger. Hours before the start and after `until` do not count. bitcoin: the Bitcoin half at twice its size, no gold. gold: the gold half at twice its size, no coins and no contract."""

    def __init__(self, name, view, skip=0, until=math.inf):
        if view == "combined":
            super().__init__(MONEY, C.SIZE.get(name, 1.), C.CRASH if name != MINT else 0., name != MINT)
        else:
            super().__init__(MONEY, DOUBLE, 0., name != MINT)
        if view == "gold":
            self.p.update(coins=0., at_ex=0., ex_low=0.)
        self.skip, self.until, self.now = skip, until, 0

    def bitcoin(self, *a, **k):
        if self.now < self.until:
            super().bitcoin(*a, **k)

    def check(self, *a):
        if self.skip <= self.now < self.until:
            super().check(*a)

    def crash_dollars(self, *a):
        if self.now < self.until:
            super().crash_dollars(*a)

    def hour(self, *a):
        if self.skip <= self.now < self.until:
            super().hour(*a)


def first_day(r, h):
    """The day of the start: before hour h the price stands still at the price of the start, and the size is the one decided at the start."""
    if not h:
        return r
    hold = lambda L: [L[h]] * h + L[h:]  # noqa: E731
    k = h // 6
    m = r["contract"][h]
    return r | dict(price=hold(r["price"]), contract=hold(r["contract"]), high=[m] * h + r["high"][h:], low=[m] * h + r["low"][h:], size=[r["size"][k]] * k + r["size"][k:], vol=[r["vol"][k]] * k + r["vol"][k:], gap=[r["gap"][k]] * k + r["gap"][k:])


def only(r, view):
    """The day as one half sees it."""
    if view == "bitcoin":
        r = r | dict(gold=[[s, c, 0.] for s, c, _ in r["gold"]], crash=0.)
        return r | dict(gold_before=[*r["gold_before"][:2], 0.]) if "gold_before" in r else r
    return r | dict(size=[0.] * 4, gap=[None] * 4, crash=0.) if view == "gold" else r


def trend_rows(per, name, view, days, until=math.inf):
    h = per.t0.hour
    days = [only(first_day(r, h) if i == 0 else r, view) for i, r in enumerate(days)]
    for row, trades in PLAIN_TREND(name, days, View(name, view, h, until)):
        row["account"] = name if view == "combined" else f"{name} | {view}"
        t0 = C.stamp(per.t0)
        yield row, [t | dict(t=max(t["t"], t0)) for t in trades]


class Half(C.Core):
    """CORE's trend pool alone, with all $10,000 in its Bitcoin fund or in its gold fund."""

    def __init__(self):
        X.Fund.__init__(self, dict(trend=1.), True)
        self.start()


def first_bill(per, days):
    """Interest of the first, shorter day only for its own hours."""
    part = (24 - per.t0.hour) / 24
    return [r | dict(bill=max(r["bill"] - C.BILL_FEE, 0.) * part + C.BILL_FEE) if i == 0 else r for i, r in enumerate(days)]


def core_rows(per, days, view):
    """As compare.core_walk: same decisions, whole shares, costs and rest zone; the zone of 2 points of the pool is 4 points of one half."""
    if not days:
        return
    warm, y, tag = days[0]["warm"], *(("IBIT", "btc") if view == "bitcoin" else ("GLDM", "gold"))
    states = {z["day"]: z for z in C.core_signal([(d, a) for d, a, _ in warm["ny"]] + [(r["day"], r["ny15"]) for r in days], [(d, b) for d, _, b in warm["ny"]] + [(r["day"], r["ny16"]) for r in days])}
    f, last, was, mark = Half(), MONEY, 0., None
    for r in first_bill(per, days):
        d, z, before, n0 = date.fromisoformat(r["day"]), states[r["day"]], dict(f.part), len(f.trades)
        rb = max(r["bill"] - C.BILL_FEE, 0.) / 365
        f.part, f.cost, E0 = {}, 0., f.total()
        f.at = C.stamp(datetime(d.year, d.month, d.day, 13 if X.half(d) else 16, tzinfo=X.NY).astimezone(UTC))
        i = f.cash["trend"] * rb
        f.cash["trend"] += i
        f.book("interest", i)
        note = [n for n in r["notes"] if n != "no crash record"]
        if X.nyse(d):
            if r["px"].get(y):
                px, div, sp = r["px"][y]
                f.split(y, sp)
                f.close(y, px, div, sp)
                V, w = f.val("trend"), z["held"] if view == "bitcoin" else r["gold"][0]
                if w != was or abs(w * V - f.sh["trend"].get((y, tag), 0.) * px) > DOUBLE * C.ZONE * V:
                    f.trade("trend", y, tag, w * V, C.CORE_BTC + .02 * z["vol"] if view == "bitcoin" else C.CORE_GOLD, "decision" if w != was else "back to its share")
                was = w
            else:
                note.append(f"no close at the source for {y}")
            mark = r["ny16"]
        E, P = f.total(), f.part
        f.part = {k: before[k] + v for k, v in dict(bitcoin=P.get("btc", 0.), gold=P.get("gold", 0.), other=P.get("interest", 0.)).items()}
        f.sum["cost"] += f.cost
        f.sum["interest"] += i
        held = f.sh["trend"].get((y, tag), 0.) * f.last.get(y, 0.)
        unreal = sum(n * (f.last[k[0]] - a) for k, (n, a) in f.held.items() if isinstance(k, tuple) and n)
        places = dict(coins_in_funds=held if tag == "btc" else 0., short_fund=0., gold=held if tag == "gold" else 0., cash=f.cash["trend"], crash_dollars=0.)
        m = mark or r["ny16"]
        extra = dict(btc_units=f"{places['coins_in_funds'] / m:.10f}", btc_mark=C.f6(m), gold_units=f"{f.sh['trend'].get(('GLDM', 'gold'), 0.):.10f}", gold_mark=C.f6(f.last.get("GLDM", 0.)), places=json.dumps({k: round(v, 4) for k, v in places.items()}, separators=(",", ":")),
                     free_cash=f"{f.cash['trend'] / E:.5f}", lowest_cover="", closed_by_exchange="0", one_exchange_loss="0.00", orders=str(len(f.trades) - n0))
        yield C.row(r["day"], f"{C.CORE} | {view}", E, last, r["best_mint"], rb, before, f.part, f.sum, unreal, extra, note), f.trades[n0:]
        last = E


PLAIN_TREND, PLAIN_CORE = C.trend_walk, C.core_walk


# ------------------------------------------------------------------ Best MINT from its own log, day by day, in parts
def gold_weight(G, days, j):
    """As in FWD-V1: the newest decision on close j-2 or earlier, taken by the day of close j-1."""
    w = 0.
    for d in G if j >= 2 else ():
        if d["session"] <= days[j - 2] and d["t"][:10] <= days[j - 1]:
            w = d["after"]
    return w


def best_parts(D, row, cash, booked, closes, bars, since):
    """The arithmetic of FWD-V1's own day (live.py, result), from `since` on. Parts of a $1 Bitcoin half and of a $1 gold half."""
    day = row["day"]
    d0 = datetime.fromisoformat(day).replace(tzinfo=UTC)
    marks = [C.stamp(d0 + timedelta(hours=6 * i)) for i in range(5)]
    fund = float(row["note"].split("funding ")[1].split(" bp")[0]) / 1e4 if "funding " in row["note"] else 0.
    o = dict(move=0., carry=0., btc_cost=0., gold=0., gold_cost=0., interest=0.)
    for h in ("00", "06", "12", "18"):
        q = [d for d in D if d["book"] == f"btc {h}" and d["t"] < marks[4]]
        for s, e in zip(marks, marks[1:]):
            if s >= since and e in bars:
                x = next((d for d in reversed(q) if d["t"] <= s), None)
                w = x["after"] if x else 0.
                o["move"] += .25 * w * (bars[e] - bars[s]) / x["price"] if x else 0.
                o["carry"] += .25 * (-(w - .75) * fund - .01 / 365) / 4
        o["btc_cost"] += .25 * sum(d["cost"] for d in q if d["t"] >= max(marks[0], since))
    G, days = [d for d in D if d["asset"] == "gold"], sorted(closes)
    for j in range(1, len(days)):
        if booked < days[j] <= day:
            o["gold"] += gold_weight(G, days, j) * (closes[days[j]] / closes[days[j - 1]] - 1)
    o["gold_cost"] = sum(d["cost"] for d in G if d["t"][:10] == day and d["t"] >= since)
    g = next((d for d in reversed(G) if d["t"] < marks[4]), None)
    o["interest"] = (1 - (g["after"] if g else 0.)) * cash * sum(max(marks[0], since) <= m for m in marks[:4]) / 4
    return o


# ------------------------------------------------------------------ the early period: what FWD-REFINED and FWD-MIX would have saved, read with their own programs
def early_refined(per, now):
    """One line a day by refined.gather, saved in log/early/inputs.jsonl."""
    old, today = F.read_inputs(), now.date()
    d, loaded, said = per.t0.date() + len(old) * ONE, {}, None

    def tests(n):
        if n not in loaded:
            loaded[n] = F.paper_test({"FWD-V1": F.V1, "FWD-LONG200": F.L2}[n])
        return loaded[n]
    try:
        for r in old:
            if tests(r["source"])["days"].get(r["day"], {}).get("hash") != r["source_hash"]:
                raise C.Halt(f"STOP: Best MINT's day {r['day']} was changed after it was read")
        if d < min(today, per.t1.date()):
            px = {y: F.yahoo(y) for y in F.FUNDS}
            bills = F.yahoo("%5EIRX")
            while d < min(today, per.t1.date()):
                F.add_input(old, F.gather(d, old, tests, px, bills, today))
                d += ONE
    except C.Late as e:
        said = str(e)
    return {r["day"]: r for r in old}, said


def early_mix(per, now):
    """FWD-MIX's collectors, saved in log/early/inputs.csv. The crash record is read from its branch."""
    rows = X.read("inputs", X.IN)
    K, today, said = X.Known(rows), min(now.date(), per.t1.date()), []
    ref, folder = "refs/early/crash", f"{per.log}/.crash"
    F.git("fetch", "-q", "--depth=1", "--filter=blob:none", "origin", f"+refs/heads/{C.MIX['branch']}:{ref}")
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    where = "research/grand3/record_job/log/crash"
    for f in F.git("ls-tree", "-r", "--name-only", "--full-tree", ref, where + "/").split():
        with open(f"{folder}/{os.path.basename(f)}", "w") as x:
            x.write(F.git("show", f"{ref}:{f}"))
    X.CRASHLOG = folder
    before = per.t0.date() - ONE
    for f in (lambda: X.from_logs(K, today, before), lambda: X.from_crash(K, today, before), lambda: X.from_fred(K, today), lambda: X.from_coinbase(K, now), lambda: said.extend(X.from_yahoo(K, today))):
        try:
            f()
        except X.Late as e:
            said.append(str(e))
    d = per.t0.date() - ONE
    while d < today:                                                          # a holiday has no T-bill rate: the one before it counts, once that one is known
        o = d - ONE
        while o.weekday() > 4:
            o -= ONE
        if d.weekday() < 5 and not X.nyse(d) and K.has("bill", o):
            K.add("bill", d, "", None)
        d += ONE
    new = [r for r in K.new if not (r["kind"] == "crash" and C.when(json.loads(r["extra"])["sold"]) < per.t0)]
    X.append("inputs", X.IN, rows, new)
    shutil.rmtree(folder, ignore_errors=True)
    return X.Known(X.read("inputs", X.IN)), said


def collect_early(per, now):
    """Runs FWD-COMPARE's own program on the early days, in the early folder."""
    ref, a = early_refined(per, now)
    K, b = early_mix(per, now)
    end = per.t1.date()
    C.refined_days, C.mix_inputs, C.guard, C.trend_walk, C.core_walk = lambda: ref, lambda: K, guard, *walks(per)
    plain_test, plain_days, gt, gc = F.paper_test, C.core_days, C.gather_trend, C.gather_core

    def paper_test(T):
        z = plain_test(T)
        return z | dict(decisions=[r for r in z["decisions"] if r["decision_utc"] < C.stamp(per.t1)])

    def stop(f):
        def g(d, *x):
            if d >= end:
                raise C.Late("the early period is complete")
            return f(d, *x)
        return g
    F.paper_test = paper_test
    C.core_days = lambda K, log, now: [z for z in plain_days(K, log, now) if z[0] < str(end)]
    C.gather_trend, C.gather_core = stop(gt), stop(gc)
    try:
        C.run()
    finally:
        F.paper_test, C.core_days, C.gather_trend, C.gather_core = plain_test, plain_days, gt, gc
    return ref, [x for x in (a, *b) if x]


def walks(per):
    return (lambda name, days, acc=None: trend_rows(per, name, "combined", days)), (lambda days, whole=True, states=None: PLAIN_CORE(first_bill(per, days), whole, states))


# ------------------------------------------------------------------ rows and trades of the extra accounts, chained like FWD-COMPARE's
def mint_days(per, ref):
    return [r | dict(crash=0.) for d, r in sorted(ref.items()) if d >= str(per.t0.date())]


def extra(per, ref, trend, core):
    R, T = [], []
    for name in LEDGERS:
        for view in per.views:
            if view == "combined" and name != MINT:                           # written by compare.py
                continue
            days = core if name == C.CORE else mint_days(per, ref) if name == MINT else C.as_days(trend, name)
            for a, b in core_rows(per, days, view) if name == C.CORE else trend_rows(per, name, view, days) if days else ():
                R.append(a)
                T += [t | dict(account=a["account"], day=a["day"]) for t in b]
    order = list(dict.fromkeys(r["account"] for r in R))
    names = [n if v == "combined" else f"{n} | {v}" for n in LEDGERS for v in VIEWS]
    assert set(order) <= set(names)
    return {n: ([r for r in R if r["account"] == n], [t for t in T if t["account"] == n]) for n in names if n in order}


def flat(L):
    return [dict(n=i, account=t["account"], t=t["t"], asset=t["asset"], leg=t["leg"], cause=t["cause"], book=t["book"], side=t["side"], units=f"{t['units']:.10f}", price=C.f6(t["price"]), price_kind=t["price_kind"], value=C.f6(t["value"]), cost=C.f6(t["cost"]),
                 realised=C.f6(t["realised"]) if "realised" in t else "") for i, t in enumerate(L, 1)]


SHORT = {MINT: "mint", C.GROWTH: "growth", C.FULL: "full", C.CORE: "core"}


def files(name):
    n, _, v = name.partition(" | ")
    return f"{SHORT[n]}_{v or 'combined'}"


def settle(per, made, write):
    keep, C.LOG = C.LOG, per.log
    try:
        for name, (rows, trades) in made.items():
            for kind, cols, new in (("daily", C.DAILY, rows), ("trades", C.TRADES, flat(trades))):
                f = f"{files(name)}_{kind}"
                old = C.read_csv(f, cols)
                if len(old) > len(new) or not all(C.same(a, b) for a, b in zip(old, new)):
                    raise C.Halt(f"STOP: {f}.csv does not follow from the saved inputs")
                if write:
                    if kind == "daily":
                        for r in new[len(old):]:
                            if r["closed_by_exchange"] != "0":
                                print(f"TELL: on {r['day']} an exchange would have closed the bet against Bitcoin of {name}")
                    C.add_csv(f, cols, old, new[len(old):])
                elif len(old) != len(new):
                    raise C.Halt(f"STOP: {f}.csv lacks rows")
    finally:
        C.LOG = keep


# ------------------------------------------------------------------ commands
def rules():
    return {n: hashlib.sha256(open(f"{HERE}/{n}", "rb").read()).hexdigest() for n in FROZEN} | {f"../forward/{n}": hashlib.sha256(open(f"{C.HERE}/{n}", "rb").read()).hexdigest() for n in ("compare.py", "refined.py", "mix.py")}


def guard():
    f = f"{HERE}/log/frozen.json"
    if not os.path.exists(f):
        raise C.Halt("STOP: not frozen yet")
    if json.load(open(f))["files"] != rules():
        raise C.Halt("STOP: the rules or the program were changed")


def freeze():
    if datetime.now(UTC) >= EARLY or os.path.exists(f"{HERE}/log/early/decisions.csv"):
        raise C.Halt("STOP: too late to freeze")
    os.makedirs(f"{HERE}/log", exist_ok=True)
    with open(f"{HERE}/log/frozen.json", "w") as f:
        json.dump(dict(frozen=C.stamp(datetime.now(UTC)), files=rules()), f, indent=1)
    print("frozen")


def saved_inputs(per):
    trend, core, log = C.read_days("trend_inputs"), C.read_days("core_inputs"), C.read_csv("decisions", C.DEC)
    return trend, core, log


def run(per):
    guard()
    now = C.utcnow()
    if now < per.t0:
        print(f"NOTHING TO DO before {C.stamp(per.t0)}")
        return
    os.makedirs(per.log, exist_ok=True)
    lock = open(f"{HERE}/log/.lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX)
    said, days = [], (per.t1 - per.t0).days + 1 if per.t1 else None
    full = per.early and len(C.read_days("trend_inputs")) == days and len(C.read_days("core_inputs")) == days
    if full:
        ref = {r["day"]: r for r in F.read_inputs()}
        C.trend_walk, C.core_walk = walks(per)
        C.settle(C.read_days("trend_inputs"), C.read_days("core_inputs"), True)      # a run that was cut off at the very end is completed
    elif per.early:
        ref, said = collect_early(per, now)
    else:
        ref = C.refined_days()
    trend, core, log = saved_inputs(per)
    settle(per, extra(per, ref, trend, core), True)
    print(f"{per.name}: refined MINT {len(mint_days(per, ref))} days, trend accounts {len(trend)}, CORE {len(core)}" + "".join(f"\nwaits: {x}" for x in said))


def verify(per):
    guard()
    trend, core, log = saved_inputs(per)
    ref = {r["day"]: r for r in F.read_inputs()} if per.early else C.refined_days()
    if per.early:
        C.trend_walk, C.core_walk = walks(per)
        C.settle(trend, core, False)
        C.agree(core, log)
    settle(per, extra(per, ref, trend, core), False)
    print(f"{per.name}: records and rules unchanged, {len(trend)} and {len(core)} days")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["freeze"]:
        freeze()
    elif len(a) == 2 and a[0] in ("run", "verify") and a[1] in ("early", "official"):
        per = Period(a[1])
        per.set_up()
        try:
            dict(run=run, verify=verify)[a[0]](per)
        except (C.Late, X.Late) as e:
            print(f"waits: {e}")
        except Exception as e:
            raise SystemExit(f"STOP: the early program broke off, {type(e).__name__}: {e}") from e
    else:
        raise SystemExit(__doc__)
