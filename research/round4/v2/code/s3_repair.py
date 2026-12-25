"""The repaired rules (chosen after looking) in each portfolio, and which gold series section H used."""
import sys, json; sys.path.insert(0, "/home/user/mint/research/round4/v2/code"); from ledger import *; from s3_check import PF_; from s3_places import shares, stat
O = {}
G = dict(sellfund=1, rcap=1.6)
for n, k in PF_.items():
    f = k.get("k", 1.)
    V = {"as written": k, "repaired (R1-R3)": {**k, **G, "Clo": .20 * f}, "repaired, coins held .30": {**k, **G, "Clo": .20 * f, "S": .30 * f}, "repaired, coins held .24 all at exchanges": {**k, **G, "S": .24 * f, "Chi": 9.}, "repaired, crash dollars 5%": {**k, **G, "Clo": .20 * f, "crash": .05} if "crash" in k else None}
    for v, kw in V.items():
        if kw is None: continue
        r = {}
        for fu in (.03, "real"):
            M = load("fund", fu); o = frame(M, run(M, par(**kw))[2]).iloc[1:]; r[f"growth/fall {fu}"] = [round(float(q), 2) for q in gf(o.E, W20) + gf(o.E, W15)]
        z = shares(o["2015-10-01":"2025-06-26"]); b = z.bills + z.way; r["one exchange mean/worst"] = stat(z.exch)[:2]; r["T-bills lowest / since 2020"] = [round(100 * float(b.min()), 1), round(100 * float(b["2020":].min()), 1)]; r["first closing jump, worst / 1 in 100 hours"] = [round(100 * float(o.cover_up["2015-10-01":].min()), 0), round(100 * float(o.cover_up["2015-10-01":].quantile(.01)), 0)]; r["closings"] = int(o.closed["2015-10-01":].sum()); r["broker mean"] = stat(z.broker)[0]
        O[f"{n} | {v}"] = r; print(n, "|", v, r)
a, b = load("fund"), load("fund_raw"); O["days gold size differs, fee put back or not"] = int((np.abs(a["wg"] - b["wg"]) > 1e-9).sum()); m = {**a, "wg": b["wg"]}; e = frame(m, run(m)[2]).iloc[1:].E; O["sizes from raw fund closes, price with fee put back"] = [round(float(q), 2) for q in gf(e, W20) + gf(e, W15)]; print(O["days gold size differs, fee put back or not"], O["sizes from raw fund closes, price with fee put back"])
json.dump(O, open("/home/user/mint/research/round4/v2/out/s3_repair.json", "w"), indent=1, default=float)
