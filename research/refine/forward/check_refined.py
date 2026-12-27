"""Checks before the launch, on days before July 2025 only. Needs the past data of the refinement round (/tmp/e8/raw, /tmp/ext); not used by the paper test.
1. with the rules as they were before the repairs, the program's account equals the reviewer's ledger, hour by hour, on ten years, with 3% and with real funding;
   then what the repairs change: money, and the price jump within one hour that would close the contract;
2. whole days through walk(): the same day chain, a later price moves no earlier row, a flat free world keeps its value;
3. what the live program does differently (check at 16:00, moves wait for New York) costs next to nothing and closes nothing;
4. error of the registered question, from past months."""
import json, os, sys
from datetime import date, timedelta
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, HERE + "/../safe2/code"]
import numpy as np
import ledger2 as L
import refined as F
out = {}
W = L.W


class Judge(F.Account):
    """A closed contract as in the reviewer's ledger: no fee, opened again only when a rule trades (it matters in the first four days alone, before its coins arrive)."""

    def hour(self, *x):
        k = self.cost
        super().hour(*x)
        if self.bare:
            self.dollars += self.cost - k
            self.cost, self.bare = k, False


OLD = F.P | dict(ex_low=.168, funds_first=False)


def replay(fund, live=False, rules=F.P):
    M, m, vb, (p, H, Lo) = L.J.world(fund)
    a = Judge(1., rules)
    n, R = M.n, []
    pg, dec, wg, wb = M.pg, M.dec, m["wg"], m["wb"]
    for i in range(24 * n + 1):
        d, h, P = i // 24, i % 24, float(p[i])
        if h == 0 and d:
            a.gpx = float(pg[d - 1])
            if dec[d - 1]:
                a.gold(P, float(wg[d - 1]))
        if i == 0:                               # the ledger starts with every coin in funds and moves them later
            a.ck = .375 / P
            a.cash -= .375 * (1 + .0005)
        if h % 6 == 0 and i < 24 * n:
            a.bitcoin(P, float(wb[i // 6]), float(vb[i // 6]), h == 0)
        if i < 24 * n:
            if h == (F.CHECK_HOUR if live else 0):
                day = M.days[d].date()
                a.check(i, P, 24 * (d + (F.arrival(day) - day).days) + h if live else i + 24)
            a.deliver(i, P)
        if h == 0:
            R.append((a.value(P), a.cx * P, a.dollars, a.ck * P, a.q * P, a.closed, a.moves, a.low, a.g * a.gpx))
            a.low = 9.
            if i == 24 * n:
                break
        a.hour(P, float(p[i + 1]), P, float(p[i + 1]), float(H[i]), float(Lo[i]), max(float(M.ir[d]), 0.), float(M.fund[d]))
    return M, L.pd.DataFrame(R, columns="E cx D ck q closed moves low g".split(), index=L.pd.date_range(M.days[0], periods=n + 1))


def jumps(x):
    """Rise j at which .95 C (1 + j) + D - Q j = .01 Q (1 + j): C coins and D dollars at the exchanges, Q the short, at 00:00 after the orders."""
    Q = -x.q[x.q < 0]
    C, D = x.cx[Q.index], x.D[Q.index]
    a, b = .95 * C + D - .01 * Q, Q * 1.01 - .95 * C
    j = (100 * a / b).where(b > 0, np.inf)
    return [round(float(j.quantile(z)), 0) for z in (0, .01, .1)]


for name, fund in (("3%", .03), ("real", "actual")):
    M, mine = replay(fund, rules=OLD)
    judge = L.J.go(fund, **L.V2)[2]
    out[f"largest difference to the reviewer's ledger, {name}"] = max(float(np.abs(mine[c] - judge[c]).max()) for c in ("E", "cx", "D", "ck", "q", "closed"))
    _, lv = replay(fund, live=True)
    _, before = replay(fund, live=True, rules=OLD)
    _, plain = replay(fund)
    r = lambda x: L.pd.Series(x.E.values[1:] / x.E.values[:-1] - 1, x.index[:-1])  # noqa: E731
    out[f"live timing less version 2, points a year since {W[:4]} and 2020, {name}"] = [L.J.gain(r(lv), r(plain), W), L.J.gain(r(lv), r(plain), "2020")]
    out[f"repairs less the rules before, points a year since {W[:4]} and 2020, {name}"] = [L.J.gain(r(lv), r(before), W), L.J.gain(r(lv), r(before), "2020")]
    out[f"jump within an hour that closes the contract, %, {name}: worst day, 1 day in 100, 1 in 10"] = {k: jumps(x[W:]) for k, x in (("before", before), ("repaired", lv))}
    out[f"T-bills at their lowest, share of the account, {name}"] = round(float(((lv.E - lv.cx - lv.D - lv.ck - lv.g) / lv.E)[W:].min()), 3)
    e = lv[W:]
    loss = 100 * (e.cx + e.D.clip(lower=0)) / e.E / 2 + 12.5 * (-e.q).clip(lower=0) / e.E
    out[f"live timing, {name}: closings, moves a year, lowest cover, largest loss at one exchange"] = [int(e.closed.iloc[-1] - e.closed.iloc[0]), round((e.moves.iloc[-1] - e.moves.iloc[0]) / len(e) * 365, 1), round(float(e.low[2:].min()), 3), round(float(loss.max()), 2)]

# ---- whole days through walk()
M, m, vb, (p, H, Lo) = L.J.world(.03)
i0 = int((L.pd.Timestamp("2023-09-01") - M.days[0]).days)


def bundle(k, scale=1., flat=False):
    B = []
    for j in range(k):
        d = i0 + j
        s = scale if j >= 200 else 1.
        q = [float(x) * s for x in p[24 * d:24 * d + 25]]
        hi, lo = [float(x) * s for x in H[24 * d:24 * d + 24]], [float(x) * s for x in Lo[24 * d:24 * d + 24]]
        g = [[str(F.START + timedelta(j)), float(M.pg[d]) * s, float(m["wg"][d])]] if M.dec[d] else []
        if flat:
            q, hi, lo, g = [100.] * 25, [100.] * 24, [100.] * 24, [[x[0], 1., x[2]] for x in g]
        B.append(dict(day=str(F.START + timedelta(j)), best_mint=0., size=[0. if flat else float(x) for x in m["wb"][4 * d:4 * d + 4]], vol=[float(x) for x in vb[4 * d:4 * d + 4]], gap=[None] * 4,
                      price=q, contract=q, high=hi, low=lo, funding=0. if flat else .03, bill=0. if flat else max(float(M.ir[d]), 0.), gold=g, funds=g, notes=[], fund_notes=[]))
    B[0]["gold_before"] = B[0]["funds_before"] = ["x", 1. if flat else float(M.pg[i0 - 1]), float(m["wg"][i0 - 1])]
    return B


a, b = list(F.walk(bundle(400))), list(F.walk(bundle(400, 2.)))
out["days after a doubled price that moved earlier rows"] = sum(x != y for x, y in zip(a[:400], b[:400]))
out["days that moved after it"] = sum(x != y for x, y in zip(a[400:], b[400:]))
keep, F.Account.__init__.__defaults__ = F.Account.__init__.__defaults__, (F.P | {k: 0. for k in ("contract", "slip", "slip_vol", "coin_ex", "coin_fund", "both", "coin_fund_fee", "gold_fee", "gold_trade", "debt")},)
out["flat free world, dollars off after 100 days"] = max(abs(float(r["equity"]) - 10000) for r in F.walk(bundle(100, flat=True)))
F.Account.__init__.__defaults__ = keep

# ---- the two questions on past months
for name, fund in (("3%", .03), ("real", "actual")):
    lv = replay(fund, live=True)[1]
    x = L.pd.Series(lv.E.values[1:] / lv.E.values[:-1], lv.index[:-1])
    M, m = L.J.world(fund)[:2]
    z = L.dd.account(M, m, parts=True)                                       # Best MINT as FWD-V1 logs it: without resets and the gold fund's fee
    y = 1 + (z.total - z.resets + .5 * z.wg * .004 / 365).reindex(x.index)
    g = 100 * (x.groupby(x.index.to_period("M")).prod() - y.groupby(y.index.to_period("M")).prod())["2020":"2025-05"]
    n = len(g)
    out[f"past months 2020 to May 2025, {name}"] = F.judge(list(g))
    out[f"passes in 12, 24, 36 months in a row, {name}"] = {k: [round(float(np.mean([F.judge(list(g[i:i + k]))[q]["verdict"] == "PASS" for i in range(n - k + 1)])), 2) for q in ("cheaper than the record", "real new money")] for k in F.LOOKS}
rng = np.random.default_rng(1)
sd = float(np.std(g, ddof=1))
from scipy.stats import t as student
z, chance = rng.normal(0, 1, (100000, 36)), {}
for q, less, x in (("cheaper than the record", 0., .9), ("real new money", F.OVERCHARGE, F.OVERCHARGE + .45), ("real new money", F.OVERCHARGE, F.OVERCHARGE + .54)):
    done = np.zeros(len(z), bool)
    c = chance[f"{q}, true gap {x:.2f}"] = []
    for n in F.LOOKS:
        y = (x - less) / 12 + sd * z[:, :n]
        done |= y.mean(1) / (y.std(1, ddof=1) / n ** .5) > student.isf(F.PASS, n - 1)
        c.append(round(float(done.mean()), 2))
out["chance to have passed by the look after 12, 24, 36 months, independent months, spread as in the past"] = chance
z = rng.normal(0, 1, (4000, 36))
out["no gap at all: passes at any look, first question"] = round(float(np.mean([any(F.judge(list(r[:k]))["cheaper than the record"]["verdict"] == "PASS" for k in F.LOOKS) for r in z])), 4)
json.dump(out, open(HERE + "/check.json", "w"), indent=1)
print(json.dumps(out, indent=1))
