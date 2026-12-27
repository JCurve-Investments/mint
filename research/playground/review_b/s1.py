"""S1 (signal flips only beyond half a day's swing) and F1 on other markets, with and without costs, own code."""
from other import *
@njit(cache=True)
def hyst(m,V,z):
    s=np.zeros(len(m)); on=False
    for i in range(len(m)):
        if V[i]>0: on=True if m[i]>z*V[i] else False if m[i]<-z*V[i] else on
        s[i]=on
    return s
@njit(cache=True)
def bk(q,sg,V,ppy,tgt):
    n=len(q); H=np.zeros(n); e=pk=1.; h=0.; pb=pm=1.; cs=np.zeros(n+1)
    for i in range(n):
        cs[i+1]=cs[i]+q[i]
        if i: e*=1+h*(q[i]/q[i-1]-1); pk=max(pk,e)
        if i<30: continue
        b=.5 if e<.85*pk else 1.; t=.5 if i>=199 and q[i]<(cs[i+1]-cs[i-199])/200 else 1.; w=min(min(tgt/(V[i]*ppy**.5),1.)*b*t,.85) if sg[i]>0 and V[i]>0 else 0.
        if abs(w-h)>.2 or (w==0 and h>0) or (h==0 and w>0) or b!=pb or t!=pm: h=w
        pb=b; pm=t; H[i]=h
    return H
for kd in('coins','others'):
    for cost in(1.,0.):
        D={}
        for (a,m),(s,ppy,t) in mk.items():
            if a!=kd: continue
            p=s.values.astype(float); V=book(p,30,False,False,.15,True,True)[1]; mo=np.r_[np.zeros(30),p[30:]/p[:-30]-1]; x=np.clip(np.r_[0,np.diff(p)/p[:-1]],-.95,3); y=[]
            for z in(0.,.5): H=bk(p,hyst(mo,V,z),V,ppy,t); y.append(np.r_[0,H[:-1]]*x-cost*np.abs(np.diff(np.r_[0,H]))*(.0008+.02*V))
            if y[0].std()==0: continue
            D[m]=pd.Series((y[1]/y[1].std()-y[0]/y[0].std())*ppy**.5,s.index)
        d=pd.DataFrame(D).sort_index().mean(axis=1).values; print('S1',kd,'cost',cost,'gain',d.mean().round(4),'err',d[cb(len(d),1000,91)].mean(1).std().round(4))
