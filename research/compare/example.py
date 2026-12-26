"""A made-up world for building and testing pages, and for testing feed.py: python3 -B feed.py example. Nothing in it is a result.
Best MINT's days are worked out by the running test's own unchanged program (FWD-V1's live.py), so feed.py's split into parts is tested against it."""
import contextlib, datetime as dt, importlib.util, io, os, random, subprocess, sys, tempfile
from datetime import timedelta
import feed as B
sys.path.insert(0, f"{B.HERE}/forward")
import test_compare as W  # noqa: E402
C, F, UTC, ONE, H = B.C, B.F, B.UTC, B.ONE, W.H


def live_py(ref="claude/project-thread-1hg7pr"):
    d = tempfile.mkdtemp()
    try:
        F.git("rev-parse", "-q", "--verify", "refs/compare/v1")
    except F.Late:
        F.git("fetch", "-q", "--depth=1", "origin", f"+refs/heads/{ref}:refs/compare/v1")
    os.makedirs(f"{d}/v14")
    for f in ("tracker.py", "v14/live.py"):
        open(f"{d}/{f}", "w").write(F.git("show", f"refs/compare/v1:research/ideal/forward/{f}"))
    s = importlib.util.spec_from_file_location("live_v1", f"{d}/v14/live.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


class Demo(W.World):
    def _row(self, *a):
        r = super()._row(*a)
        old = next((x for x in reversed(self.v1) if x["book"] == r["book"]), None)
        w = float(r["held_weight"])
        d = w - (float(old["held_weight"]) if old else 0.)
        gold = r["book"] == "gold"
        q = "" if gold or not d else repr(round(float(r["price"]) * (1.0003 if d > 0 else .9997), 2))
        cost = abs(d) * .0036 if gold else abs(d) * .0005 + d * (float(q) / float(r["price"]) - 1) if d else 0.
        r |= dict(model="version 1", logged_utc=r["decision_utc"].replace(":00:00Z", ":04:50+00:00"), cost_actual=repr(cost), cost_modelled=repr(cost), quote=q, inputs_hash="made-up", action="none" if not d else "buy" if d > 0 else "sell")
        self.v1.append(r)
        return dict(r, model="200-day rule")

    def __init__(self, *a, **k):
        self.v1 = []
        super().__init__(*a, **k)
        L, g = live_py(), random.Random(5)
        self.bars = {self.t0 + i * 6 * H: self.p[6 * i] for i in range(len(self.p) // 6 + 1)}
        closes = {dt.date.fromisoformat(d): v for d, v in self.gold.items()}
        self.best, first, booked = {}, W.T0 - 3 * ONE, str(C.START - 4 * ONE)
        for k in range(-3, self.days):
            d = C.START + k * ONE
            f = round(g.uniform(-.5, 2.5), 2) / 1e4
            seen = {x: v for x, v in closes.items() if x <= d}
            r = L.result(d, self.bars, seen, f, .04 / 365, [dict(r) for r in self.v1], first, booked)
            booked = max(booked, str(max(seen)))
            self.best[str(d)] = {a: str(b) for a, b in r.items()} | dict(void="", note=f"gold to {booked}; funding {f * 1e4:.2f} bp from 24 hours")

    def refined(self, now):
        out = super().refined(now)
        for d, r in out.items():
            r |= dict(best_mint=float(self.best[d]["candidate"]), source="FWD-V1")
            r["hash"] = C.digest(r)
        return out


def one_market(logs, v1, L, inputs, end, folder):
    """The Bitcoin-only and gold-only accounts of the same made-up world, by early/early.py and early/show.py."""
    sys.path.insert(0, f"{B.HERE}/early")
    import early as E
    import show
    show.D_ = B
    per = E.Period("official")
    per.log = f"{folder}/one"
    trend, core, log = E.saved_inputs(per)
    ref = {k: v for k, v in inputs.items()}
    E.settle(per, E.extra(per, ref, trend, core), True)
    E.settle(per, E.extra(per, ref, trend, core), False)

    def quiet(u):
        raise C.Late("no web in a made-up world")
    keep = B.real, F.web, F.paper_test
    B.real, F.web, F.paper_test = lambda: logs, quiet, lambda T: v1 if T is F.V1 else dict(decisions=L["decisions"])
    try:
        return dict(accounts=show.pages(per, end, ref, trend, core, log, show.saved_rows(per))[0])
    finally:
        B.real, F.web, F.paper_test = keep


def early(f):
    """Only for the look of a page: the first six made-up days under the dates of the early period."""
    out = {}
    for a in f["accounts"]:
        S = [[f"2026-12-{26 + i}", *r[1:]] for i, r in enumerate(a["series"][:6])]
        x = dict(status="ended", start=B.PERIODS[0]["start"], end=B.PERIODS[0]["end"], start_money=B.MONEY, last_day=S[-1][0], trades=[], checks=[], latest=None, note="Made-up figures.", costs=1., past=None)
        part = lambda k, S=S, x=x: x | dict(value=round(1e4 + 2 * S[-1][k], 2), max_drawdown_pct=min(r[5] for r in S), series=[[r[0], round(1e4 + 2 * r[k], 4), r[5]] for r in S])  # noqa: E731
        out[a["id"]] = dict(combined=x | dict(value=round(S[-1][1], 2), max_drawdown_pct=min(r[5] for r in S), series=S), bitcoin=part(2), gold=part(3))
    return dict(accounts=out)


def feed(seed=8, days=100, crash=True, folder=None):
    w = Demo(seed, days, drifts=(-.0003, .0001, .0003), shake=.005)
    if crash:
        w.crash = {"a": ("2027-01-19", W.T0 + 19 * ONE, .011), "b": ("2027-02-11", W.T0 + 42 * ONE, -.004), "c": ("2027-03-02", W.T0 + 61 * ONE, .008)}
        w.drop = {"2027-02-05T12:00:00Z"}
    d = folder or tempfile.mkdtemp()
    keep = (C.LOG, C.guard, C.utcnow, F.paper_test, C.refined_days, C.mix_inputs, C.live_quote, C.price_at_three)
    C.LOG, C.guard = d, lambda: None
    try:
        for now in sorted(W.every(days, hours=(0, 6, 12, 18))):
            C.utcnow = lambda now=now: now
            F.paper_test = lambda T, now=now: w.long200(now)
            C.refined_days = lambda now=now: w.refined(now) if now.hour in (13, 20) else {}
            C.mix_inputs = lambda now=now: w.mix(now)
            C.price_at_three = lambda d: w.at(dt.datetime(d.year, d.month, d.day, 15, tzinfo=B.X.NY).astimezone(UTC))
            C.live_quote = lambda buy, now=now: w.at(now.replace(minute=0)) * (1.0004 if buy else .9996)
            if now.hour not in (13, 20):                                                # between days only the decisions matter; the made-up logs are slow to build
                def wait():
                    raise C.Late("between days")
                C.mix_inputs = wait
            with contextlib.redirect_stdout(io.StringIO()):
                C.run()
        end = W.T0 + (days - 1) * ONE + 13 * H + H / 10
        L, inputs = w.long200(end), w.refined(end)
        z = {n: C.read_csv(n, c) for n, c in (("decisions", C.DEC), ("trend_daily", C.DAILY), ("core_daily", C.DAILY), ("trend_trades", C.TRADES), ("core_trades", C.TRADES))}
        v1 = dict(decisions=[r for r in w.v1 if r["decision_utc"] <= C.stamp(end)], quote=None)
        D = []
        for _, r in sorted(inputs.items()):                                   # sizes as FWD-REFINED reads them from FWD-V1
            S = [F.size_at(v1, f"{r['day']}T{h:02d}:00:00Z") for h in (0, 6, 12, 18)]
            r |= dict(size=[x[0] for x in S], vol=[x[1] for x in S], gap=[x[2] for x in S], fund_notes=[], funds=[], funds_before=["", 1., 0.], gold=[[g, c, F.gold_at(v1, g)] for g, c, _ in r["gold"]])
            if "gold_before" in r:
                r["gold_before"] = [*r["gold_before"][:2], F.gold_at(v1, r["gold_before"][0])]
            D.append(r)
        rows = [dict(r) for r in F.walk(D)]
        T = dict(D=B.decisions(v1["decisions"]), days={k: v for k, v in w.best.items() if k in inputs or k < str(C.START)}, gold=w.gold, bars={C.stamp(t): p for t, p in w.bars.items()}, column="candidate", first=C.stamp(W.T0 - 3 * ONE))
        logs = {"FWD-V1": lambda: T, "FWD-LONG200": lambda: dict(D=B.decisions(L["decisions"]), days=T["days"], best=T), "FWD-REFINED": lambda: dict(inputs=inputs, rows=rows), "FWD-COMPARE": lambda: z | dict(frozen=True), "gold price": lambda d: w.gold[max(x for x in w.gold if x <= d)]}
        f = B.build(logs, end)
        f = B.add_runs(f, dict(official=one_market(logs, v1, L, inputs, end, d), early=early(f)))
    finally:
        C.LOG, C.guard, C.utcnow, F.paper_test, C.refined_days, C.mix_inputs, C.live_quote, C.price_at_three = keep
    return f | dict(example=True)
