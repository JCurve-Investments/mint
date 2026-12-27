"""Deep resting orders. Order in force in minute t is built from data to the end of minute t-1-lag (lag 1 = registered form, 0 = old timing)."""
import sys;from common import *
from numba import njit
PRE,POST=1445,1500   # PRE must be a multiple of 5, or the 5-minute marks leave the clock
def pm(m,k): return str(pd.Period(m)+k)
def load(k,m):
    J=json.load(open(DD+f'{k}_{m}.json'));A=np.load(DD+f'{k}_{m}.npy',mmap_mode='r');S=J['syms'];T=A.shape[1];Z=np.full((len(S),PRE+T+POST,6),np.nan,'f4');Z[:,PRE:PRE+T]=A
    for d in(-1,1):
        f=DD+f'{k}_{pm(m,d)}'
        if not os.path.exists(f+'.npy') or pm(m,d)>'2025-06': continue
        B=np.load(f+'.npy',mmap_mode='r');ix={s:i for i,s in enumerate(json.load(open(f+'.json'))['syms'])}
        for i,s in enumerate(S):
            if s in ix:
                if d<0: Z[i,:PRE]=B[ix[s],-PRE:]
                else: Z[i,PRE+T:]=B[ix[s],:POST]
    return S,Z,J['t0']-PRE*60000,PRE,PRE+T
def old(m,rows=None):
    """close of the old top 100 contracts and open/close of the Bitcoin contract on the same minute grid (own reading of the stored bars)"""
    def raw(q,what):
        f=OLD+q
        if not os.path.exists(f+'.npy') or q>'2025-06': return None
        J=json.load(open(f+'.json'));return np.load(f+'.npy',mmap_mode='r'),J['syms']
    A,S=raw(m,0);T=A.shape[1];U=json.load(open('/home/user/w/data/r2/intraday/universe.json'))[m];n=len(U);C=np.full((n,PRE+T+POST),np.nan,'f4');C[:,PRE:PRE+T]=A[:n,:,3];b=np.full((2,PRE+T+POST),np.nan);j=S.index('BTCUSDT');b[:,PRE:PRE+T]=A[j,:,[0,3]]
    for d in(-1,1):
        r=raw(pm(m,d),0)
        if r is None: continue
        B,S2=r;ix={s:i for i,s in enumerate(S2)};sl=slice(0,PRE) if d<0 else slice(PRE+T,None);tk=slice(-PRE,None) if d<0 else slice(0,POST)
        for i in range(n):
            if S[i] in ix: C[i,sl]=B[ix[S[i]],tk,3]
        b[:,sl]=B[ix['BTCUSDT'],tk][:,[0,3]].T
    return C,ff(b[0]),ff(b[1])
def ff(x): return pd.Series(np.asarray(x,'f8')).ffill().bfill().values
def breadth(C):
    """share of coins whose close is over 2% below the close 15 minutes earlier"""
    dn=np.zeros(C.shape[1]);n=np.zeros(C.shape[1])
    for c in C:
        x=np.full(len(c),np.nan);x[15:]=c[15:]/c[:-15]-1;k=np.isfinite(x);dn+=np.where(k,x<-.02,0);n+=k
    return np.where(n>=5,dn/np.maximum(n,1),np.nan)
def order(z,br,lag,depth=.08,share=.25,dead=-.4,gate=True):
    T=len(z);t=np.arange(T);c=z[:,3].astype('f8');cf=ff(c);k=t-1-lag;ok=k>=1440;k=np.maximum(k,0)
    j=((t-lag)//5)*5-1;ref=np.where(j>=0,c[np.maximum(j,0)],np.nan)
    day=cf/cf[np.maximum(t-1440,0)]-1;cq=np.r_[0,np.nancumsum(z[:,4].astype('f8'))]
    traded=(cq[k+1]-cq[np.maximum(k-14,0)])>0
    G=ok&traded&(day[k]>=dead)
    if gate: G&=br[k]>=share
    P=np.where(G,ref*(1-depth),np.nan);fresh=((t-lag)%5==0)|np.r_[True,~G[:-1]]
    return P,ref,fresh
@njit(cache=True)
def run(o,h,l,c,P,ref,fresh,a,b,H,half,thr):
    R=[];t=a
    while t<b:
        if not(np.isfinite(P[t]) and np.isfinite(c[t]) and np.isfinite(c[t-1]) and l[t]<P[t]*(1-thr)): t+=1;continue
        e=P[t];g=0
        if fresh[t] and o[t]<e: e=o[t];g=1
        u=t+1;x=np.nan;hit=False;lc=c[t];w=c[t]/e-1
        while u<len(c):
            if np.isfinite(o[u]) and (hit or u-t-1>=H): x=o[u];break
            if np.isfinite(c[u]):
                lc=c[u];w=min(w,lc/e-1)
                if half and lc>=e+.5*(ref[t]-e): hit=True
            u+=1
        if not np.isfinite(x): x=lc;u=min(u,len(c)-1)
        R.append((t,e,g,u,x,w));t=u+1
    return R
def fills(S,Z,t0,a,b,br,lag=1,H=240,half=True,**kw):
    X=[]
    for i,s in enumerate(S):
        z=Z[i]
        if np.isfinite(z[:,3]).sum()<30: continue
        P,ref,fr=order(z,br,lag,**kw);o,h,l,c=z[:,:4].astype('f8').T;R=run(o,h,l,c,P,ref,fr,a,b,H,half,.001)
        if not R: continue
        r=pd.DataFrame(np.array(R,'f8'),columns=['t','e','g','x','px','worst']).astype({'t':int,'x':int});t=r.t.values;r['sym']=s;r['i']=i
        r['qv']=z[t,4];r['n']=z[t,5];r['ref']=ref[t];r['raw']=r.px/r.e-1;r['mark']=c[t]/r.e-1;r['ts']=t0+t*60000;r['tx']=t0+r.x*60000;r['br']=br[t-1-lag]
        r['late']=r.px/o[np.minimum(t+1,len(o)-1)]-1;r['next2']=c[np.minimum(t+2,len(c)-1)]/r.e-1;X.append(r)
    return pd.concat(X,ignore_index=True) if X else None
