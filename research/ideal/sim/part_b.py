"""Real periods, nominated models (HYBF Bitcoin, REGIME gold) and CORE. Also A1: engine rerun vs published numbers."""
import json, os, sys, datetime as dt
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fast as F, sim, u3, phase2, engine, hybrid as Hy
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); Hy.OUT = "/tmp/w/hyout"; os.makedirs(Hy.OUT, exist_ok=True)
R, net, held, bh = {}, {}, {}, {}
for a, nom in (("btc", "HYBF"), ("gold", "REGIME")):
    m = Hy.run_asset(a)["metrics"]; R[a] = {k: {q: m[k][q] for q in ("total_pct", "cagr_pct", "sharpe", "maxdd_pct")} for k in (nom, "QNT", "BH")}
    C = Hy.CTX[a]; days = C["D"].days[-len(C["D"].days):]; s = next(i for i, d in enumerate(days) if d >= dt.date(2019, 12, 1))
    net[a] = F.realised(a, np.nan_to_num(C["res"][nom]["net"])[None], C["D"].decide[None])[0][s:]; held[a] = C["res"][nom]["held"][s:]
    bh[a] = np.nan_to_num(C["D"].ret_known)[s:]; dd = days[s:]
PER = [("COVID crash", "2020-02-15", "2020-03-31"), ("Bitcoin boom", "2020-10-01", "2021-04-14"), ("Bitcoin crash, May 2021", "2021-05-01", "2021-07-20"),
       ("Rate rises, 2022", "2022-01-01", "2022-12-31"), ("FTX collapse", "2022-11-05", "2022-11-30"), ("US bank failures", "2023-03-01", "2023-04-15"),
       ("Quiet 2023", "2023-04-16", "2023-10-14"), ("Bitcoin fund launch rally", "2024-01-01", "2024-03-14"), ("Sideways 2024", "2024-03-15", "2024-10-31"), ("Tariff shock 2025", "2025-02-01", "2025-04-30")]
acc = .5 * net["btc"] + .5 * net["gold"]; hold = .5 * bh["btc"] + .5 * bh["gold"]; R["periods"] = []
for nm, x, z in PER:
    i = np.array([x <= str(d) <= z for d in dd]); f = lambda r: round(100 * float(np.prod(1 + r[i]) - 1), 1)
    R["periods"].append(dict(period=nm, start=x, end=z, account=f(acc), hold=f(hold), account_dd=round(100 * float(F.maxdd(acc[i][None])[0]), 1), btc=f(net["btc"]), btc_hold=f(bh["btc"]),
        gold=f(net["gold"]), gold_hold=f(bh["gold"]), btc_invested_avg=round(100 * float(held["btc"][i].mean())), btc_switches=int((np.diff((held["btc"][i] > 0).astype(int)) != 0).sum())))
json.dump(R, open(f"{OUT}/part_b.json", "w"), indent=1)
for a in ("btc", "gold"): print(a, R[a])
for p in R["periods"]: print(list(p.values()))
