"""Orders at several depths with the four-hour path after the fill (closes and next opens) for exit and sizing studies. Works for old sets (b, a, o) and fresh sets (c, d; only after the registered forms are committed). usage: evt2.py SET depth[,depth]"""
from base import *
import evt,glob,warnings;warnings.filterwarnings('ignore')
GATEOF=dict(b='b',a='o',o='o',c='b',d='o')     # which breadth gates the set
def gate_full(k,m,t0,n):
    """breadth and Bitcoin close of the gate set on the minute grid starting t0"""
    br=np.full(n,np.nan);bc=np.full(n,np.nan)
    for q in(pm(m,-1),m,pm(m,1)):
        f=R3+f'gate/{GATEOF[k]}_{q}.npz'
        if not os.path.exists(f): continue
        z=np.load(f);i=(int(z['t0'])-t0)//60000;x=z['br'];lo,hi=max(i,0),min(i+len(x),n)
        if hi>lo: br[lo:hi]=x[lo-i:hi-i];bc[lo:hi]=z['bc'][lo-i:hi-i]
    return br,bc
def load3(k,m):
    if k in 'bao': return loadk(k,m)
    z=np.load(D3+f'bars/{k}_{m}.npz');A,days,S=z['A'],z['days'],z['syms'].tolist();t0m,T=month_t0(m);t0=t0m-PRE*60000;Z=np.full((len(S),PRE+T+POST,6),np.nan,'f4');base=(days*1440-t0//60000)
    for i,b in enumerate(base):
        lo,hi=max(b,0),min(b+1440,Z.shape[1])
        if hi>lo: Z[:,lo:hi]=A[:,i*1440+lo-b:i*1440+hi-b,:6]
    return S,Z,t0,PRE,PRE+T
@njit(cache=True)
def run2(o,h,l,c,P,ref,fresh,a,b,H,thr):
    """as run(), but a coin is free again at the registered exit; returns entry minute, price, taker flag, exit minute, exit price"""
    R=[];t=a
    while t<b:
        if not(np.isfinite(P[t]) and np.isfinite(c[t]) and np.isfinite(c[t-1]) and l[t]<P[t]*(1-thr)): t+=1;continue
        e=P[t];g=0
        if fresh[t] and o[t]<e: e=o[t];g=1
        u=t+1;x=np.nan;hit=False;lc=c[t]
        while u<len(c):
            if np.isfinite(o[u]) and (hit or u-t-1>=H): x=o[u];break
            if np.isfinite(c[u]):
                lc=c[u]
                if lc>=e+.5*(ref[t]-e): hit=True
            u+=1
        if not np.isfinite(x): x=lc;u=min(u,len(c)-1)
        R.append((t,e,g,u,x));t=u+1
    return R
def events(k,m,depth,share=.25,gate=True):
    G=R3+f'gate/{GATEOF[k]}_{m}.npz'
    if gate and not(os.path.exists(G) and np.nanmax(np.load(G)['br'])>=share): return None
    S,Z,t0,a,b=load3(k,m);n=Z.shape[1];br,bc=gate_full(k,m,t0,n)
    if k in 'bao': a+=1440*(not has(k,pm(m,-1)))
    if gate and not np.nanmax(br[a:b])>=share: return None
    M,r15=evt.feats(Z,br,bc,S,k);g=br>=.25;age=np.zeros(n,int)
    for t in range(1,n): age[t]=age[t-1]+1 if g[t] else 0
    X=[]
    for i,s in enumerate(S):
        z=Z[i]
        if np.isfinite(z[:,3]).sum()<30: continue
        P,ref,fr=order(z,br,1,depth=depth,share=share,gate=gate);o_,h_,l,c=z[:,:4].astype('f8').T;R=run2(o_,h_,l,c,P,ref,fr,a,b,240,.001)
        if not R: continue
        r=pd.DataFrame(np.array(R,'f8'),columns=['t','e','g','x','px']).astype({'t':int,'x':int});t=r.t.values;q=t-2;cf=ff(c);of=np.where(np.isfinite(o_),o_,np.r_[cf[0],cf[:-1]]);v=z[:,4].astype('f8');cv=np.r_[0,np.nancumsum(v)];lr=np.r_[0,np.diff(np.log(cf))];s2=np.r_[0,np.cumsum(lr**2)]
        r['sym']=s;r['ts']=t0+t*60000;r['tx']=t0+r.x*60000;r['raw']=r.px/r.e-1;r['ref']=ref[t];r['through']=l[t]/P[t]-1;r['qv']=v[t];r['rank']=i+1
        ix=np.minimum(t[:,None]+np.arange(0,242),n-1);r['cp']=list((cf[ix]/r.e.values[:,None]-1).astype('f4'));r['op']=list((of[ix]/r.e.values[:,None]-1).astype('f4'));r['bp']=list((bc[ix]/bc[t][:,None]-1).astype('f4'));r['brp']=list(br[ix].astype('f4'))
        r['own15']=r15[i,q]
        for w in(5,60,1440): r[f'own{w}']=cf[q]/cf[np.maximum(q-w,0)]-1
        r['dist']=P[t]/cf[q]-1;r['vol']=np.sqrt((s2[q-15]-s2[np.maximum(q-1440,0)])/1425);r['qv24']=cv[q+1]-cv[np.maximum(q-1439,0)];r['vr15']=(cv[q+1]-cv[q-14])/np.maximum(r.qv24/96,1)
        for n_,x in M.items(): r[n_]=x[q]
        r['age']=age[q];X.append(r)
    if not X: return None
    r=pd.concat(X,ignore_index=True);r['nset']=len(S);r['m']=m;r['depth']=depth;r['k']=k;return r
if __name__=='__main__':
    k=sys.argv[1];os.makedirs(R3+'ev2',exist_ok=True)
    if k in 'cd': assert os.path.exists(R3+'FROZEN_OK'),'fresh sets stay closed until the amendment is committed'
    for dep in map(float,sys.argv[2].split(',')):
        f=R3+f'ev2/{k}_{dep:.2f}.parquet'
        if os.path.exists(f): continue
        ms=months(k) if k in 'bao' else sorted(q[2:9] for q in os.listdir(D3+'bars') if q.startswith(k+'_') and q.endswith('.npz') and 'tmp' not in q)
        R=[r for m in ms if (k not in 'bao' or has(k,m)) for r in [events(k,m,dep)] if r is not None];r=pd.concat(R,ignore_index=True);r.to_parquet(f);print(k,dep,len(r),round(100*r.raw.mean(),2),time.strftime('%X'),flush=True)
