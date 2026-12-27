"""Realism measures, one three-year span at a time (200 days of warm-up before it). Real data stop at 30 June 2025."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/academy')
import numpy as np,pandas as pd,base,gen
from gen import hR,hH,hL,hG,hS,RD,W0,LT,N3
from numba import njit
@njit(cache=True)
def zig(c,l):
    out=[]; hi=lo=c[0]; ih=il=0; d=0; piv=0
    for i in range(len(c)):
        if d>=0 and c[i]>hi: hi=c[i]; ih=i
        if d<=0 and c[i]<lo: lo=c[i]; il=i
        if d>=0 and hi-c[i]>l:
            if d>0: out.append(float(ih-piv))
            piv=ih; d=-1; lo=c[i]; il=i
        elif d<=0 and c[i]-lo>l:
            if d<0: out.append(-float(il-piv))
            piv=il; d=1; hi=c[i]; ih=i
    return out
def st(b,g,s,hr=None):
    c=np.r_[0,np.cumsum(b)]; P=np.exp(c-c.max()); n=len(b); cs=np.r_[0,np.cumsum(P)]; i=np.arange(200,n); m=(cs[i+1]-cs[i-199])/200
    sig=c[i]>c[i-30]; ab=P[i]>=m; x=np.expm1(b[i]); y=b[200:]; z=y-y.mean(); u=np.abs(y); u=np.minimum(u,.2); ac=lambda q,k:np.corrcoef(q[:-k],q[k:])[0,1]; d=c[200:]; m30=d[30:]-d[:-30]; k=len(y)//7*7; B=y[:k].reshape(-1,7).sum(1); G=g[200:][:k].reshape(-1,7).sum(1); L=np.array(zig(d,np.log(4/3))+[np.nan]); f=lambda q:x[q].mean()*36500 if q.sum()>20 else np.nan; med=lambda q:np.median(q) if len(q) else np.nan
    pos=np.where(sig,x,0); fl=np.flatnonzero(sig[1:]&~sig[:-1]); gs=g[200:][s[200:]]
    return {'swing %':100*y.std()*365**.5,'kurtosis':(z**4).mean()/z.var()**2-3,'worst day %':100*np.expm1(y.min()),'best day %':100*np.expm1(y.max()),'days beyond 10%, a year':(u>.1).mean()*365,'memory 1-20':np.mean([ac(u,j) for j in range(1,21)]),'memory 40-60':np.mean([ac(u,j) for j in range(40,61,2)]),'link of moves, lag 1':ac(y,1),'variance ratio 30':m30.var()/(30*y.var()),
      'hold pace %/y (log)':y.mean()*36500,'signal on %':100*sig.mean(),'pace on %':f(sig),'pace off %':f(~sig),'on above 200 %':f(sig&ab),'on under 200 %':f(sig&~ab),'share on&under %':100*(sig&~ab).mean(),'above 200 %':100*ab.mean(),'trend Sharpe':pos.mean()/pos.std()*365**.5,'entries a year':len(fl)/n*365,'up leg days':med(L[L>0]),'down leg days':-med(-L[L<0]) if (L<0).any() else np.nan,'leg spread (sd/mean)':np.nanstd(np.abs(L))/np.nanmean(np.abs(L)),'weekly gold link':np.corrcoef(B,G)[0,1],'gold pace % (log)':g[200:].mean()*36500,'gold swing %':100*gs.std()*252**.5}|({} if hr is None else {'hour kurtosis':((hr-hr.mean())**4).mean()/hr.var()**2-3})
def real():
    b=hR.sum(1); a=RD.get_loc(pd.Timestamp('2016-01-31')); assert RD[-1]<pd.Timestamp('2025-07-01'); a=max(a,200)
    z=pd.DataFrame([st(b[i-200:i+N3],hG[i-200:i+N3],hS[i-200:i+N3],hR[i:i+N3].ravel()) for i in range(a,len(b)-N3+1,45)]); full=st(b[a-200:],hG[a-200:],hS[a-200:],hR[a:].ravel()); return z,full
if __name__=='__main__': z,f=real(); print(pd.DataFrame({'full':f,'lo':z.min(),'med':z.median(),'mean':z.mean(),'hi':z.max()}).round(2).to_string()); r=gen.RES-gen.REAL.ir; print('res',r[gen.a0:].mean()*365,r[gen.a0:].std(),np.corrcoef(r[gen.a0:-1],r[gen.a0+1:])[0,1]); v=hR**2; print((v.mean(0)**.5).round(4)); kd=gen.REAL.kd[gen.a0:]; print('kd a year',kd.mean()*365,(gen.REAL.km[gen.a0:]<0).mean(),np.sort(gen.REAL.km)[:5],np.sort(kd)[:5])
