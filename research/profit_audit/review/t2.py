import re
src=open('acct.py').read()
def variant(kind):
    s=src
    if kind!="sep": s=s.replace("real=0., lots=[]))","real=0., lots=(L[0]['lots'] if L and s['a']=='btc' and L[0]['a']=='btc' else [])))")
    if kind=="avg": s=s.replace("            s[\"real\"] += r; s[\"u\"] = tgt","            if a=='btc' and len(s['lots'])>1:\n                Z=s['lots']; U=sum(z[0] for z in Z); P_=sum(z[0]*z[1] for z in Z)/U; F_=sum(z[3]*abs(z[0]/z[4]) for z in Z); Z[:]=[[U,P_,Z[0][2],F_,U]]\n            s[\"real\"] += r; s[\"u\"] = tgt")
    n={}; exec(s,n); return n
from runs import *
import tax as T0
tsrc=open('tax.py').read()
fixed=tsrc.replace("        if s<0: st[\"gl\"]-=s; s=0","        if l>0 and st['gl']>0: k=min(l,st['gl']); l-=k; st['gl']-=k\n        if s<0: st[\"gl\"]-=s; s=0")
assert fixed!=tsrc
N2={"__name__":"x"}; exec(fixed,N2)
for goldfix,mk in ((0,T0.make),(1,N2["make"])):
  for kind in ("sep","pool","avg"):
    n=variant(kind); led=n["ledger"]
    for k in ("S1","S1net","S2"):
        f,st=mk(k)
        def g(ev,L,p,w,T):
            if L is not None:
                seen=set(); M=[]
                for s in L:
                    M.append(dict(s,lots=[] if id(s["lots"]) in seen else s["lots"])); seen.add(id(s["lots"]))
                L=M
            return f(ev,L,p,w,T)
        r=led(STRAT[BEST],c=AUD,tax=g,orders=False); d=r["daily"].copy(); x=r["taxes"]; ret=d.pct_change().fillna(0)
        for t,v in x:
            t=pd.Timestamp(t); i=d.index.get_loc(t); 
            if i: ret.iloc[i]=(d.iloc[i]+v)/d.iloc[i-1]-1
        e=(1+ret).cumprod(); print("goldfix",goldfix,kind,k,"post %.2f end %.0f tax %.0f dd %.1f dd ex-payments %.1f"%(r["stats"]["cagr"],r["end"],r["tax"],r["stats"]["maxdd"],100*(e/e.cummax()-1).min()))
        if kind=="sep" and not goldfix: print("   ",[(a,round(b)) for a,b in x]); print("   ",[(o["year_end"][:4],o["btc_net"],o["btc_wins"],o["gold"]) for o in st["out"]])
        if kind=="sep": 
            # hedge spot wins on after-tax account
            m=d.resample("MS").first(); p=PX.reindex(m.index,method="ffill"); u=.375*m/p; lots=[]; W=0; net=0; pv=0.
            for t,xx in list(u.items())+[(pd.Timestamp("2025-06-27"),0.)]:
                px=PX.asof(t); dd=xx-pv; pv=xx
                if dd>0: lots.append([dd,px]); continue
                dd=-dd
                while dd>1e-12 and lots:
                    q=min(dd,lots[0][0]); W+=q*max(px-lots[0][1],0); lots[0][0]-=q; dd-=q
                    if lots[0][0]<1e-12: lots.pop(0)
            print("    hedge spot tax on after-tax account %.0f"%(.312*W))
        if kind=="sep" and k=="S2" and goldfix:
            r=led(STRAT[BEST],c=AUD,tax=g,orders=False,rebalance=None); 
X=pd.read_parquet("/tmp/audit/engine_series.parquet"); w=pd.concat([B[f"new{h}"].dropna().rename(h).pipe(lambda s:s.set_axis(s.index.normalize())) for h in (0,6,12,18)],axis=1).mean(axis=1)
a=slice("2020-01-01","2025-06-26"); print("engine carry arith",36500*X.carry[a].mean(),"-(w-.75)*3%-1%:",(-(w[a].mean()-.75)*3-1),"btc arith",36500*X.btc[a].mean())
import freq
n,O=freq.run(("b",(0,6,12,18),24,30,.2)); print(O["2020"]["gross"],O["2020"]["cost"],O["2020"]["net1"])
