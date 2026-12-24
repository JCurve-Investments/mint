"""Reproduce the audit's headline numbers with its own ledger."""
import runs,tax,json
from runs import *
L=lambda **k: ledger(STRAT[BEST],carry=k.pop("carry",True),orders=False,**k)
def p(n,r,w): print(f"{n:34s} {r['stats']['cagr']:.2f} sh {r['stats']['sharpe']:.2f} dd {r['stats']['maxdd']:.1f} end {r['end']:.0f} | audit {w}"); O[n]=[r['stats']['cagr'],r['stats']['sharpe'],r['stats']['maxdd'],r['end'],w]
O={}
p("monthly, omitted costs",L(c=AUD),"25.71 / 1.63 / -11.1 / 35022")
p("daily, omitted costs",L(c=AUD,rebalance="D"),"25.06 / 1.64 / -11.2 / 34042")
p("daily, omitted, 1h late",L(c=AUD,rebalance="D",delay=1),"24.76 / 1.63 / -11.4 / 33600")
p("gross, no hedge",L(carry=False,mult=0.,c=dict(f_long=0,f_short=0,upkeep=0,tb=0)),"gross 26.98 (table)")
p("real funding",L(c=dict(real=1.)),"27.02 / 1.70")
p("no hedge",L(carry=False,c=AUD),"24.9")
for k,w in (("S1","14.5 / 20952"),("S1net","17.7 / 24483"),("S2","18.1 / 24853")):
    f,st=tax.make(k); p("no hedge, after tax "+k,L(carry=False,c=AUD,tax=f),w)
json.dump(O,open('/tmp/work/taxcost/headline.json','w'),default=float)
