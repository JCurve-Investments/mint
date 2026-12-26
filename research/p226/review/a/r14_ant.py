"""ANT-GAP: every bet at a fixed share of the account, own profit maths on the old builder's events."""
import warnings; warnings.filterwarnings("ignore")
from own import *
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"/tmp/work/early/antrun/research/hybrid/anticipation"); import ant1 as A
ev,_=A.build(); O=[]; lead=[]
for e in ev:
    if e["type"]=="FOMC" or not e.get("K") or e.get("N") is None: continue
    gap=e["N"]-e["K"]["med"]; c=[]
    if gap==0: continue
    for m in e["markets"]:
        if m["floor"] is None or m["type"] not in (None,"greater"): continue
        k=[x for x in m["candles"] if x[0]<=int(e["tau"].timestamp())]
        if not k: continue
        b,a=A.px01(k[-1][1]),A.px01(k[-1][2])
        if a is None or b is None or not 0<a<1 or a-b>.2: continue
        c.append((abs((a+b)/2-.5),b,a,m["result"]=="yes",int(e["tau"].timestamp())-k[-1][0]))
    if not c: continue
    _,b,a,yes,age=min(c); buy=gap>0; p=a if buy else 1-b; win=yes==buy; fee=.07*p*(1-p); O.append((pd.Timestamp(e["rdate"]),e["type"],win/(p+fee)-1,win/(p+2*fee)-1,p,a-b)); lead.append((e["rel"]-e["tau"]).total_seconds()/3600 if hasattr(e["rel"],"timestamp") else np.nan)
t=pd.DataFrame(O,columns="d type r r2 price gapba".split()); print("bets",len(t),"mean %.1f%% (%.1f)"%(100*t.r.mean(),100*t.r.std()/len(t)**.5),"price",round(t.price.mean(),2),"spread",round(t.gapba.mean(),3),"hours before",set(np.round(lead,1))); print(t.groupby("type").r.agg(["size","mean"]).round(2).to_dict())
M=mint().best["2022-01-01":]
for f in (.01,.02,.05):
    for lab,k in (("",t.r),("fees x2",t.r2)): s=(f*k).groupby(t.d).sum().reindex(M.index).fillna(0); show(f"ANT-GAP {f:.0%} of the account a bet {lab}",M,M+s)
s=(t.r).groupby(t.d).sum().reindex(M.index).fillna(0); f=.2*M.std()/s.std(); print("share a bet that gives exactly 20%% of risk: %.1f%%"%(100*f)); show("ANT-GAP at 20% of MINT's risk",M,M+f*s); w=M.index>="2022-03-03"; show("   same, from 3 March 2022",M[w],(M+f*s)[w]); s2=(t.r2).groupby(t.d).sum().reindex(M.index).fillna(0); show("   fees x2",M,M+f*s2)
