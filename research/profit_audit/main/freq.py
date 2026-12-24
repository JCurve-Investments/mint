"""Does trading more pay? Bitcoin half on hourly prices; gold half and funding book held as in best MINT. Descriptive, nothing is adopted."""
from runs import *
from multiprocessing import Pool
X=pd.read_parquet(f"{A}/engine_series.parquet"); gold=X.gold.shift(-1).fillna(0); LH=np.log(H1)
def book(h0,step,look,band,cap=.85,skip=None):
    """One book deciding every `step` hours from hour h0. Returns hourly weight held (after each decision) and traded amount, vol."""
    ix=H1.index; q=H1[((ix-ix[0].normalize())//pd.Timedelta(hours=1))%step==h0%step] if step<24 else H1[ix.hour==h0]; p=q.values; m=int(look*24/step); r=np.r_[0,p[1:]/p[:-1]-1]; lam=.5**(step/480); on=np.zeros(len(p)); on[m:]=p[m:]>p[:-m]
    v=np.nan; h=0.; eq=pk=1.; W=np.zeros(len(p)); T=np.zeros(len(p)); S=np.zeros(len(p))
    for i in range(1,len(p)):
        eq*=1+h*r[i]; pk=max(pk,eq); v=r[i]**2 if v!=v else lam*v+(1-lam)*r[i]**2; sd=(v*24/step)**.5; w=min(on[i]*min(.4/(sd*365**.5),1)*(.5 if eq<.85*pk else 1),cap); n=w if abs(w-h)>band or (w==0 and h>0) else h; T[i]=abs(n-h); h=n; W[i]=h; S[i]=sd
    return pd.Series(W,q.index),pd.Series(T,q.index),pd.Series(S,q.index),q
def run(a):
    name,hs,step,look,band=a; g=c=t=f=n=0
    for h in hs:
        W,T,S,q=book(h,step,look,band); w=W.reindex(H1.index).ffill().shift(1).fillna(0); ref=q.reindex(H1.index).ffill().shift(1); g=g+w*H1.diff()/ref; c=c+(T*(.0008+.02*S)).reindex(H1.index).fillna(0); t=t+T.reindex(H1.index).fillna(0); f=f+w*.03/8760; n=n+(T>0).astype(float).reindex(H1.index).fillna(0)
    k=len(hs); day=(H1.index-pd.Timedelta(hours=1)).normalize(); D=pd.DataFrame(dict(g=g/k,c=c/k,t=t/k,f=f/k,n=n)).groupby(day).sum(); O={}
    for a_,b_ in (("2020-01-01","2025-06-26"),("2016-01-01","2025-06-30")):
        d=D[a_:b_]; y=len(d)/365; o=dict(orders=d.n.sum()/y,turnover=d.t.sum()/y,gross=36500*(d.g-d.f).mean(),cost=36500*d.c.mean())
        for m in (1,2,3): x=.5*(d.g-d.f-m*d.c)+.5*gold.reindex(d.index).fillna(0)+.5*X.carry.reindex(d.index).fillna(0); s=STATS(x.values); o[f"net{m}"]=36500*(d.g-d.f-m*d.c).mean(); o[f"acct{m}"]=s["cagr"]; o[f"sh{m}"]=s["sharpe"]; o[f"dd{m}"]=s["maxdd"]
        z=(d.g-d.f-d.c); mo=H1.resample("MS").first().pct_change().shift(-1)[a_:b_]; top=mo.nlargest(12).index; o["caught_best12"]=100*float(z[d.index.to_period("M").isin(top.to_period("M"))].sum()/mo[top].sum()); O[a_[:4]]=o
    return name,O
Q=[(f"four parts, band {b}",(0,6,12,18),24,30,b) for b in (0.,.05,.1,.2,.3)]+[(f"one a day at {h:02d}",(h,),24,30,.2) for h in (0,6,12,18)]+[("eight parts, every 3 hours",range(0,24,3),24,30,.2),("24 parts, every hour",range(24),24,30,.2)]+[(f"one book checking every {s} h",(0,),s,30,.2) for s in (12,6,1)]+[(f"four parts, {l}-day trend",(0,6,12,18),24,l,.2) for l in (5,10,20,60,90)]
if __name__=="__main__":
    with Pool(4) as p: R=dict(p.map(run,Q,chunksize=1))
    json.dump(R,open("freq.json","w"),indent=1)
    for w in ("2020","2016"):
        print(w); b=R["four parts, band 0.2"][w]
        for n,o in R.items(): o=o[w]; print(f"{n:32s} orders {o['orders']:6.0f} turn {o['turnover']:6.1f} gross {o['gross']:5.1f} cost {o['cost']:5.2f} net {o['net1']:5.1f} | acct x1 {o['acct1']:.1f} x2 {o['acct2']:.1f} x3 {o['acct3']:.1f} sh {o['sh1']:.2f} dd {o['dd1']:.1f} | best12 {o['caught_best12']:.0f}% | extra cost {o['cost']-b['cost']:+.2f} extra gross {o['gross']-b['gross']:+.1f}")
