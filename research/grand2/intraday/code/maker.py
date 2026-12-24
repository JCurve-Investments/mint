"""Resting-order execution on 5m bars. Order priced off the close of bar t+1, live from bar t+2 to the next decision; filled only when low < limit (buy) or high > limit (sell), strictly."""
import numpy as np,numba as nb
from strat import *
from core import load
@nb.njit(cache=True)
def msim(tgt,band,C,Hi,Lo,tot,rr,live,half,off,mk,tk,w0,Tc,step,taker_after,can,urgent):
    """tgt K x N; arrays T x N; off: limit distance beyond half spread (fraction). taker_after: bars after which the rest is taken (0 = never). urgent: |gap| above urgent x band trades as taker at once"""
    K,N=tgt.shape;T=C.shape[0];w=w0.copy();g=np.zeros(K);c=np.zeros(K);to=np.zeros(K);gr=np.zeros(K);post=0.;fill=0.;tkv=0.;PN=np.zeros((K,N),np.float32);W=np.zeros((K,N),np.float32);X=np.zeros((K,N),np.float32)
    nd=(T-Tc)//288+1
    for k in range(K):
        t=Tc-1+step*k+1            # price reference bar (one bar after the decision)
        e=min(t+step,T-1)
        for i in range(N):
            d=tgt[k,i]-w[i];x=0.
            if can[k,i] and d==d and abs(d)>band[i]: x=d-band[i] if d>0 else d+band[i]
            lim=C[t,i]*(1-half[i]-off) if x>0 else C[t,i]*(1+half[i]+off)
            if x!=0. and urgent>0 and abs(d)>urgent*band[i]:
                w[i]+=x;c[k]+=abs(x)*(tk+half[i]);to[k]+=abs(x);tkv+=abs(x);x=0.
            if x!=0.: post+=abs(x)
            for b in range(t+1,e+1):
                g[k]+=w[i]*tot[b,i];PN[k,i]+=w[i]*tot[b,i];w[i]*=1+rr[b,i]
                if x!=0. and live[b,i]:
                    if (x>0 and Lo[b,i]<lim) or (x<0 and Hi[b,i]>lim):
                        w[i]+=x*C[b,i]/lim;g[k]+=x*(C[b,i]/lim-1);c[k]+=abs(x)*mk;PN[k,i]+=x*(C[b,i]/lim-1)-abs(x)*mk;X[k,i]+=abs(x);to[k]+=abs(x);fill+=abs(x);x=0.
                    elif taker_after>0 and b-t>=taker_after:
                        w[i]+=x;c[k]+=abs(x)*(tk+half[i]);to[k]+=abs(x);tkv+=abs(x);x=0.
            gr[k]+=abs(w[i]);W[k,i]=w[i]
    return g,c,to,gr,w,post,fill,tkv,PN,W,X
_m={}
def bars(m):
    if m not in _m:
        S=load(m);d=dict(C=S.C.astype('f4'),H=np.nan_to_num(S.H,nan=0.),L=np.nan_to_num(S.L,nan=1e12),tot=S.tot.astype('f4'),r=S.r.astype('f4'),live=S.live,Tc=S.Tc,T=len(S.C));k0=S.Tc-300
        d={k:(v[k0:] if hasattr(v,'shape') else v) for k,v in d.items()};d['Tc']=300;_m[m]=d
        if len(_m)>14: _m.pop(next(iter(_m)))
    return _m[m]
def mrun(ms,target,band=1.,off=0.,mk=.0002,tk=.0005,taker_after=0,urgent=0.,keep=None):
    prev={};out=[];P=F=TK=0
    for m in ms:
        d=get(m);b=bars(m);W=np.asarray(target(m,d),float);K,N=W.shape;sy=list(d['syms']);w0=np.array([prev.pop(s,0.) for s in sy]);g0=float((w0*d['first']).sum());cl=sum(abs(x) for x in prev.values())
        g,c,to,gr,wl,p,f,tt,PN,WW,XX=msim(W,np.full(N,band/N),b['C'],b['H'],b['L'],b['tot'],b['r'],b['live'],d['half'],off,mk,tk,w0,b['Tc'],12,taker_after,d['can'],urgent)
        PN[0]+=w0*d['first'];g[0]+=g0;c[0]+=cl*(tk+2e-4);to[0]+=cl;P+=p;F+=f;TK+=tt+cl
        out.append(pd.DataFrame(dict(ts=pd.to_datetime(d['ts']+300,unit='s'),g=g,c=c,to=to,gp=g,gross=gr,btc=d['btc'])));prev=dict(zip(sy,wl))
        if keep is not None: keep.append((m,PN,WW,XX))
    o=pd.concat(out).set_index('ts');o['n']=o.g-o.c;o.attrs=dict(fill=F/max(P,1e-9),taker_share=TK/max(TK+F,1e-9));return o
