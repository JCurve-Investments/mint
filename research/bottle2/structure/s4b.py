"""S4 after the exam: margin rule, interest effect, break-even borrow, link with E1"""
from s4 import *
def short2(r,L,G=1.,bor=.06,cost=.001,rf=None):
    ix=r.index; A,B=r.a.values,r.b.values; wk=np.asarray(ix.to_period('W-FRI').astype(str)); o=np.zeros(len(ix)); xa=xb=0.; new=True; gap=np.r_[1,np.diff(ix.values).astype('timedelta64[D]').astype(int)]; calls=0; req=.3*L
    for i in range(len(ix)):
        c=0.
        if new: t=min(G/2,.5/ (1.05*req)); c=cost*(abs(t-xa)+abs(t-xb)); xa=xb=t
        g=max(-xa*A[i]-xb*B[i]-bor*(xa+xb)*gap[i]/365-c,-1.); o[i]=g
        if g<=-1: break
        xa*=(1+A[i])/(1+g); xb*=(1+B[i])/(1+g); call=(xa+xb)*req>1; calls+=call; new=call or (i+1<len(ix) and wk[i+1]!=wk[i])
    return pd.Series(o,ix),calls
irx=Y('_IRX').c/100
for nm,PP in(('metals',DEV),('oil gas',EX)):
    for lab,kw in(('margin rule 6%',{}),('margin rule 3%',dict(bor=.03)),('half size 6%',dict(G=.5)),('margin rule no borrow no cost',dict(bor=0,cost=0))):
        Z={};n=0
        for p in PP: Z[p[:2]],c=short2(ret(p),p[3],**kw); n+=c
        m=pd.DataFrame(Z).mean(axis=1); print(nm,lab,desc(m,252),'margin calls',n,'worst pair fall',round(100*max((1-(1+z).cumprod()/(1+z).cumprod().cummax()).max() for z in Z.values()),0),'gold weak',cond(m,LG,252),'btc weak',cond(m,LB,252))
        if 'no borrow' in lab: b=m; 
    q=irx.reindex(b.index).ffill(); print(' break-even borrow a year (on value short):',f(blk(b,'M',252)),'| years with T-bill <1%:',f(blk(b[q<.01],'M',252)),' T-bill >3%:',f(blk(b[q>.03],'M',252)))
    m=pd.DataFrame({p[:2]:short2(ret(p),p[3])[0] for p in PP}).mean(axis=1); 
    for a,L in(('gold half',LG),('Bitcoin half',LB)): z=pd.concat([m.resample('ME').sum(),(L.e1-L.tb).resample('ME').sum()],axis=1).dropna(); print(' monthly link with E1',a,round(z.corr().iloc[0,1],2))
