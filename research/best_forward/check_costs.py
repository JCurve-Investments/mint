"""Checks the page's "after all identified costs" estimate (calc.js) against a separate pandas count on the same log.
The estimate charges what the FWD-V1 record leaves out, as listed in research/profit_audit: 0.4% a year gold fund fee, the cost of the daily resets
the record takes for free, and 0.27% of the Bitcoin half once for opening and closing the hedged holding. It never changes the record.
usage: check_costs.py <folder with log/ and data/>"""
import json, os, subprocess, sys
import pandas as pd
d = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
R = pd.read_csv(f"{d}/log/decisions.csv"); D = pd.read_csv(f"{d}/log/daily.csv", index_col="day"); R = R[R.model == "version 1"].copy(); R["day"] = R.decision_utc.str[:10]
for c in ("price", "held_weight"): R["was_" + c] = R.groupby("book")[c].shift(1)
R = R.dropna(subset=["was_price"]).query("reason != 'no new session'"); gold = R.book == "gold"
R["cost"] = gold.map({True: .5, False: .125}) * R.was_held_weight * (R.price / R.was_price - 1 - R.day.map(D.candidate)).abs() * (gold.map({True: .0032, False: .0008}) + .02 * R.volatility)
resets = R.groupby("day").cost.sum().reindex(D.index).fillna(0)
A = pd.read_csv(f"{d}/log/decisions.csv"); w = A[(A.model == "version 1") & (A.book == "gold")].assign(day=lambda x: x.decision_utc.str[:10]).groupby("day").held_weight.last().reindex(D.index).ffill().fillna(0)
hedge = pd.Series(0., D.index); hedge.iloc[0] = .00135; r = D.candidate - resets - w * .5 * .004 / 365 - hedge; e = 1e4 * (1 + r).cumprod(); top = e.cummax().clip(lower=1e4)
mine = dict(value=e.iloc[-1], dd=100 * (1 - e / top).max(), recorded=1e4 * (1 + D.candidate).prod()); yrs = len(D) / 365
js = """const c=require(process.argv[1]),f=require('fs'),d=process.argv[2],t=x=>f.readFileSync(d+'/'+x,'utf8'),m=c.build(c.csv(t('log/decisions.csv')),c.csv(t('log/daily.csv')),JSON.parse(t('log/config.json')),JSON.parse(t('data/btc_6h.json')),JSON.parse(t('data/gold.json')));
console.log(JSON.stringify({value:m.results.est.value,dd:m.results.est.dd,recorded:m.results.best.value}))"""
page = json.loads(subprocess.run(["node", "-e", js, os.path.abspath(f"{HERE}/../../docs/paper/best/calc.js"), d], capture_output=True, text=True, check=True).stdout); bad = 0
for k, v in mine.items(): ok = abs(v - page[k]) < .01; bad += not ok; print(f"{k:9s} separate count {v:12.4f}  page {page[k]:12.4f}  {'ok' if ok else 'DIFFERENT'}")
print(f"a year, in points: rebalancing {100 * resets.sum() / yrs:.2f}, gold fund fee {100 * (w * .002 / 365).sum() / yrs:.2f}, hedge set-up once {100 * .00135:.3f}  ({len(D)} days)"); sys.exit(bad)
