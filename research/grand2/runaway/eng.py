"""Data in contract order, sweeps, and the hourly resting-bid engine."""
import sys,os,numpy as np,pandas as pd,numba as nb
sys.path.insert(0,'/home/user/w/r/research/grand2/predmarkets')
S='/home/user/w/run/r2/runaway/'; H=os.path.dirname(os.path.abspath(__file__))
from lib import cached,mfee,tfee,cl
def build(t):
    """t: joined trades. returns dict of arrays sorted by contract, time; and contract table"""
    t=t[['ticker','ts','n','yes','c','win','event','cat','series','close']].copy()
    t['tk']=t.ticker.astype(str); t=t.sort_values(['tk','ts'],kind='stable')
    code,names=pd.factorize(t.tk); st=np.r_[0,np.flatnonzero(np.diff(code))+1,len(code)]; f=t.iloc[st[:-1]]
    py=np.where(t.yes,t.c,100-t.c).astype('f4'); res=(f.win.values==f.yes.values)
    C=pd.DataFrame(dict(ticker=names,event=f.event.astype(str).values,cat=f['cat'].astype(str).values,series=f.series.astype(str).values,close=f.close.values,yes=res))
    ts=t.ts.dt.as_unit('us').astype('int64').values; cl_=f.close.dt.as_unit('us').astype('int64').values
    return dict(ts=ts,py=py,n=t.n.values.astype('f4'),side=t.yes.values,st=st,close=cl_,res=res),C
def load(which):
    fn=S+f'arr_{which}.npz'
    if not os.path.exists(fn):
        A,C=build(cached(which)); np.savez(fn,**A); C.to_parquet(S+f'con_{which}.parquet')
    z=np.load(fn); return {k:z[k] for k in z.files},pd.read_parquet(S+f'con_{which}.parquet')
@nb.njit(cache=True)
def sweeps(ts,py,n,side,st):
    """a sweep: same contract, same taker side, each trade within 1 s of the last. returns first, last index, contract"""
    N=len(ts);a=np.empty(N,np.int64);b=np.empty(N,np.int64);c=np.empty(N,np.int64);k=0
    for i in range(len(st)-1):
        j=st[i]
        while j<st[i+1]:
            e=j
            while e+1<st[i+1] and side[e+1]==side[j] and ts[e+1]-ts[e]<=1_000_000: e+=1
            a[k]=j;b[k]=e;c[k]=i;k+=1;j=e+1
    return a[:k],b[:k],c[:k]
HR=3600_000_000
@nb.njit(cache=True)
def run(ts,py,n,side,st,close,sa,sb,sst,D,share,look,step,nmed,lat,mn):
    """bids for both sides, D cents (or share of the side's price) under the fair price, renewed every `step` us. one fill a side a period.
    out columns: contract, period start, side yes(1)/no(0), bid, fair(side), fill ts, size, beyond-avg, last price before the fill (side), sweeps in look, contracts in look, first ts, gap, next price 60 s later(side), its ts, exit ts at fair, exit ts half way, prints in the fill sweep second, last trade ts before period, best price of fill minute"""
    out=[]; med=np.empty(nmed)
    for i in range(len(st)-1):
        a,b=st[i],st[i+1]; s0,s1=sst[i],sst[i+1]; j=a; sp=s0; lo=s0; vol=0.; lastY=np.nan; lastN=np.nan; vj=a; vk=a
        t0=ts[a]
        while j<b:
            h=(ts[j]//step)*step
            if h+step<=t0 or h<=t0:       # nothing known at that mark
                while j<b and ts[j]<h+step: j+=1
                continue
            je=j
            while je<b and ts[je]<h+step: je+=1
            while sp<s1 and ts[sb[sp]]<h: 
                if side[sb[sp]]: lastY=py[sb[sp]]
                else: lastN=py[sb[sp]]
                sp+=1                                   # sweeps finished before the mark
            while lo<sp and ts[sb[lo]]<h-look: lo+=1
            if sp-lo<1 or h>=close[i]: j=je; continue
            while vj<b and ts[vj]<h: vol+=n[vj]; vj+=1
            while vk<vj and ts[vk]<h-look: vol-=n[vk]; vk+=1
            m=min(nmed,sp-s0); 
            for q in range(m): med[q]=py[sb[sp-1-q]]
            fair=np.median(med[:m])
            for Y in (1,0):
                fr=fair
                if mn:                       # the lower of the fair price and the last price, for the side we buy
                    lp=py[sb[sp-1]]; fr=min(fair,lp) if Y else max(fair,lp)
                F=fr if Y else 100-fr; d=D if not share else F*D
                bid=np.floor(F-d+1e-6)
                if bid<1: continue
                for x in range(j,je):
                    if ts[x]<h+lat or ts[x]>=close[i]: continue
                    if side[x]!=bool(Y) and (py[x] if Y else 100-py[x])<bid:
                        T=ts[x]; q=0.; w=0.; bp=100.
                        pr=0
                        y=x
                        while y<b and ts[y]<T+60_000_000:
                            P=py[y] if Y else 100-py[y]
                            if side[y]!=bool(Y) and P<bid: q+=n[y]; w+=n[y]*P; bp=min(bp,P)
                            if ts[y]<T+1_000_000 and side[y]!=bool(Y): pr+=1
                            y+=1
                        L=py[x-1]; L=L if Y else 100-L
                        # last price before this sweep (not inside it)
                        z=x-1
                        while z>a and side[z]==side[x] and ts[x]-ts[z]<=1_000_000: z-=1
                        L=py[z] if Y else 100-py[z]
                        nx=np.nan;nt=0
                        if y<b: nx=py[y] if Y else 100-py[y]; nt=ts[y]
                        e1=0;e2=0;hf=np.ceil((F+bid)/2)
                        fF=np.ceil(F)-1
                        while y<b and ts[y]<T+24*HR and ts[y]<close[i]:
                            if side[y]==bool(Y):
                                P=py[y] if Y else 100-py[y]
                                if e2==0 and P>hf: e2=ts[y]
                                if P>fF: e1=ts[y]; break
                            y+=1
                        out.append((float(i),float(h),float(Y),bid,F,float(T),q*.5,w/q,L,float(sp-lo),vol,float(t0),lastY-lastN,nx,float(nt),float(e1),float(e2),float(pr),float(ts[vj-1]),bp))
                        break
            j=je
    return out
COL='i h Y bid F t size beyond last nsw vol t0 gap nx nt e1 e2 prints tl best'.split()
class Data:
    def __init__(s,which):
        s.A,s.C=load(which); s.prep()
    def prep(s):
        A=s.A; s.sa,s.sb,sc=sweeps(A['ts'],A['py'],A['n'],A['side'],A['st']); s.sst=np.searchsorted(sc,np.arange(len(A['st']))); s.sc=sc
    def fills(s,D,share=False,look=24,step=3600,nmed=5,lat=1,mn=False):
        A=s.A; o=run(A['ts'],A['py'],A['n'],A['side'],A['st'],A['close'],s.sa,s.sb,s.sst,float(D),share,int(look*HR),int(step*1_000_000),nmed,int(lat*1_000_000),mn)
        f=pd.DataFrame(np.array(o).reshape(-1,20),columns=COL); return enrich(f,s)
def enrich(f,s):
    i=f.i.astype(int).values; C=s.C
    for c in('event','cat','series','ticker'): f[c]=pd.Categorical(C[c].values[i])
    cl_=s.A['close'][i]; f['hrs']=(cl_-f.h)/HR; f['age']=(f.h-f.t0)/HR; f['won']=(C.yes.values[i]==(f.Y==1)).astype(float)
    f['day']=cl_//(24*HR); f['date']=pd.to_datetime(f.day,unit='D'); f['fd']=(f.t//(24*HR)).astype(int); f['fdate']=pd.to_datetime(f.fd,unit='D')
    fee=mfee(f.bid,pd.to_datetime(f.t.astype('int64'),unit='us',utc=True)); f['fee']=fee; f['g']=100*f.won-f.bid-fee          # hold
    f['gs']=100*f.won-f.bid-1-1.75*f.bid/100*(1-f.bid/100)                                                    # one cent worse, maker fee always
    nxb=np.clip(f.nx-2,0,100); f['gt']=np.where(f.nx.notna(),nxb-tfee(f.nx)-f.bid-fee,f.g)                    # taker exit at next trade
    f['mtm']=f.nx-f.bid
    fF=np.ceil(f.F)-1; f['gm']=np.where(f.e1>0,fF-mfee(fF,pd.to_datetime(f.e1.astype('int64'),unit='us',utc=True))-f.bid-fee,f.g)
    hf=np.ceil((f.F+f.bid)/2); f['gh']=np.where(f.e2>0,hf-mfee(hf,pd.to_datetime(f.e2.astype('int64'),unit='us',utc=True))-f.bid-fee,f.g)
    d=f.fdate; f['per']=np.where(d<pd.Timestamp('2024-07-01'),'A',np.where(d<pd.Timestamp('2025-01-01'),'B','C')); return f
def se(x,w,f):
    m,a,_=cl(x,w,f.event); m,b,_=cl(x,w,f.day); return m,max(a,b)
def table(f,by,cap=100,cols=('g',),minn=60):
    R=[]
    for k,v in f.groupby(by,observed=True):
        if len(v)<minn: continue
        w=np.minimum(v['size'],cap).values; r=dict(zip([by] if isinstance(by,str) else by,k if isinstance(k,tuple) else (k,))); r|=dict(n=len(v),ev=v.event.nunique(),bid=v.bid.mean(),won=100*v.won.mean())
        for c in cols: r[c],r[c+'_se']=se(v[c],np.ones(len(v)),v); r[c+'_w'],r[c+'_wse']=se(v[c],w,v)
        r['usd']=(v.g*w).sum()/100; r['usds']=(v.gs*w).sum()/100; R.append(r)
    return pd.DataFrame(R)
MON={m:i+1 for i,m in enumerate('JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split())}
def cutoff(tk):
    """hours known in advance: noon UTC of the day written in the contract's name (us); names without a day: no limit. The recorded closing time is NOT used: many contracts close early when decided."""
    d=pd.Series(tk).astype(str).str.extract(r'-(2[0-9])(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)(\d\d)(?!\d)')
    o=[]
    for y,m,x in zip(d[0],d[1],d[2]):
        try: o.append(pd.Timestamp(2000+int(y),MON[m],int(x),12).value//1000)
        except Exception: o.append(2**62)
    return np.array(o,dtype='int64'),d[2].notna().values
def early(f):
    """rows whose whole hour ends before the cut-off"""
    c=pd.Categorical(f.ticker.astype(str)); k,dated=cutoff(c.categories); f['dated']=dated[c.codes]; f['tocut']=(k[c.codes]-f.h)/HR; return f
@nb.njit(cache=True)
def panel(py,ts,side,st,sb,sst,close,cut,look,stop):
    """every contract-hour in which an order could wait: contract, hour, median, last price (YES terms), sweeps in look"""
    out=[]; med=np.empty(5)
    for i in range(len(st)-1):
        s0,s1=sst[i],sst[i+1]; h=(ts[sb[s0]]//HR+1)*HR; sp=s0; lo=s0
        while True:
            while sp<s1 and ts[sb[sp]]<h: sp+=1
            while lo<sp and ts[sb[lo]]<h-look: lo+=1
            if sp==lo:
                if sp>=s1: break
                h=(ts[sb[sp]]//HR+1)*HR; continue
            if h>=close[i] or h>=stop or h-5*HR>cut[i]: break
            m=min(5,sp-s0)
            for q in range(m): med[q]=py[sb[sp-1-q]]
            out.append((float(i),float(h),np.median(med[:m]),py[sb[sp-1]],float(sp-lo))); h+=HR
    return out
