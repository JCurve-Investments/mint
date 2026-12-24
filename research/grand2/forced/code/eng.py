"""Minute engine: resting orders, fills only when the bar trades .1% through, one position per coin, exits at a later minute's open."""
import json,os,numpy as np,pandas as pd,warnings
from numba import njit
warnings.filterwarnings('ignore')
D='/home/user/w/data/r2/forced/m1/';RUN='/home/user/w/run/r2/forced/';OUT='/home/user/w/r/research/grand2/forced/out/'
U=json.load(open('/home/user/w/data/r2/intraday/universe.json'))
PRE,POST=1440,1500
def nm(m,k): return str(pd.Period(m)+k)
def load(m):
    J=json.load(open(D+m+'.json'));A=np.load(D+m+'.npy',mmap_mode='r');S=J['syms'];T=A.shape[1];Z=np.full((len(S),PRE+T+POST,10),np.nan,'f4');Z[:,PRE:PRE+T]=A
    for k in(-1,1):
        q=nm(m,k)
        if not os.path.exists(D+q+'.npy') or (k==1 and m in('2023-12','2025-06','2022-12')): continue   # never reach over a split border
        JB=json.load(open(D+q+'.json'));B=np.load(D+q+'.npy',mmap_mode='r');ix={s:i for i,s in enumerate(JB['syms'])}
        for i,s in enumerate(S):
            if s in ix:
                if k<0: Z[i,:PRE]=B[ix[s],-PRE:]
                else: Z[i,PRE+T:]=B[ix[s],:POST]
    n=len(U[m])
    return dict(m=m,S=S,n=n,Z=Z,T=T,t0=J['t0']-PRE*60000,a=PRE if os.path.exists(D+nm(m,-1)+'.npy') else PRE+1440,b=PRE+T)
@njit(cache=True)
def hourly(x,med,win,mn,sub):
    """value during an hour uses only minutes before that hour started"""
    T=len(x);o=np.full(T,np.nan)
    for h in range(60,T,60):
        w=x[max(0,h-win):h:sub];w=w[np.isfinite(w)]
        if len(w)*sub>=mn: o[h:h+60]=np.median(w) if med else np.std(w)
    return o
def prep(d,i):
    z=d['Z'][i].astype('f8');o,h,l,c,q,tb,io,ih,il,ic=z.T;T=len(c);t=np.arange(T)
    pr=c/ic-1;npr=hourly(pr,True,1440,400,5)
    c5=np.full(T,np.nan);c5[5:]=c[(t[5:]//5)*5-1]            # last finished 5-minute close
    r5=np.full(T,np.nan);r5[5::5]=c[4:-1:5][:len(r5[5::5])];r5[5::5]=np.r_[np.nan,np.diff(np.log(r5[5::5]))]
    sig=hourly(r5,False,1440,80,1)
    fair=np.full(T,np.nan);fair[1:]=ic[:-1]*(1+npr[1:])
    return dict(o=o,h=h,l=l,c=c,q=q,tb=tb,ic=ic,npr=npr,c5=c5,sig=sig,fair=fair,pr=pr)
def level(p,kind,k,s):
    f5=np.arange(len(p['c']))%5==0
    if kind=='A': return p['c5']*(1-s*k),f5,p['c5']
    if kind=='V': return p['c5']*(1-s*np.clip(k*p['sig'],.02,.25)),f5,p['c5']
    if kind=='B': return p['fair']*(1-s*k),np.ones_like(f5),p['fair']
    if kind=='C': a=p['c5']*(1-s*k[0]);b=p['fair']*(1-s*k[1]);return (np.minimum(a,b) if s>0 else np.maximum(a,b)),np.ones_like(f5),p['c5']
@njit(cache=True)
def run(o,h,l,c,fair,L,fresh,ref,s,H,mode,a,b,thr):
    R=[];t=a
    while t<b:
        P=L[t]
        if not(np.isfinite(P) and np.isfinite(c[t]) and np.isfinite(c[t-1])): t+=1;continue
        if not(l[t]<P*(1-thr) if s>0 else h[t]>P*(1+thr)): t+=1;continue
        e=P;g=0
        if fresh[t] and s*(o[t]-P)<0: e=o[t];g=1
        x=np.nan;u=t+1;lastc=c[t];worst=s*(c[t]/e-1);X=-1
        while u<len(c):
            if np.isfinite(o[u]) and (u-t-1>=H or X>=0): x=o[u];break
            if np.isfinite(c[u]):
                lastc=c[u];worst=min(worst,s*(c[u]/e-1))
                if mode==1 and s*(c[u]-(e+.5*(ref[t]-e)))>=0: X=u
                if mode==2 and s*(c[u]/fair[u]-1)>-.2*abs(P/ref[t]-1): X=u
            u+=1
        if not np.isfinite(x): x=lastc;u=min(u,len(c)-1)
        R.append((t,e,g,u,x,worst));t=u+1
    return R
EX={'m15':(15,0),'h1':(60,0),'h4':(240,0),'h24':(1440,0),'half4h':(240,1),'gap4h':(240,2),'gap24h':(1440,2)}
def fills(d,i,p,B,jobs,thr=.001):
    """jobs: (name, side, exit name, (level, fresh, reference)); all fills of one coin in one table"""
    X=[]
    for v,s,ex,(L,fr,ref) in jobs:
        H,mode=EX[ex];R=run(p['o'],p['h'],p['l'],p['c'],p['fair'],L,fr,ref,s,H,mode,d['a'],d['b'],thr)
        if R: X.append((np.array(R,dtype='f8'),v,s,ex))
    if not X: return None
    n=[len(x[0]) for x in X];Y=np.concatenate([x[0] for x in X]);r=pd.DataFrame(Y,columns=['t','e','g','x','px','worst'])
    r['v']=np.repeat([x[1] for x in X],n);r['ex']=np.repeat([x[3] for x in X],n);s=np.repeat([x[2] for x in X],n).astype('f8');r['s']=s
    r['t']=r.t.astype(int);r['x']=r.x.astype(int);t=r.t.values;x=r.x.values;T=len(p['c'])-1;mn=np.minimum
    r['raw']=s*(r.px/r.e-1);r['mark']=s*(p['c'][t]/r.e-1);r['late']=s*(r.px/p['o'][mn(t+1,T)]-1)
    bo=B['of'];r['btc']=s*(bo[x]/bo[mn(t+1,T)]-1);r['btc5']=s*(bo[np.maximum(x,mn(t+6,T))]/bo[mn(t+6,T)]-1)
    f=B['ff'](i);r['own']=s*(f[np.maximum(x-1,0)]/f[t]-1);r['own0']=s*(f[t]/f[np.maximum(t-1,0)]-1)
    r['sym']=d['S'][i];r['ts']=d['t0']+t*60000;r['tx']=d['t0']+x*60000;return r
def ffill(x): return pd.Series(x).ffill().bfill().values
def ctx(d):
    j=d['S'].index('BTCUSDT');Z=d['Z'];C={}
    return dict(of=ffill(Z[j,:,0].astype('f8')),cf=ffill(Z[j,:,3].astype('f8')),ff=lambda i:C.setdefault(i,ffill(Z[i,:,9].astype('f8'))))
def cache(d,i,p,B,M):
    c=ffill(p['c']);ic=B['ff'](i);T=len(c);tt=np.arange(T);lag=lambda x,k:x/x[np.maximum(tt-k,0)]-1;F={}
    for k in(15,60,1440): F[f'c{k}']=lag(c,k);F[f'i{k}']=lag(ic,k);F[f'b{k}']=B.setdefault(('b',k),lag(B['cf'],k))
    cq=np.nancumsum(p['q']);ct=np.nancumsum(p['tb']);l5=np.maximum(tt-5,0);v5=cq-cq[l5]
    F['tbuy']=(ct-ct[l5])/v5;F['burst']=v5/5/((cq-cq[np.maximum(tt-1440,0)])/np.minimum(tt+1,1440));F['pd']=p['pr']-p['npr'];return F
def feats(F,M,p,r):
    """known at the end of minute t-1; moves carry the sign of the order (minus = towards the fill)"""
    t=r.t.values-1;s=r.s.values
    for k in(15,60,1440):
        for q in 'cib': r[f'{q}{k}']=s*F[f'{q}{k}'][t]
    for k in(15,60): r[f'm{k}']=s*M['med%d'%k][t]
    r['breadth']=np.where(s>0,M['dn'][t],M['up'][t]);z=F['tbuy'][t];r['tsell']=np.where(s>0,1-z,z);r['burst']=F['burst'][t];r['pm']=s*F['pd'][t];r['npr']=p['npr'][t];r['sig']=p['sig'][t];return r
def market(d):
    C=d['Z'][:d['n'],:,3];M={}
    for k in(15,60):
        x=np.full(C.shape,np.nan,'f4');x[:,k:]=C[:,k:]/C[:,:-k]-1
        M['med%d'%k]=np.nanmedian(x,0)
        if k==15: M['dn']=np.nanmean(np.where(np.isfinite(x),x<-.02,np.nan),0);M['up']=np.nanmean(np.where(np.isfinite(x),x>.02,np.nan),0)
    return M
