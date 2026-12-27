"""Stage 2e: (a) transfers or orders blocked for N days from every past day on the REAL prices, nothing invented; (b) version 2 run on ten other coins instead of Bitcoin (hourly closes, 3% funding): closings on markets it was not checked on."""
import sys; sys.path.insert(0, "/home/user/mint/research/round4/v2/code"); from s2_dyn import *
G1 = dict(sellfund=1, rcap=1.6, Clo=.20); O = {}
for nm, k in (("version 2", {}), ("repaired", G1)):
    x, T, SS = pack(k); S1 = lost(M, T, SS, 0)
    for n in (7, 14, 21, 30, 60):
        for lab, a in (("no transfers", dict(blk=np.ones(24 * n + 1))), ("no transfers, no orders", dict(blk=np.ones(24 * n + 1), noex=np.ones(24 * n + 1)))):
            r = shock(M, x, T, SS, 24 * n, **a); c = r[:, 0] >= 0; O.setdefault(nm, {})[f"{lab} {n} days"] = [round(100 * float(c.mean()), 2), str(M["ix"][T[c]].min())[:10] if c.any() else None, str(M["ix"][T[c]].max())[:10] if c.any() else None]
        r = shock(M, x, T, S1, 24 * n, blk=np.ones(24 * n + 1)); O[nm][f"one exchange failed and no transfers {n} days"] = round(100 * float((r[:, 0] >= 0).mean()), 2)
    print(nm, O[nm])
C = pd.read_parquet(f"{RAW}/trend/coins_1h.parquet"); assert C.index.max() < END; M3 = load(); Z = {}
for c in C:
    s = C[c].dropna(); t0 = max((s.index[0].normalize() + pd.Timedelta(days=1) - T0) // pd.Timedelta("1h"), 24); p = C[c].reindex(M3["ix"]).ffill().bfill().values; m = {**M3, "P": p, "Hi": p, "Lo": p}
    for nm, k in (("version 2", {}), ("version 2, money after 72 h", dict(delay=72)), ("repaired", G1), ("repaired, money after 72 h", {**G1, "delay": 72})):
        x = par(**k); q = {**m, "P": p}; st = start(q, x); pp = p[t0]; f = p[24] / pp; st[CE:CE + 2] *= f; st[CK:CK + 2] *= f; st[Q:Q + 2] *= f; o = frame(q, run(q, x, t0=t0, st=st)[2], t0).iloc[24 * 5:]; Z.setdefault(nm, {})[c] = [int(o.closed.sum()), round(100 * float(o.cover_up.min()), 0), round(100 * float(((o.bills + o.way) / o.E).min()), 1)]
for k, v in Z.items(): print(k, v)
O["other coins: closings, lowest first jump %, lowest T-bills % (years since listing or 2019)"] = Z; json.dump(O, open("/home/user/mint/research/round4/v2/out/s2_block.json", "w"), indent=1, default=float)
