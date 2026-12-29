"""shared pieces. Paper only, nothing after 30 June 2025"""
import sys,os; sys.dont_write_bytecode=True; os.environ.setdefault('NUMBA_CACHE_DIR','/tmp/lpwork/nb'); ME='/home/user/mint/research/institute/learn_predict/'
sys.path[:0]=['/home/user/mint/research/fusion','/home/user/mint/research/preserve']
from past4 import *
E1=CANDS['H2']; ON={a:win(a) for a in('2015-10-01','2020-01-01')}; L5=(20,25,30,35,40); lam=.5**(1/20)
def ew(x,hl):
    """running mean of x (first value starts it); y[t] uses x up to t"""
    return pd.Series(x).ewm(halflife=hl,adjust=False,ignore_na=True).mean().values
def base(M,c=None):
    c={} if c is None else c; r,l,e=account(M,X,E1,c); return r,l,e,c
def kb(): return ('B',)+tuple(sorted((a,str(b)) for a,b in E1.items()))
def with_btc(M,c,w):
    d={a:b for a,b in c.items() if a[0] in('G','P')}; d[kb()]=(w,c[kb()][1]); return account(M,X,E1,d)
@njit(cache=True)
def bookq(p,x,v,q,m,O):
    n=len(p); H=np.zeros(n); e=k=1.; h=0.; pb=pl=False; brake=O[3]; ma=O[4]; O2=O
    for i in range(n):
        if i: e*=1+h*(p[i]/p[i-1]-1); k=max(k,e)
        b=e<(1-brake)*k; lo=bool(ma>0 and m[i]==m[i] and p[i]<m[i]); T=(O[0],O[1],O[2],O[3],O[4],O[5],O[6],O[7]/q[i],O[8],O[9],O[10]); w=size(x[i],v[i],b,lo,365.,T)
        if abs(w-h)>.2 or (w==0 and h>0) or (ma>0 and lo!=pl and w!=h) or (w>0 and (h==0 or b!=pb)): h=w
        pb=b; pl=lo; H[i]=h
    return H
def btcq(M,q):
    """E1's 20 books with the size swing multiplied by q (one value a day, known at midnight; used by that day's four looks)"""
    O=tuple(float(OFF[k]) for k in KO); p=M.p[::6][:-1]; n=len(p); W=[]
    for h in range(4):
        z=p[h::4]; v=eng.evol(z); m=roll(z,200); W+=[np.repeat(np.r_[0.,bookq(z,move(z,L),v,q[:len(z)],m,O)],4)[4-h:][:n] for L in L5]
    return np.mean(W,0)
def judge(r1,r0,ir,name,err=True):
    out=[]
    for a,o in ON.items():
        x,y,c=r1[o],r0[o],ir[o]; z,u=eq(x,y,c); d=dict(name=name,start=a[:4],ret=cagr(x),fall=float(fall(x)),eqswing=cagr(x)-cagr(z),eqfall=cagr(x)-same_fall(y,c,float(fall(x))))
        if err: ix=eng.cb(o.sum(),1000,seed=5); d['err']=(cagr(x[ix])-cagr(z[ix])).std()
        out.append(d)
    return out
def blockix(n,L,g,mean=60):
    """stationary bootstrap, one path of length L"""
    s=g.random(L)<1/mean; s[0]=True; st=g.integers(0,n,L); j=np.flatnonzero(s)[np.cumsum(s)-1]; return (st[j]+np.arange(L)-j)%n
def cbse(a,B=600,L=60,seed=3):
    """block error of a mean"""
    a=a[np.isfinite(a)]; n=len(a)
    if n<3*L: return np.nan
    g=np.random.default_rng(seed); k=int(np.ceil(n/L)); c=np.r_[0,np.cumsum(np.r_[a,a])]; s=g.integers(0,n,(B,k)); return ((c[s+L]-c[s]).sum(1)/(k*L)).std()
