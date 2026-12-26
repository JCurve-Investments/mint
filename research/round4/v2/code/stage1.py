import sys, json; sys.path.insert(0, "/home/user/mint/research/round4/v2/code"); from ledger import *
R = {}
def go(tag, gold, fund, **k):
    M = load(gold, fund); st, acc, out, f = run(M, par(**k)); o = frame(M, out).iloc[1:]; s = o["2015-10-01":]; r = dict(since2020=[round(v, 2) for v in gf(o.E, W20)], since2015=[round(v, 2) for v in gf(o.E, W15)], first_close=int(f), max_gap=float(np.abs(o.err / o.E).max()), bills_low=round(100 * float((s.bills / s.E).min()), 2), bills_low_hour=str((s.bills / s.E).idxmin()), bills_plus_way_low=round(100 * float(((s.bills + s.way) / s.E).min()), 2), hours_bills_negative=int((s.bills < 0).sum()), moves_y15=round((s.moves.iloc[-1] - s.moves.iloc[0]) / 9.75, 1), moves_y20=round((o.moves.iloc[-1] - o["2020":].moves.iloc[0]) / 5.5, 1), cover_low=round(100 * float(s.cover_up.min()), 1), cover_low_at=str(s.cover_up.idxmin()), dollars_low=round(100 * float(((s.d1 + s.d2) / s.E).min()), 2))
    R[tag] = r; print(tag, r); return M, o, acc
if __name__ == "__main__":
    for g in ("future", "fund", "fund_raw"):
        for f in (.03, "real"): go(f"{g}|{f}", g, f)
    for k in (dict(delay=48), dict(delay=72), dict(chk=6), dict(chk=15), dict(chk=18), dict(fundhours=1), dict(fundhours=1, delay=72)): go("future|3%|" + str(k), "future", .03, **k)
    json.dump(R, open("/home/user/mint/research/round4/v2/out/stage1.json", "w"), indent=1)
