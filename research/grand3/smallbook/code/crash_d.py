"""Crash orders (form C, base) with the bid resting in a dollar pair (COIN/Q) and the reference read in COIN/USDT.
Loaders of the reviewer's engine are reused read-only; the account loop is new. usage: crash_d.py QUOTE FROM TO TAG"""
import sys;sys.dont_write_bytecode=True;sys.path.insert(0,'/home/user/w/r/research/grand3/review/crash')
from engine import *
D='/home/user/w/data/r3/smallbook/';OUT='/home/user/w/r/research/grand3/smallbook/out/';PR='/home/user/w/data/r3/principle/'
def fxs(q,t0,T):
    if q=='USDT': return np.ones(T)
    a=np.load(PR+q+'USDT.npy',mmap_mode='r');k=np.round(a[:,0]/60).astype('i8')-t0;o=np.full(T,np.nan);s=(k>=0)&(k<T);o[k[s]]=a[s,4];return pd.Series(o).ffill().bfill().values
@njit(cache=True)
def run2(Z,B,cf,cv,cl,br,fx,a,b,depth,regain,w,cap,H,thr,share,rnd,ctrl):
    """Z: USDT bars (o h l c v). B: bars of the place where the bid rests (o h l v), its own currency. cap: money allowed at each minute."""
    n,T,_=Z.shape;out=np.zeros((100000,12));no=0;op=[0];op.pop()
    for t in range(a,b):
        freed=0;k=0
        while k<len(op):
            r=out[op[k]];i=int(r[1]);x=-1.;t0=int(r[0])
            if np.isfinite(Z[i,t,0]) and (r[9]>0 or t-t0-1>=H): x=Z[i,t,0]
            elif t-t0>H+1300: x=cf[i,t-1]
            if x>=0: r[5]=t;r[6]=x/fx[t];op.pop(k);freed+=1;continue
            k+=1
        if t>=1446 and br[t-2]>=share:
            slots=int(np.floor((cap[t]-w*(len(op)+freed))/w+1e-6))
            if slots>0:
                j=((t-1)//5)*5-1;P=np.full(n,np.nan);N=np.full(n,np.nan)
                for i in range(n):
                    ref=Z[i,j-1440*ctrl,3];q=cf[i,t-2]
                    if not(np.isfinite(ref) and np.isfinite(q)) or cv[i,t-1]-cv[i,t-16]<=0 or q/cf[i,t-1442]-1<-.4: continue
                    if ctrl and ref*(1-depth)>=q: continue
                    h=False
                    for f in op:
                        if int(out[f][1])==i: h=True
                    if h: continue
                    P[i]=ref*(1-depth);N[i]=(P[i]/q-1)/(np.sqrt((cl[i,t-1]-cl[i,t-61])/60)+1e-5)
                    if rnd: N[i]=-np.random.random()
                for i in range(n):
                    p=P[i]/fx[j]
                    if np.isfinite(p) and np.isfinite(B[i,t,2]) and B[i,t,2]<p*(1-thr):
                        rk=0
                        for u in range(n):
                            if N[u]>=N[i]: rk+=1
                        if rk>slots: continue
                        fresh=(t-1)%5==0 or not(br[t-3]>=share);tk=fresh and B[i,t,0]<p;e=B[i,t,0] if tk else p
                        hi,lo,v=B[i,t,1],B[i,t,2],B[i,t,3];sh=1. if hi<=p or hi<=lo else (p-lo)/(hi-lo)
                        r=out[no];r[0]=t;r[1]=i;r[2]=e;r[3]=Z[i,j,3]/fx[j] if not ctrl else P[i]/(1-depth)/fx[j];r[4]=1. if tk else 0.;r[5]=-1;r[6]=np.nan;r[7]=v*sh*fx[t];r[8]=p;r[10]=1. if Z[i,t,2]<P[i]*(1-thr) else 0.;r[11]=lo;op.append(no);no+=1
        for f in op:
            r=out[f];i=int(r[1]);c=Z[i,t,3]
            if np.isfinite(c) and t>r[0] and c/fx[t]>=r[2]+regain*(r[3]-r[2]): r[9]=1.
    return out[:no]
FORMS=dict(base=[(.08,.5,None,.10)],C=[(.08,1.,.005,.05),(.16,1.,.005,.05)])
def bars2(m,syms):
    """USDT bars of the wanted coins, sets b and c in one array"""
    Sb,Zb,t0=bars('b',m);R=[];ib={s:i for i,s in enumerate(Sb)};ic={};Zc=None
    if any(s not in ib for s in syms) and os.path.exists(B+f'c_{m}.npz'): Sc,Zc,_=bars('c',m);ic={s:i for i,s in enumerate(Sc)}
    keep=[s for s in syms if s in ib or s in ic];return keep,np.stack([Zb[ib[s]] if s in ib else Zc[ic[s]] for s in keep]),t0
def month_run(q,m,modes,forms=FORMS,capfn=None):
    z=np.load(D+f'{q}_{m}.npz');ok=np.isfinite(z['usd']);sy=[s for s,o in zip(z['syms'],ok) if o]
    if not sy: return []
    br=gate(m,'b').copy();S,Z,t0=bars2(m,sy);cf,cv,cl=prepare(Z);n,T,_=Z.shape;fx=fxs(q,t0,T);T0,TT=month(m);br[PRE+TT:]=0;br[:PRE]=0;ix={s:i for i,s in enumerate(z['syms'])};A=np.full((n,T,4),np.nan)
    c=z['mi']-t0
    for i,s in enumerate(S): A[i,c]=z['A'][ix[s]][:,[0,1,2,4]]
    U=Z[:,:,[0,1,2,4]].astype('f8');R=[];one=np.ones(T);share=dict(zip(z['syms'],z['usd']));vu=np.nansum(Z[:,PRE:PRE+TT,4],1)
    for mode in modes:
        for f,legs in forms.items():
            for l,(dep,reg,w,cap) in enumerate(legs):
                ww=w or .10/max(100,n);np.random.seed(1);x=run2(Z,U if mode=='usdt' else A,cf,cv,cl,br,one if mode=='usdt' else fx,PRE,T,dep,reg,ww,np.full(T,cap),240,.001,.25,mode=='random',1 if mode=='yesterday' else 0)
                for r in x: i=int(r[1]);R.append((q,mode,f,l,m,S[i],t0+int(r[0]),r[2],r[3],r[4],t0+r[5] if r[5]>0 else np.nan,r[6],r[7],r[8],ww,r[10],share[S[i]]*1./max(vu[i],1),dep,r[11]))
    print(q,m,n,len(R),flush=True);return R
COL='q mode form leg m sym t e ref taker tx px flow limit w both thin depth low'.split()
if __name__=='__main__':
    q,a,z,tag=sys.argv[1:5];R=[]
    for m in [str(p) for p in pd.period_range(a,z,freq='M')]:
        if os.path.exists(D+f'{q}_{m}.npz'): R+=month_run(q,m,('quote','usdt','random','yesterday'))
    r=pd.DataFrame(R,columns=COL);u=r['mode']=='usdt';r['cost']=np.where(r.taker>0,.0025,.001)+.0025+np.where(u,0,.001);r['net']=r.px/r.e-1-r.cost;r.to_parquet(D+f'fills_{tag}.parquet')
