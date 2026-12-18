"""Stage 3B: SURPRISE-BASED. Free consensus data is not available, so the surprise is measured as the MARKET-IMPLIED surprise:
the price move in the first k minutes after a scheduled US data slot (08:30 New York, every weekday; most top-tier US data -
jobs, CPI, PPI, retail sales, claims, GDP - is released then). No calendar is needed to trade it, so no calendar can leak.
Rule: if |move over first k min| > threshold (quantile of the TRAIN distribution), enter 1 minute later (execution delay),
continuation or reversal, hold H minutes. Grid chosen on train, gated on validation, reported once on the untouched test.
Placebo: the chosen rule at 40 random non-release clock minutes (same days) -> is 08:30 special, or is it generic momentum?
Calendar check (labels only, from public schedules, NOT used for trading): FOMC 14:00 ET decision days."""
import numpy as np, json, itertools, random
from zoneinfo import ZoneInfo
from datetime import datetime, date, timedelta, timezone
from common import *
NY = ZoneInfo("America/New_York")
FOMC = ["2024-01-31","2024-03-20","2024-05-01","2024-06-12","2024-07-31","2024-09-18","2024-11-07","2024-12-18",
        "2025-01-29","2025-03-19","2025-05-07","2025-06-18","2025-07-30","2025-09-17","2025-10-29","2025-12-10",
        "2026-01-28","2026-03-18","2026-04-29","2026-06-17","2026-07-29","2026-09-16","2026-10-28","2026-12-09"]
def slot_index(d, hh, mm): return idx(datetime(d.year, d.month, d.day, hh, mm, tzinfo=NY))
days = [date(2024, 1, 2) + timedelta(n) for n in range(1080)]
days = [d for d in days if d.weekday() < 5 and slot_index(d, 9, 0) + 300 < N]
def events(hh, mm, sig, k):
    out = []
    for d in days:
        i0 = slot_index(d, hh, mm); p = PX[sig]
        if np.isnan(p[i0]) or np.isnan(p[i0 + k]): continue
        out.append((i0, np.log(p[i0 + k] / p[i0])))
    return out
def run(ev, thr, k, H, dirn, tgt):
    tr = []
    for i0, rk in ev:
        if abs(rk) <= thr: continue
        x = trade(tgt, i0 + k + 1, H, int(np.sign(rk)) * dirn)
        if x is not None: tr.append((i0, x))
    return tr
A = {"BTC": "PF_XBTUSD", "Gold": "PF_PAXGUSD"}
grid = list(itertools.product(A, A, (1, 2, 5), (0.5, 0.75, 0.9), (15, 60, 240), (1, -1)))   # signal, target, k, q, H, cont/rev
res = []
for sig, tgt, k, q, H, dirn in grid:
    ev = events(8, 30, A[sig], k)
    trn = [abs(r) for i, r in ev if split_of(i) == "train"]; thr = float(np.quantile(trn, q))
    tr = run(ev, thr, k, H, dirn, A[tgt])
    m = {s: metrics([t for t in tr if split_of(t[0]) == s]) for s in SPLIT}
    res.append({"cfg": (sig, tgt, k, q, H, "cont" if dirn > 0 else "rev"), "thr_bp": round(thr * 1e4, 1), **m})
ok = [r for r in res if r["train"]["n"] >= 30]
best = max(ok, key=lambda r: r["train"]["mean_bp"])
gated = [r for r in sorted(ok, key=lambda r: -r["train"]["mean_bp"]) if r["train"]["mean_bp"] > 0 and r["val"].get("mean_bp", -1) > 0][:1]
pos_test = sum(r["test"].get("mean_bp", -1) > 0 for r in res); pos_val = sum(r["val"].get("mean_bp", -1) > 0 for r in res)
# placebo for the gated rule
pl = {}
if gated:
    g = gated[0]; sig, tgt, k, q, H, d = g["cfg"]; dirn = 1 if d == "cont" else -1; rnd = random.Random(3); vals = []
    for _ in range(40):
        hh, mm = rnd.randint(9, 15), rnd.choice([m for m in range(60) if m % 15])
        ev = events(hh, mm, A[sig], k); thr = g["thr_bp"] / 1e4
        tt = [t for t in run(ev, thr, k, H, dirn, A[tgt]) if split_of(t[0]) == "test"]
        if tt: vals.append(np.mean([x for _, x in tt]) * 1e4)
    pl = {"placebo_test_mean_bp_median": round(float(np.median(vals)), 1), "share_placebo_above_rule": round(float(np.mean(np.array(vals) >= g["test"].get("mean_bp", 0))), 2)}
# 08:30 specialness (gross, no trading): mean |1-min move| at 08:30 vs other clock minutes, by split
spec = {}
for a in A:
    e830 = np.array([abs(r) for _, r in events(8, 30, A[a], 1)]); oth = np.array([abs(r) for _, r in events(9, 47, A[a], 1)] + [abs(r) for _, r in events(11, 13, A[a], 1)])
    spec[a] = {"abs1m_0830_bp": round(e830.mean() * 1e4, 1), "abs1m_other_bp": round(oth.mean() * 1e4, 1)}
# FOMC 14:00 ET, descriptive: oracle (perfect-direction) gross 60-min move after a 2-min delay vs cost
fomc = {}
for a in A:
    mv = []
    for f in FOMC:
        d = date.fromisoformat(f); i0 = slot_index(d, 14, 0); p = PX[A[a]]
        if i0 + 70 < N and not np.isnan(p[i0 + 62]): mv.append(abs(np.log(p[i0 + 62] / p[i0 + 2])))
    fomc[a] = {"n": len(mv), "oracle_gross_bp_mean": round(np.mean(mv) * 1e4, 1), "share_above_cost": round(np.mean(np.array(mv) > COST), 2)}
GROSS = {sp: sum(1 for r in res if r[sp].get("n", 0) >= 10 and r[sp]["mean_bp"] + (COST + FUND_H * r["cfg"][4] / 60) * 1e4 > 0) for sp in SPLIT}   # before costs
NCFG = {sp: sum(1 for r in res if r[sp].get("n", 0) >= 10) for sp in SPLIT}
GG = [[r[sp]["mean_bp"] + (COST + FUND_H * r["cfg"][4] / 60) * 1e4 if r[sp].get("n", 0) >= 10 else None for sp in SPLIT] for r in res if r["cfg"][5] == "cont"]
GG = [g for g in GG if None not in g]
PERSIST = {"cont_configs": len(GG), "same_sign_train_val": sum((a > 0) == (b > 0) for a, b, c in GG), "same_sign_train_test": sum((a > 0) == (c > 0) for a, b, c in GG),
           "corr_train_test": round(float(np.corrcoef([g[0] for g in GG], [g[2] for g in GG])[0, 1]), 2)}
out = {"persistence_gross": PERSIST, "gross_positive_configs": GROSS, "configs_with_10_trades": NCFG, "best_on_train": best, "gated_on_val": gated[0] if gated else None, "placebo": pl, "grid_size": len(res),
       "configs_positive_val": pos_val, "configs_positive_test": pos_test, "slot_0830_specialness": spec, "fomc": fomc}
json.dump(out, open(D + "surprise.json", "w"), indent=1, default=str)
print(json.dumps(out, default=str))
