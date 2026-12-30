"""PLAN, written before any result. Protections (two per asset, one setting each, no tuning):
 Bitcoin A 'usual swing': size by the larger of the 20-day swing and the median swing of the last year. Aim: calm before a shock.
 Bitcoin B 'no-progress half': half size while the 90-day path efficiency (net move / sum of daily moves) is under .10. Aim: false starts, no trend.
 Gold A 'usual swing': same.  Gold B 'five pairs': 30/120, 40/160, 50/200, 60/240, 75/300 averaged in place of 50/200. Aim: one single switch.
Judge: return minus the return of a cash/E1 blend with the same median three-year fall. Errors by h (worlds) or by quarter (real)."""
import sys; sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/engines/adversary']
from spec import *; import real,adv6,time
def e1(W,var=''):
    a=W['asset']; k=PPD[a]; p=W['p'][:-1]; n=len(p); O=np.zeros(n); V=np.full(n,np.nan); d=1. if a=='btc' else 252/365; r=lambda x:max(2,int(round(x*d)))
    for h in range(k):
        q=p[h::k].copy(); v=evol(q); vv=np.fmax(v,1e-5); m=mean(q,r(200)); V[h::k]=v; s=vv
        if var=='A': s=np.fmax(vv,pd.Series(v).rolling(int(YR[a]),min_periods=60).median().fillna(0).values)
        w0=np.minimum(TGT[a]/(s*YR[a]**.5),1.); w0[np.isnan(v)]=np.nan
        if a=='btc':
            lo=np.where(m==m,np.where(q<m,1,2),0); f=[soft(mv(q,vv,r(L))) for L in(20,25,30,35,40)]
            if var=='B': c=pd.Series(np.abs(np.diff(q,prepend=q[0]))).rolling(90).sum().values; e=np.ones(len(q)); e[90:]=np.abs(q[90:]-q[:-90])/np.maximum(c[90:],1e-9); w0=w0*np.where(e<.10,.5,1.)
            L=[book(q,x,w0,lo,.15) for x in f]
        else:
            pr=[(50,200)] if var!='B' else [(30,120),(40,160),(50,200),(60,240),(75,300)]; L=[book(q,np.where(mean(q,r(x))>mean(q,r(y)),1.,0.),w0,np.zeros(len(q),int),.15) for x,y in pr]
        O+=np.repeat(np.r_[0.,np.mean(L,0)],k)[k-h:][:n]
    return O/k,np.nan_to_num(V,nan=.03 if a=='btc' else .01)
def cash(W): k=PPD[W['asset']]; n=len(W['p'])-1; return day(np.repeat(W['ir'],k)[:n]/(YR[W['asset']]*k),k)
def ret(W,var=''): w,V=e1(W,var); return one(W,w,V)[0][W['S0']:]
lg=lambda x,yr:100*np.log1p(np.clip(x,-.95,None)).mean()*yr
q=lambda x,z:float(np.percentile(x,z))
