"""Stage 2c: one cheap rule change at a time. Cost a year = mean daily return minus version 2, own ledger, 91-day blocks; boundary from s2_dyn; loss at one exchange in the convention of SAFE2 (half of the coins and dollars there + a 25% fall while its half of the short is bare)."""
import sys; sys.path.insert(0, "/home/user/mint/research/round4/v2/code"); from s2_dyn import *
A = dict(sellfund=1, rcap=1.6)
FX = {"version 2": {}, "(1) too many coins: sell fund shares first": dict(sellfund=1), "(1) with fund shares only sold on sessions": dict(sellfund=1, fundhours=1), "version 2 with fund shares only sold on sessions": dict(fundhours=1), "(2) after a failure rebuy coins only after the refill": dict(rcap=1.6), "(1)+(2)": A, "(3) coins floor .168 -> .20": dict(Clo=.20), "(4) coins .28 (floor .20)": dict(C=.28, Clo=.20, Chi=.36), "coins .30 (floor .24)": dict(C=.30, Clo=.24, Chi=.36), "check every hour": dict(trig=1), "money in 4 hours": dict(delay=4), "coins held .33": dict(S=.33), "coins held .30": dict(S=.30), "coins held .27": dict(S=.27), "coins held .24, all at exchanges": dict(S=.24, Chi=9.), 
  "standing orders at 10% cover": dict(stop=.10), "standing orders at 20% cover": dict(stop=.20), "coins .25 while daily volatility over 5%": dict(vstorm=.05, Sstorm=.25), "(1)+(2)+(3)": {**A, "Clo": .20}, "(1)+(2)+(3), sessions only": {**A, "Clo": .20, "fundhours": 1}, "(1)+(2)+(4)": {**A, "C": .28, "Clo": .20, "Chi": .36}, "(1)+(2)+(3)+orders 10%": {**A, "Clo": .20, "stop": .10}, "(1)+(2)+(3)+held .30": {**A, "S": .30, "Clo": .20}, "(1)+(2)+(3)+held .30+orders 10%": {**A, "S": .30, "Clo": .20, "stop": .10}}
S5 = ["1 hour", "every day for 5 days, no transfers", "coins valued 50% from the same hour", "one exchange fails, 1 hour jump next day", "everything: one fails, value 80%, mark 5% above, no transfers 3 days, jump on day 2"]
def dly(fund, **k): m = load(fund=fund); o = frame(m, run(m, par(**k))[2]).iloc[1:]; e = o.E[o.index.hour == 0]; return e.pct_change().shift(-1).dropna(), o
def paired(a, b, w): x = (a - b)[w[0]:w[1]].values; n = len(x) // 91; z = x[len(x) - 91 * n:].reshape(n, 91).mean(1); return [round(36500 * x.mean(), 2), round(36500 * z.std(ddof=1) / n ** .5, 2)]
if __name__ == "__main__":
    B = {f: dly(f)[0] for f in (.03, "real")}; O = {}
    for nm, k in FX.items():
        r = {}
        for f in (.03, "real"):
            d, o = dly(f, **k); r[f"cost_{f}"] = {w[0][:4]: paired(d, B[f], w) for w in (W20, W15)}; r[f"growth_fall_{f}"] = [round(float(v), 2) for v in gf(o.E, W20) + gf(o.E, W15)]
            if f == "real": r["real_last_2y"] = paired(d, B[f], ("2023-07-01", "2025-06-26")); z = o["2015-10-01":]; l = 100 * ((z.cx1 + z.cx2 + (z.d1 + z.d2).clip(lower=0)) / 2 + .125 * (-z.Qnet).clip(lower=0)) / z.E; r["one_exchange_loss"] = [round(float(l.mean()), 1), round(float(l.max()), 1)]; r["bills_low"] = round(100 * float(((z.bills + z.way) / z.E).min()), 1); r["closings"] = int(z.closed.sum())
        t = table(k, S5); r["boundary"] = {s: [t[s][q] for q in ("first_day", "one_pct", "ten_pct")] for s in S5}; O[nm] = r
        print(f"{nm:46s} 3% {[float(v) for q in r['cost_0.03'].values() for v in q]} real {[float(v) for q in r['cost_real'].values() for v in q]} 2y {[float(v) for v in r['real_last_2y']]} ex {r['one_exchange_loss']} fall {r['growth_fall_real'][1]} | " + " ".join(str(v) for v in r["boundary"].values()))
    json.dump(O, open("/home/user/mint/research/round4/v2/out/s2_fix.json", "w"), indent=1)
