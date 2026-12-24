"""Phase 1, blind: headline numbers plus one number for every reading of an unclear rule.
Usage: python phase1_readings.py cache_folder out.json [gold source]"""
import sys, json, copy, numpy as np, pandas as pd
import engine as e

def run(cache, out, gold):
    D = e.load(cache, gold); H = e.table(D); S = pd.Timestamp
    def both(**k):
        o = {}
        for wn, w in e.WINDOWS.items():
            r = {}
            for nm, m in (("Best MINT", False), ("200-day rule", True)):
                x = e.mint(D, ma200=m, **k); s = e.stats(x, e.bill_daily(D["tbill"], x.index, e.BASE), w)
                r[nm] = [s["growth"], s["worst_fall"], s["sharpe"], s["sharpe_above_bills"]]
            o[wn] = r
        return o
    R = {"chosen reading (3% funding, without left-out costs)": both(),
      "day return = plain sum of four 6-hour steps": both(account="sum"),
      "candle that opens at 06:00 is used for the 06:00 decision (everything one hour later)": both(label_shift=1),
      "gold brake index follows the decided size, not the filled size": both(gold_index="decided"),
      "gold cost uses volatility of the fill day": both(gold_cost_vol="fill"),
      "gold book and brake start in 2010 instead of July 2015": both(gold_start=S("2010-01-04")),
      "T-bill discount rate turned into a true yield": both(bill_yield=True),
      "T-bill rate used one day later": both(bill_lag=1),
      "with left-out costs, net Bitcoin size reset only": both(extra=True),
      "with left-out costs, hedged pair legs reset too": both(extra=True, reset_cost="legs"),
      "Bitcoin books start 21 July 2015 but index from 1 Oct 2015": both(start=S("2015-10-01"))}
    # warm-up history from another period: scattered Coinbase 2015H1 hours filled forward cannot serve; stated only
    x = e.mint(D); bill = e.bill_daily(D["tbill"], x.index, e.BASE)
    for wn, w in e.WINDOWS.items():
        n = 0.6 * x + 0.4 * (bill - 0.0025 / 365)
        s = e.stats(n, bill, w); R.setdefault("60/40 with T-bills less 0.25% a year", {})[wn] = {"60% MINT + 40%": [s["growth"], s["worst_fall"], s["sharpe"], s["sharpe_above_bills"]]}
    json.dump({"headline": H, "readings [growth, worst fall, Sharpe, Sharpe above bills]": R}, open(out, "w"), indent=1)
    for k, t in H.items():
        print(k)
        for n, s in t.items(): print(f"  {n:58s} {s['growth']:6.2f} {s['worst_fall']:7.2f} {s['sharpe']:.2f} {s['sharpe_above_bills']:.2f} +-{s['growth_error_91d']}")
    for k, v in R.items(): print(k, {a: list(b.values()) for a, b in v.items()})

if __name__ == "__main__": run(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'gcf')
