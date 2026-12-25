"""B5: rule R3 on Polymarket."""
import numpy as np,pandas as pd,json
from numba import njit
import eng
z=np.load(eng.MY+'poly_use.npz');g,ts,p,n,y=[z[c] for c in('g','ts','p','n','y')];p=np.round(p,4);k=(n>0)&(p>0)&(p<100);g,ts,p,n,y=[x[k] for x in(g,ts,p,n,y)];st=np.searchsorted(g,np.arange(g.max()+2))
@njit
def r3(st,ts,p,n,y):
    O=[]
    for i in range(len(st)-1):
        a,b=st[i],st[i+1]
        for s in(0,1):          # s=1: buyer of the first outcome pays, our bid is on the second
            for x in range(a,b):
                q=p[x] if s else 100-p[x]
                if ts[x]>=ts[a]+60 and y[x]==(s==1) and q>98+1e-6:
                    m=ts[x]//60;v=0.;v0=0.;vv=0.;e=x
                    while e<b and ts[e]//60==m:
                        qq=p[e] if s else 100-p[e]
                        if y[e]==(s==1) and qq>98+1e-6:
                            v+=n[e]
                            if ts[e]<ts[x]+1: v0+=n[e]
                        e+=1
                    z=x-1
                    while z>a and ts[z]>=ts[x]-1 and y[z]==y[x]: z-=1
                    pre=p[z] if s else 100-p[z];O.append((i,s,ts[x],q,v,v0,pre));break
    return O
f=pd.DataFrame(r3(st,ts,p,n,y),columns='g s t0 px v v0 pre'.split());m=pd.read_parquet('/home/user/w/data/r3/bids/poly/markets2.parquet');i=f.g.values
f['event']=m.event.values[i];f['v1']=m.v.values[i];f['won']=np.where(f.s==1,1-f.v1,f.v1);f['pnl']=100*f.won-2;f['day']=m.settled.values[i].astype('datetime64[D]').astype(str);out={}
def L(l,r,s):
    a=max(eng.cl(r.pnl,r.day),eng.cl(r.pnl,r.event),key=lambda q:q[1]);b=max(eng.cl(r.pnl,r.day,s),eng.cl(r.pnl,r.event,s),key=lambda q:q[1]);d=(s*r.pnl/100).groupby(r.day).sum();out[l]=dict(n=len(r),events=int(r.event.nunique()),count=round(a[0],2),se=round(a[1],2),size=round(b[0],2),size_se=round(b[1],2),usd=round(d.sum()),less5=round(d.sum()-d.nlargest(5).sum()));print(l,out[l])
L('R3 cap 100',f,np.minimum(100,.5*f.v));L('one cent worse',f.assign(pnl=f.pnl-1),np.minimum(100,.5*f.v));L('first second, cap 1000',f,np.minimum(1000,.5*f.v0));j=f.pre<=78
L('jump over 20',f[j],np.minimum(100,.5*f.v[j]));L('no jump',f[~j],np.minimum(100,.5*f.v[~j]))
for a,r in f.groupby(pd.to_datetime(f.t0,unit='s').dt.year): L(str(a),r,np.minimum(100,.5*r.v))
r=f[f.t0>=1719792000];L('year to June 2025',r,np.minimum(100,.5*r.v));json.dump(out,open('out/poly_r3.json','w'),indent=1,default=float)
