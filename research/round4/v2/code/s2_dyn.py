"""Stage 2b: scenarios run hour by hour through the ledger from the state of every past day (real prices go on underneath, multiplied by the scenario). Boundary = smallest jump (grid 5%) closing 1 day in all / 1% / 10% / 50% of days."""
import sys, json; sys.path.insert(0, "/home/user/mint/research/round4/v2/code"); from ledger import *
M = load(fund="real"); M["F"] = M["F"].copy(); GRID = np.r_[.05:1.01:.05, 1.25, 1.5, 2., 3.]
MN = {**M, "F": np.full(len(M["F"]), -.0225 / 24)}                                     # every 8 hours the short pays .75%
hold = lambda x: np.r_[1., 1 + x]                                                      # one hour, stays
wick = lambda x: np.r_[1., 1 + x, 1.]                                                  # one hour, gone the hour after
day1 = lambda x: np.r_[1., (1 + x) ** (np.arange(1, 25) / 24)]                         # over one day, evenly
def steps(n): return lambda x: np.repeat((1 + x) ** np.arange(0, n + 1), 24)[23:]      # the same jump every day, n days
def lost(M, T, SS, k):
    """state after exchange 1 failed: its coins, dollars and contract are gone; the short left at 2 is put right within the hour (rule D1)"""
    S = SS.copy(); S[:, CE] = 0; S[:, D] = 0; S[:, Q] = 0; S[:, ALIVE] = 0; S[:, FIX] = T + 1
    return S
def pack(kw, start="2015-10-01"):
    x = par(**kw); T, SS = states(M, x); a = M["ix"][T] >= start; return x, T[a], SS[a]
def SC(H=24 * 21):
    b = lambda d: np.ones(24 * d + 1)
    return {
     "1 hour": dict(m=hold), "1 day": dict(m=day1), "every day for 3 days, no transfers": dict(m=steps(3), blk=b(4)), "every day for 5 days, no transfers": dict(m=steps(5), blk=b(6)), "every day for 7 days, no transfers 14 days": dict(m=steps(7), blk=b(14)), "every day for 5 days, transfers work (24 h)": dict(m=steps(5)),
     "no orders and no transfers for 3 days, every day": dict(m=steps(3), blk=b(4), noex=b(4)), "mark 5% above, 1 hour": dict(m=hold, mk=np.full(25, 1.05)), "mark 10% above, 1 hour": dict(m=hold, mk=np.full(25, 1.10)),
     "coins valued 80% from the same hour": dict(m=hold, hc=np.full(24 * 7, .8)), "coins valued 50% from the same hour": dict(m=hold, hc=np.full(24 * 7, .5)), "funding -.75% per 8 h for 7 days, no transfers, then 1 day": dict(m=lambda x: np.r_[np.ones(24 * 7), day1(x)], blk=b(9), MM=MN),
     "coins sold automatically when dollars run out, 1 day": dict(m=day1, kw=dict(autoconv=1)), "coins sold automatically, every day for 5 days": dict(m=steps(5), blk=b(6), kw=dict(autoconv=1)),
     "one exchange fails, 1 hour jump next day": dict(m=lambda x: np.r_[np.ones(25), 1 + x], fail=1), "one exchange fails, refill 72 h late, jump on day 3": dict(m=lambda x: np.r_[np.ones(60), 1 + x], blk=b(3), fail=1),
     "everything: one fails, value 80%, mark 5% above, no transfers 3 days, jump on day 2": dict(m=lambda x: np.r_[np.ones(30), 1 + x], blk=b(3), fail=1, hc=np.full(24 * 7, .8), mk=np.r_[np.ones(29), np.full(24, 1.05)])}
def table(kw, sc=None, grid=GRID, H=24 * 21):
    x0, T, SS = pack(kw); O = {}
    for nm, s in SC().items():
        if sc and nm not in sc: continue
        x = par(**{**kw, **s.get("kw", {})}); S = lost(M, T, SS, 0) if s.get("fail") else SS; hh = min(H, len(s["m"](.1)) + 24); f = []
        for g in grid: r = shock(s.get("MM", M), x, T, S, hh, m=s["m"](g), mk=s.get("mk", one), hc=s.get("hc", nan), blk=s.get("blk", zero), noex=s.get("noex", zero)); f.append(100 * float((r[:, 0] >= 0).mean()))
        r0 = shock(s.get("MM", M), x, T, S, hh, m=np.ones(2), mk=s.get("mk", one), hc=s.get("hc", nan), blk=s.get("blk", zero), noex=s.get("noex", zero)); z = np.r_[100 * float((r0[:, 0] >= 0).mean()), f]; gg = np.r_[0, grid]
        q = lambda p: next((round(100 * float(a)) for a, b in zip(gg, z) if b > p), None); O[nm] = dict(first_day=q(0), one_pct=q(1), ten_pct=q(10), half=q(50), at20=round(z[4], 2), at40=round(z[8], 2), at60=round(z[12], 2), at100=round(z[20], 2))
    return O
def losses(kw, act):
    """loss of the account against the same path on a venue that never closes, 72 hours after the jump, where a closing happened"""
    x, T, SS = pack({**kw, "act": act}); y = par(**{**kw, "act": act, "mm": -9.}); O = {}
    for nm, p in (("stays", hold), ("gone after an hour", wick)):
        for g in (.4, .5, .6, .8, 1., 1.5):
            a = shock(M, x, T, SS, 72, m=p(g)); b = shock(M, y, T, SS, 72, m=p(g)); c = a[:, 0] >= 0; d = 100 * (a[:, 1] - b[:, 1]); O[f"+{g:.0%} {nm}"] = dict(days_closed_pct=round(100 * float(c.mean()), 2), mean_loss=round(float(-d[c].mean()), 1) if c.any() else None, worst_loss=round(float(-d[c].min()), 1) if c.any() else None)
    return O
if __name__ == "__main__":
    R = dict(boundary=table({})); [print(k, v) for k, v in R["boundary"].items()]
    R["loss when closed, repair after 1 h"] = losses({}, 1); R["loss when closed, repair after 24 h"] = losses({}, 24); print(R["loss when closed, repair after 1 h"]); print(R["loss when closed, repair after 24 h"])
    x, T, SS = pack({}); L = {}
    for g in (-.2, -.3, -.5, -.7, -.8, -.9): r = shock(M, x, T, SS, 48, m=hold(g)); L[f"{g:.0%}"] = dict(days_closed_pct=round(100 * float((r[:, 0] >= 0).mean()), 2), account_change_median=round(100 * float(np.median(r[:, 1]) - 1), 1), worst=round(100 * float(r[:, 1].min() - 1), 1))
    R["falls in one hour"] = L; print(L); json.dump(R, open("/home/user/mint/research/round4/v2/out/s2_dyn.json", "w"), indent=1)
