"""Own realism check: real (Oct 2015 - 30 Jun 2025) against training worlds and hidden bank. 3-year windows for all."""
import sys; sys.dont_write_bytecode=True
sys.path[:0]=['/home/user/mint/research/academy','/home/user/mint/research/academy/hidden_bank']
import numpy as np,pandas as pd,base,gen,worlds,bank
from gen import hR,hG,hS,RD,W0,LT,N3
assert RD[-1]<pd.Timestamp('2025-07-01'); p=max(RD.get_loc(pd.Timestamp('2015-10-01')),200); print('real from',RD[p].date(),'to',RD[-1].date())
def zig(c,th=.25):
    """leg lengths in days of moves of at least th between turning points"""
    lo=hi=0; d=0; piv=0; up=[];dn=[];l=np.log(1/(1-th))
    for i in range(len(c)):
        if d>=0 and c[i]>c[hi]: hi=i
        if d<=0 and c[i]<c[lo]: lo=i
        if d>=0 and c[hi]-c[i]>l:
            if d>0: up.append(hi-piv)
            piv=hi; d=-1; lo=i
        elif d<=0 and c[i]-c[lo]>l:
            if d<0: dn.append(lo-piv)
            piv=lo; d=1; hi=i
    return up,dn
def st(b,g,s,pre):
    """b,g daily logs incl. pre days of warm-up"""
    c=np.r_[0,np.cumsum(b)]; P=np.exp(c-c.max()); n=len(b); i=np.arange(max(pre,200),n); m=np.array([P[k-199:k+1].mean() for k in i]); sig=c[i]>c[i-30]; ab=P[i]>=m; x=np.expm1(b[i]); y=b[pre:]; z=y-y.mean(); u=np.abs(y); ac=lambda q,k:np.corrcoef(q[:-k],q[k:])[0,1]
    d=c[pre:]; m30=d[30:]-d[:-30]; 
    k=len(y)//7*7; B=y[:k].reshape(-1,7).sum(1); G=g[pre:][:k].reshape(-1,7).sum(1); U,D=zig(d); f=lambda q:x[q].mean()*36500 if q.sum()>20 else np.nan
    # deep recoveries: signal on, more than 20% under the average
    return {'swing':100*y.std()*365**.5,'kurt':(z**4).mean()/z.var()**2-3,'|r| ac 1-20':np.mean([ac(u,j) for j in range(1,21)]),'|r| ac 40-60':np.mean([ac(u,j) for j in range(40,61,4)]),'worst day':100*np.expm1(y.min()),'30d move then next 30d':np.corrcoef(m30[:-30],m30[30:])[0,1],'VR30':m30.var()/(30*y.var()),'wk link gold':np.corrcoef(B,G)[0,1],'Sharpe hold':y.mean()/y.std()*365**.5,'on, above 200 (%/yr)':f(sig&ab),'on, under 200 (%/yr)':f(sig&~ab),'off (%/yr)':f(~sig),'share on&under':100*(sig&~ab).mean(),'up leg med d':np.median(U) if U else np.nan,'down leg med d':np.median(D) if D else np.nan,'legs/yr':(len(U)+len(D))/(len(y)/365)}
b=hR.sum(1); R={}
z=pd.DataFrame([st(b[i-200:i+N3],hG[i-200:i+N3],hS,200) for i in range(p,len(b)-N3+1,60)]); R['real lo'],R['real med'],R['real hi']=z.min(),z.median(),z.max()
R['real full']=st(b[p-200:],hG[p-200:],hS,200)
nh=int(sys.argv[1]); F={}
def raw(w,g,h):
    keep={}; f=worlds.finish; worlds.finish=lambda o,x:keep.setdefault('o',o) and None or f(o,x)
    try: worlds.make(w,g,h,8001)
    finally: worlds.finish=f
    o=keep['o']; return st(o.r[W0-200:].sum(1),o.g[W0-200:],None,200)
rows=[]
for w in worlds.ALL:
    if worlds.FAM[w]=='adversarial' and w not in('false_dawn','rise_drains_cash'): n=max(nh//4,2)
    else: n=nh
    for g in(1,2):
        for h in range(n): rows.append(dict(bank='train',family=worlds.FAM[w],world=w,g=g)|raw(w,g,h))
for w in bank.WORLDS:
    for h in range(12 if nh>4 else 4): o,x=bank.history(w,h); rows.append(dict(bank='hidden',family=bank.INFO[w]['family'],world=w,g=0)|st(o.r[W0-200:].sum(1),o.g[W0-200:],None,200))
D=pd.DataFrame(rows); D.to_csv('realism_b.csv',index=False,float_format='%.4g'); K=[c for c in D if c not in('bank','family','world','g')]
for (bk,g),q in D[D.world=='neutral'].groupby(['bank','g']): R[f'{bk} neutral g{g}']=q[K].median()
for bk,q in D.groupby('bank'): R[f'{bk} all']=q.groupby(['family','world'])[K].median().groupby('family').median().mean()
pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',200); print(pd.DataFrame(R).round(2).to_string())
W=D.groupby(['bank','family','world'],sort=False)[K].median(); print(W.round(2).to_string())
