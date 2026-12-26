"""Ledger checks; error of the same-typical-fall gain with the size solved again in every history; idle cash left over; tail reliance."""
from base4 import *; O={}
M=world(.03); w2=W(M); base=go(M,w2)
z=dict(mult=0.,ffee=0.,gfee=0.,bor=0.); import copy
N=copy.copy(M); N.h1=(np.full_like(M.h1[0],100.),np.full_like(M.h1[1],100.),np.full_like(M.h1[2],100.)); N.pg=np.ones(M.n); N.ir=np.zeros(M.n); N.fund=np.zeros(M.n); a=go(N,w2,k=kd0*0,**z); O['flat free world, value off by']=float(np.abs(a.E-1).max())
s=base; O['places add up to the account, largest gap']=float((s.tbills+s.crash+s.dollars+s.coins_ex+s.coins_keep+s.contract*0+s.gold-s.E).abs().max())
c=2200; N=copy.copy(M); N.p6=M.p6.copy(); N.p6[4*c:]*=2; N.h1=tuple(np.r_[x[:24*c],2*x[24*c:]] for x in M.h1); b=go(N,W(N)); O['later prices doubled: earlier rows move by']=float(np.abs(b.E.values[:c]-base.E.values[:c]).max())
N=copy.copy(M); h=M.h1[1].copy(); dd_=int(np.flatnonzero((base.contract/base.E).values<-.37)[50]); h[24*dd_+5]*=2.6; N.h1=(M.h1[0],h,M.h1[2]); O['planted hour x2.6: closings']=float(go(N,w2).closed.iloc[-1])
D=pd.read_csv(OUT4+'daily.csv',index_col=0,parse_dates=True)[A:Z]; t=D['T-bills'].values; x=D['candidate corrected, 3% funding'].values; g=np.random.default_rng(1); n=len(x); JO=cb(n,150,seed=5)
def solve_(xx,yy,tt,J):
    T0=np.median(mdd(xx[J])); lo,hi=.4,2.
    for _ in range(10): m=(lo+hi)/2; f=np.median(mdd((tt+m*(yy-tt))[J])); lo,hi=(m,hi) if f<T0 else (lo,m)
    k=(lo+hi)/2; return 100*float(cagr(xx)-cagr(tt+k*(yy-tt)))
JI=cb(n,200,seed=9)
for nm in('without both (refined Best MINT, version 2)','constant smaller Bitcoin size, no rule, with crash orders','without crash orders'):
    v=np.array([solve_(x[j],D[nm].values[j],t[j],JI) for j in JO]); O['same typical fall, size solved again: '+nm]=dict(gain=solve_(x,D[nm].values,t,JI),error=float(v.std()),range90=[float(q) for q in np.quantile(v,[.05,.95])],share_above_0=float((v>0).mean()))
R,h=go(M,w2,hours=True); h=h[A:Z+' 23:00']; f=(h.tbills+h.crash+h.dollars.clip(upper=0)); O['idle beyond the tenth: mean, lowest, share of hours with a second tenth']=[100*float(f.mean()-.1),100*float(f.min()-.1),float((f>.21).mean())]
save4('a8_checks',O); [print(k,clean(v)) for k,v in O.items()]
