"""Checks before launch, only on days before July 2025. Prints agreement with the research engine, no profit. Needs the bench data (../dd.py)."""
import sys, os, types, tempfile, contextlib, io, datetime as T
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, f"{HERE}/..", f"{HERE}/../teams/entry"]
import cands as C, long200 as F
from dd import *
L, K = F.L, F.K
import dd as D; M = D.real(); p = M.p6[:-1]; s = btc_sig(M); want = np.nan_to_num(s * np.minimum(.4 / (btc_vol(M) * 365 ** .5), 1)); worst = 0; n = 0; REF = {}
for h in range(4):
    q = p[h::4]
    for m in (F.NEW, F.OLD):
        mult = C.lstate(q, 200, .5) if m == F.NEW else np.ones(len(q)); ref = C.sbook(q, want[h::4], mult, .2, .85, .15, .5); REF[h, m] = ref; x = list(map(float, q)); held, eq, pk, st = 0., 1., 1., 1.
        for i in range(len(x)):
            if i: eq *= 1 + held * (x[i] / x[i - 1] - 1); pk = max(pk, eq)
            if i >= 31: held, st = (lambda r: (r[3], r[5]))(F.decide(m, x[:i + 1][-300:], held, eq, pk, st)) if i >= 199 else (ref[i], mult[i])
            if i >= 199: worst = max(worst, abs(held - ref[i])); n += 1
print(f"decisions replayed: {n}, largest difference in holding {worst:.5f}")


class Clock(T.datetime):
    t = None
    @classmethod
    def now(cls, tz=None): return cls.t
shim = types.SimpleNamespace(datetime=Clock, date=T.date, timedelta=T.timedelta, timezone=T.timezone, time=T.time); F.dt = L.dt = K.dt = shim
bars = {t.to_pydatetime().replace(tzinfo=T.timezone.utc): float(x) for t, x in zip(M.t6, M.p6)}; g = D.gold_long(); gold = {d.date(): float(x) for d, x in g.px[g.dec.eq(True)].items()}; IR = pd.Series(M.ir, M.days); shock = [None]
def past(slot, _=0): return {t: x * (3 if shock[0] and t > shock[0] else 1) for t, x in bars.items() if slot - T.timedelta(days=300) < t <= slot}
L.btc_prices = past; L.quote = lambda: (bars[Clock.t.replace(minute=0)] * (3 if shock[0] and Clock.t > shock[0] else 1),) * 2; L.gold_closes = lambda slot: {d: x for d, x in gold.items() if slot.date() - T.timedelta(days=730) < d < slot.date()}
L.funding = lambda d: (.03 / 365, 24); L.yahoo = lambda a, r: [(Clock.t.date() - T.timedelta(days=1), 100 * (IR[pd.Timestamp(Clock.t.date()) - pd.Timedelta(days=1)] * 365 + .0025))]
def go(first, days):
    d = tempfile.mkdtemp(); L.LOG, L.DATA, F.HERE = d + "/log", d + "/data", d; os.makedirs(L.DATA); F.rules_hash = lambda: "t"; K.init(L.LOG, dict(candidate=F.NEW, champion=F.OLD, rules_hash="t", start=str(first.date()), first_slot=L.stamp(first), slots_per_day=4, champion_share=F.SHARE))
    for i in range(days * 4):
        Clock.t = Clock.fromtimestamp((first + i * L.H6).timestamp(), T.timezone.utc) + T.timedelta(minutes=7)
        with contextlib.redirect_stdout(io.StringIO()): F.run()
    return K.read(d + "/log/decisions.csv"), K.read(d + "/log/daily.csv"), K.evaluate(d + "/log")
first = T.datetime(2022, 7, 1, 18, tzinfo=T.timezone.utc); R, Y, s = go(first, 120); assert K.verify(L.LOG) == []
# independent recount of the Bitcoin part and of the rest, straight from the decision rows
worst = 0; dec = pd.DataFrame(R); dec["t"] = pd.to_datetime(dec.decision_utc); num = lambda c: pd.to_numeric(dec[c]); dec["w"], dec["px"], dec["c"] = num("held_weight"), num("price"), num("cost_actual"); gs = sorted(gold)
for y in Y:
    d = pd.Timestamp(y["day"], tz="UTC"); irn = max(100 * (IR[d.tz_localize(None)] * 365 + .0025) / 100 - .0025, 0) / 365
    for m, k in ((F.NEW, "candidate"), (F.OLD, "champion")):
        a = 0.
        for h in range(4):
            b = dec[(dec.model == m) & (dec.book == f"btc {6*h:02d}")]
            for i in range(4):
                t = d + pd.Timedelta(hours=6 * i); z = b[b.t <= t]
                if len(z): a += .5 * z.w.iloc[-1] * (bars[t.to_pydatetime() + L.H6] - bars[t.to_pydatetime()]) / z.px.iloc[-1] / 4
                if t >= pd.Timestamp(first): a += .5 * (-((z.w.iloc[-1] if len(z) else 0) - .75) * .03 / 365 - .01 / 365) / 16
            a -= .5 * b[b.t.dt.floor("D") == d].c.sum() / 4
        b = dec[(dec.model == m) & (dec.book == "gold")]; day = d.date(); live = sum(d + pd.Timedelta(hours=6 * i) >= pd.Timestamp(first) for i in range(4)) / 4
        if day in gold and gs.index(day) > 1: j = gs.index(day); z = b[(b.note <= str(gs[j - 2])) & (b.t.dt.date <= gs[j - 1])]; a += .5 * (z.w.iloc[-1] if len(z) else 0) * (gold[day] / gold[gs[j - 1]] - 1)
        z = b[b.t.dt.floor("D") <= d]; a += .5 * (1 - (z.w.iloc[-1] if len(z) else 0)) * irn * live - .5 * b[b.t.dt.floor("D") == d].c.sum(); worst = max(worst, abs(a - float(y[k])))
print(f"{len(Y)} days run with a pretend clock, {sum(y['positions_differ'] == '1' for y in Y)} with different positions; largest gap in daily result against a separate recount {worst:.2e}; missing days {s['missing']}; status {s['status']}")
shock[0] = first + 100 * L.H6; R2, _, _ = go(first, 70); cut = L.stamp(shock[0]); same = [(a["decision_utc"], a["model"], a["book"], a["held_weight"]) for a in R if a["decision_utc"] <= cut] == [(a["decision_utc"], a["model"], a["book"], a["held_weight"]) for a in R2 if a["decision_utc"] <= cut]; print("tripling every later price changes no earlier decision:", same)
