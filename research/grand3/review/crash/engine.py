"""Reviewer's own rebuild of the base and form C from the words of PLAN.md. One minute-by-minute account with real holdings (no code shared with the team).
usage: engine.py c|d|b   -> work/fills_<set>.parquet"""
import sys,os,json,glob,calendar,numpy as np,pandas as pd
from numba import njit
W='/home/user/w/run/r3/rev_crash/work/';B='/home/user/w/data/r3/crash/bars/';F2='/home/user/w/data/r2/forced2/';OLD='/home/user/w/data/r2/forced/m1/'
PRE,POST=2*1440,1440
def month(m): y,q=map(int,m.split('-'));return calendar.timegm((y,q,1,0,0,0))//60,calendar.monthrange(y,q)[1]*1440
def nxt(m,k): return str(pd.Period(m)+k)
def dense(folder,k,m,cols,rowsel=None):
    """month file with whole minutes, padded with the neighbours. returns syms, array coin x minute x cols, first minute"""
    t0,T=month(m);f=(folder+f'{k}_{m}') if k else folder+m;S=json.load(open(f+'.json'))['syms'];S=S if rowsel is None else S[:rowsel];Z=np.full((len(S),PRE+T+POST,len(cols)),np.nan,'f4');Z[:,PRE:PRE+T]=np.load(f+'.npy',mmap_mode='r')[:len(S)][:,:,cols]
    for d in(-1,1):
        q=nxt(m,d);g=(folder+f'{k}_{q}') if k else folder+q
        if q>'2025-06' or not os.path.exists(g+'.npy'): continue
        X=np.load(g+'.npy',mmap_mode='r')
        if X.shape[1]<2*1440: continue
        ix={s:i for i,s in enumerate(json.load(open(g+'.json'))['syms'])}
        for i,s in enumerate(S):
            if s in ix:
                if d<0: Z[i,:PRE]=X[ix[s],-PRE:][:,cols]
                else: Z[i,PRE+T:]=X[ix[s],:POST][:,cols]
    return S,Z,t0-PRE
def breadth(C):
    up=np.zeros(C.shape[1]);n=np.zeros(C.shape[1])
    for c in C.astype('f8'):
        r=c[15:]/c[:-15];k=np.isfinite(r);n[15:]+=k;up[15:]+=np.where(k,r<.98,0)
    return np.where(n>=5,up/np.maximum(n,1),np.nan)
def gate(m,k):
    f=W+f'br_{k}_{m}.npy'
    if os.path.exists(f): return np.load(f)
    if k=='b': S,Z,_=dense(F2,'b',m,[3])
    else: n=len(json.load(open('/home/user/w/data/r2/intraday/universe.json'))[m]);S,Z,_=dense(OLD,None,m,[3],n)
    b=breadth(Z[:,:,0]);np.save(f,b);return b
def bars(k,m):
    if k in 'bo':
        n=None if k=='b' else len(json.load(open('/home/user/w/data/r2/intraday/universe.json'))[m]);return dense(F2 if k=='b' else OLD,'b' if k=='b' else None,m,[0,1,2,3,4],n)
    z=np.load(B+f'{k}_{m}.npz');S=z['syms'].tolist();A=z['A'];t0,T=month(m);t0-=PRE;Z=np.full((len(S),PRE+T+POST,5),np.nan,'f4')
    for i,d in enumerate(z['days']):
        a=int(d)*1440-t0
        if 0<=a<Z.shape[1]: Z[:,a:a+1440]=A[:,i*1440:i*1440+1440,:5]
    return S,Z,t0
@njit(cache=True)
def prepare(Z):
    n,T,_=Z.shape;cf=np.full((n,T),np.nan);cv=np.zeros((n,T+1));cl=np.zeros((n,T+1))
    for i in range(n):
        last=np.nan
        for t in range(T):
            c=Z[i,t,3];r=0.
            if np.isfinite(c):
                if np.isfinite(last): r=np.log(c/last)
                last=c
            cf[i,t]=last;v=Z[i,t,4];cv[i,t+1]=cv[i,t]+(v if np.isfinite(v) else 0);cl[i,t+1]=cl[i,t]+r*r
    return cf,cv,cl
@njit(cache=True)
def run(Z,cf,cv,cl,br,a,b,depth,regain,w,cap,H,thr,share,block,rnd,lag):
    """held_*: open positions carried in. returns fills (t,i,e,ref,taker,rank,slots,exit t,exit price,low,limit) in one pass; exits are found when they happen"""
    n,T,_=Z.shape;out=np.zeros((200000,14));no=0;op=[0];op.pop()
    for t in range(a,b):
        # exits: decided on closes finished before this minute, sold at this minute's open
        freed=0;k=0
        while k<len(op):
            f=op[k];r=out[f];i=int(r[1]);x=-1.;t0=int(r[0])
            if np.isfinite(Z[i,t,0]) and (r[11]>0 or t-t0-1>=H): x=Z[i,t,0]
            elif t-t0>H+1300: x=cf[i,t-1]
            if x>=0: r[7]=t;r[8]=x;r[12]=Z[i,t,2] if np.isfinite(Z[i,t,2]) else x;r[13]=Z[i,t,3] if np.isfinite(Z[i,t,3]) else x;op.pop(k);freed+=1;continue
            k+=1
        if t>=4 and br[t-2-lag]>=share and t-3>=1440:
            slots=int(np.floor((cap-w*(len(op)+freed))/w+1e-6))
            if slots>0:
                j=((t-1-lag)//5)*5-1;P=np.full(n,np.nan);N=np.full(n,np.nan);m=0
                for i in range(n):
                    ref=Z[i,j,3];q=cf[i,t-2-lag]
                    if not(np.isfinite(ref) and np.isfinite(q)) or cv[i,t-1]-cv[i,t-16]<=0 or q/cf[i,t-1442]-1<-.4: continue
                    if block:
                        h=False
                        for f in op:
                            if int(out[f][1])==i: h=True
                        if h: continue
                    P[i]=ref*(1-depth);N[i]=(P[i]/q-1)/(np.sqrt((cl[i,t-1-lag]-cl[i,t-61-lag])/60)+1e-5)
                    if rnd: N[i]=-np.random.random()
                    m+=1
                for i in range(n):
                    if np.isfinite(P[i]) and np.isfinite(Z[i,t,3]) and np.isfinite(Z[i,t-1,3]) and Z[i,t,2]<P[i]*(1-thr):
                        rk=0
                        for u in range(n):
                            if N[u]>=N[i]: rk+=1
                        if rk>slots: continue
                        fresh=(t-1-lag)%5==0 or not(br[t-3-lag]>=share);tk=fresh and Z[i,t,0]<P[i];e=Z[i,t,0] if tk else P[i]
                        r=out[no];r[0]=t;r[1]=i;r[2]=e;r[3]=Z[i,j,3];r[4]=1. if tk else 0.;r[5]=rk;r[6]=slots;r[7]=-1.;r[8]=np.nan;r[10]=P[i];op.append(no);no+=1
        for f in op:
            r=out[f];i=int(r[1])
            c=Z[i,t,3]
            if np.isfinite(c):
                r[9]=min(r[9],c/r[2]-1)
                if t>r[0] and c>=r[2]+regain*(r[3]-r[2]): r[11]=1.
    # positions still open at the end of the array
    return out[:no]
SETS=dict(b='2018-01',o='2020-02',c='2020-08',d='2020-08')
LEGS=dict(base=[(.08,.5,None,.10)],A=[(.08,.5,.005,.10)],B=[(.12,.5,.01,.10)],C=[(.08,1.,.005,.05),(.16,1.,.005,.05)],C8=[(.08,1.,.005,.10)],C16=[(.16,1.,.005,.10)],base1=[(.08,.5,.01,.10)],rnd=[(.08,.5,.005,.10)],late=[(.08,1.,.005,.05),(.16,1.,.005,.05)],C1=[(.08,1.,.01,.05),(.16,1.,.01,.05)])
def go(k,forms=LEGS):
    R=[];g='b' if k in 'bc' else 'o'
    ms=[m for m in sorted({os.path.basename(f)[2:9] for f in (glob.glob(B+f'{k}_*.npz') if k in 'cd' else glob.glob(F2+'b_*.npy'))} if k!='o' else {os.path.basename(f)[:7] for f in glob.glob(OLD+'*.npy')}) if SETS[k]<=m<='2025-06']
    for m in ms:
        if os.path.exists(W+f'br_{g}_{m}.npy') or (os.path.exists((F2+f'b_{m}.npy') if g=='b' else OLD+m+'.npy')): br=gate(m,g)
        else: continue
        T=month(m)[1]
        if not np.nanmax(br[PRE:PRE+T],initial=0)>=.25: continue
        S,Z,t0=bars(k,m);cf,cv,cl=prepare(Z)
        for f,legs in forms.items():
            for l,(dep,reg,w,cap) in enumerate(legs):
                ww=w or .10/len(S);np.random.seed(1)
                # from two hours of extra time before the month: none, so money carried over the month border is ignored (checked: few cases); the loop runs on into the padding for exits only
                br2=br.copy();br2[PRE+T:]=0
                x=run(Z,cf,cv,cl,br2,PRE,Z.shape[1],dep,reg,ww,cap,240,.001,.25,f!='nb',f=='rnd',1 if f=='late' else 0)
                for r in x: R.append((k,f,l,m,S[int(r[1])],t0+int(r[0]),r[2],r[3],r[4],r[5],r[6],t0+r[7] if r[7]>0 else np.nan,r[8],r[9],r[10],ww,len(S),float(Z[int(r[1]),int(r[0]),4]),dep,r[12],r[13],float(Z[int(r[1]),int(r[0]),1]),float(Z[int(r[1]),int(r[0]),2]),float((cv[int(r[1]),int(r[0])-1]-cv[int(r[1]),int(r[0])-1441]))))
        print(k,m,len(S),len(R),flush=True)
    r=pd.DataFrame(R,columns='set form leg m sym t e ref taker rank slots tx px low limit w ncoins usd depth xlow xclose fhigh flow vol24'.split());en=np.where(r.taker>0,.0025,.001) if k in 'bc' else np.where(r.taker>0,.002,.0002);ex=.0025 if k in 'bc' else .002
    r['cost']=en+ex;r['net']=r.px/r.e-1-r.cost;r['date']=pd.to_datetime(r.t*60,unit='s').dt.floor('D');r.to_parquet(W+f'fills_{k}.parquet')
if __name__=='__main__':
    [go(k) for k in sys.argv[1]]
