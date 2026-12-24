"""CARRY-K1K4 rebuilt: carry between spot and perpetual, 75% of the sleeve, cost-aware switching, resting orders filled a day later, T-bills when out."""
from own import *
M=mint(); T=tb(); LOW=.3541951600275804; S0="2020-07-01"
f=pd.read_parquet(f"{RAW}/income/funding.parquet"); f=f[f.s=="BTCUSDT"]; u=pd.to_datetime(f.t,unit="s"); A=f.groupby(u.dt.normalize()).f.sum().reindex(pd.date_range("2020-01-01",END-D)).fillna(0)
pp=pd.read_parquet(f"{RAW}/income/perp.parquet"); pp=pp[pp.s=="BTCUSDT"].set_index("date").c.reindex(A.index).ffill(); sp=pd.read_parquet(f"{RAW}/income/coins.parquet"); sp=sp[sp.s=="BTCUSDT"].set_index("date").c.reindex(A.index).ffill(); t=T.reindex(A.index)
def sleeve(low,cm=1.,cashshare=1.,hair=.0025,cost=(.0025,.0002)):
    f=(A*low).values; s,p=sp.values,pp.values; c=(cost[0]+cost[1])*cm; lam=.5**(1/7); ew=f[0]; on=False; want=None; E=1.; q=0.; o=np.zeros(len(f)); inn=np.zeros(len(f)); st=np.flatnonzero(A.index>=S0)[0]
    for i in range(1,len(f)):
        ew=lam*ew+(1-lam)*f[i-1]
        if i<st: continue
        state=on if want is None else want; go=(ew*30>2*c) if not state else not (ew*30<-c)
        ex=on if want is None else want; want=go if go!=ex else None; cost_=0.; traded=False
        if ex!=on:
            traded=True
            if ex: q=.75*E/s[i-1]
            cost_+=q*s[i-1]*c; on=ex
            if not on: q=0.
        elif on and abs(q*s[i-1]/(.75*E)-1)>.1: n=.75*E/s[i-1]; cost_+=abs(n-q)*s[i-1]*c; q=n
        g=q*((s[i]-s[i-1])-(p[i]-p[i-1]))+q*p[i-1]*f[i] if on else (0. if traded else E*cashshare*max(0,t.iloc[i]-hair/365))
        o[i]=(E+g-cost_)/E-1; E*=1+o[i]; inn[i]=on
    return pd.Series(o,A.index)[S0:],inn[st:].mean()
import re
src=open("/tmp/work/income/src/ee9/research/hybrid/carry/carry2.py").read(); print(re.findall(r"^H_IN.*|^H_OUT.*",src,re.M))
b=M.best[S0:]; mine=lambda l:(.75*A*l-.01/365)[S0:]
for nm,l,B0 in (("safety",LOW,b),("paid",1.,b+.5*.75*A[S0:]*(1-LOW))):
    for lab,kw in (("as built",{}),("doubled costs",dict(cm=2.)),("T-bills on .75 only",dict(cashshare=.75)),("no cash interest",dict(cashshare=0.))):
        s,i=sleeve(l,**kw); show(f"K1K4 {nm} {lab} (in {i:.2f})",B0,B0+.5*(s-mine(l)))
