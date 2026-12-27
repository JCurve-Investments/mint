"""Reviewer's own rebuild of the Kraken crash orders from the raw trades. Written from PLAN.md, not from eng.py. Reads only raw trades, day/pair lists and Binance minute bars."""
import json,os,sys,calendar,numpy as np,pandas as pd
sys.dont_write_bytecode=True
D='/home/user/w/data/r3/kraken/';F2='/home/user/w/data/r2/forced2/';BB='/home/user/w/data/r3/crash/bars/';G='/home/user/w/r/research/grand3/kraken/out/'
J=json.load(open(G+'days.json'));U=json.load(open(G+'universe.json'));NM=json.load(open(G+'names.json'));BL=pd.read_parquet(D+'blocks.parquet')
DAYS=sorted(f[:10] for f in os.listdir(D+'t') if f.endswith('.parquet'))
C=[(.08,1.,.005,10),(.16,1.,.005,10)];R1=[(.08,.5,.01,10)]
def usdt(k,m):
    c=NM[k][:-4];c=dict(XBT='BTC',XDG='DOGE').get(c,c)
    if c=='LUNA' and m>'2022-05': c='LUNC'
    return ('LUNA' if c=='LUNA2' else c)+'USDT'
_c={}
def month(m):
    """low, last by minute of the month for each Binance coin"""
    if m in _c: return _c[m]
    if len(_c)>2: _c.clear()
    o={}
    if os.path.exists(F2+f'b_{m}.npy'):
        X=np.load(F2+f'b_{m}.npy',mmap_mode='r')
        for i,s in enumerate(json.load(open(F2+f'b_{m}.json'))['syms']): o[s]=(X,i)
    e={}
    if os.path.exists(BB+f'c_{m}.npz'):
        z=np.load(BB+f'c_{m}.npz');A=None;y,q=map(int,m.split('-'));d0=calendar.timegm((y,q,1,0,0,0))//86400;n=calendar.monthrange(y,q)[1]*1440
        for i,s in enumerate(z['syms'].tolist()):
            if s in o: continue
            if A is None: A=z['A']
            e[s]=(A,i,[int(v)-d0 for v in z['days']],n)
    _c[m]=(o,e);return _c[m]
def closes(s,a,b):
    """Binance last price a minute, minutes a..b-1 since 1970"""
    out=np.full(b-a,np.nan);p=pd.Timestamp(a*60,unit='s').to_period('M')
    while p.start_time.value//60_000_000_000<b:
        t0=int(p.start_time.value//60_000_000_000);o,e=month(str(p));c=None
        if s in o: X,i=o[s];c=np.asarray(X[i,:,3],float)
        elif s in e:
            A,i,dd,n=e[s];c=np.full(n,np.nan)
            for k,d in enumerate(dd):
                if 0<=d*1440<n: c[d*1440:d*1440+1440]=A[i,k*1440:k*1440+1440,3]
        if c is not None: lo=max(a,t0);hi=min(b,t0+len(c));out[lo-a:hi-a]=c[lo-t0:hi-t0]
        p+=1
        if str(p)>'2025-06': break
    return out
def ff(x,maxage=None): s=pd.Series(x);return s.ffill(limit=maxage).values
class Day:
    def __init__(s,ch):
        s.ch=ch;m=ch[0][:7];s.K=U[m];s.a=int(pd.Timestamp(ch[0]).timestamp())//60-120;s.n=1440*((pd.Timestamp(ch[-1])-pd.Timestamp(ch[0])).days+1)+600;n=s.n
        x=pd.concat([pd.read_parquet(D+f't/{d}.parquet').astype({'k':str}) for d in ch]).drop_duplicates(['k','id','t','p','q']).sort_values(['k','t','id'],kind='stable');x['s']=x.t-s.a*60
        s.tr={k:(y.s.values,y.p.values,y.q.values,y.sell.values) for k,y in x.groupby('k')};e=(np.zeros(0),)*3+(np.zeros(0,bool),);s.tr={k:s.tr.get(k,e) for k in s.K}
        s.gate=np.zeros(n,bool)
        for d in ch: s.gate[np.array(J['gate'][d])-s.a]=1
        s.last=np.full((len(s.K),n),np.nan);s.bl=np.full((len(s.K),n+1500),np.nan)
        for i,k in enumerate(s.K):
            t,p,_,_=s.tr[k];mi=(t//60).astype(int);ok=(mi>=0)&(mi<n);s.last[i,mi[ok]]=p[ok]                 # later trades overwrite: last of the minute stays
            s.bl[i]=closes(usdt(k,m),s.a-1500,s.a+n)
        s.traded=np.isfinite(s.last);s.L=np.array([ff(v,14) for v in s.last]);s.Lall=np.array([ff(v) for v in s.last])
        B=np.array([ff(v) for v in s.bl]);r=np.diff(np.log(B),axis=1,prepend=np.nan);s.sd=pd.DataFrame(r.T).fillna(0).pow(2).rolling(60).mean().pow(.5).values.T[:,1500:]+1e-5;s.sd[~np.isfinite(B[:,1500:])]=np.nan
        s.dn=(B[:,1500:]/B[:,60:60+n]-1)<-.4;s.B=B[:,1500:]
        s.have=np.zeros((len(s.K),n),bool)
        for q in BL[BL.day.isin(ch)].itertuples():
            if not q.dip>-.04: s.have[q.r,q.a-s.a:q.b-s.a+7]=1
        s.btc=s.traded[[i for i,k in enumerate(s.K) if NM[k]=='XBT/USD'][0]]
def play(s,depth,back,w,slots,lat=2.,slat=1.,pen=0.,minbelow=0.,vwap=False,ranking='plan',maxmin=240):
    n=s.n;own={};std={};out=[]
    for t in range(66,n-1):
        for i in list(own):
            h=own[i]
            if h['free'] is not None:
                if t>=h['free']: del own[i]
            elif h['go'] or t-h['m']>maxmin:
                T,p,q,a=s.tr[s.K[i]];j=np.searchsorted(T,t*60+slat);e=np.searchsorted(T,t*60+600);z=j+np.flatnonzero(a[j:e]);k=z[0] if len(z) else e
                if k>=len(T): h.update(px=p[-1],end=True,free=t+1);continue
                h['px']=p[k]
                if vwap: u=np.searchsorted(T,T[k]+60);v=a[k:u];h['px']=(p[k:u]*q[k:u])[v].sum()/q[k:u][v].sum() if v.any() else p[k]
                h['free']=int(T[k]//60)+1
        fresh=set()
        if s.btc[t-1]:
            j=((t-1)//5)*5-1;want={}
            if s.gate[t]:
                hv=s.have[:,t];ref=np.where(hv,s.L[:,j],s.B[:,j]);last=np.where(hv,s.L[:,t-2],s.B[:,t-2]);sd=s.sd[:,t-2].copy();sd[~np.isfinite(sd)]=np.nanmedian(sd)
                near=(ref*(1-depth)/last-1)/sd;near[s.dn[:,t-2]]=np.nan
                if ranking=='fetched': near[~hv]=np.nan
                for i in own: near[i]=np.nan
                ok=np.flatnonzero(np.isfinite(near));room=slots-len(own)
                for i in ok:
                    if (near[ok]>=near[i]).sum()<=room and hv[i]: want[i]=(ref[i]*(1-depth),ref[i])
            fresh={i for i in want if i not in std or std[i][0]!=want[i][0]};std=want
        for i in list(std):
            P,ref=std[i];T,p,q,a=s.tr[s.K[i]];j=np.searchsorted(T,t*60+(lat if i in fresh else 0));e=np.searchsorted(T,t*60+60)
            if j>=e: continue
            take=i in fresh and j>0 and p[j-1]<P and p[j]<P
            if take: k=j;px=p[j]
            else:
                z=np.flatnonzero(p[j:e]<P*(1-pen))
                if not len(z): continue
                k=j+z[0];px=P
            v=(p[k:e]*q[k:e])[p[k:e]<P].sum()
            if v<minbelow: continue
            h=dict(i=i,k=s.K[i],m=t,at=s.a+t,tf=s.a*60+T[k],e=px,ref=ref,goal=px+back*(ref-px),take=take,below=v,go=False,free=None,w=w,depth=depth,px=np.nan,end=False,low=0.);own[i]=h;out.append(h);del std[i]
        for i,h in own.items():
            if h['free'] is None and s.traded[i,t] and t>h['m']: h['low']=min(h['low'],s.last[i,t]/h['e']-1);h['go']|=s.last[i,t]>=h['goal']
    return out
def chains():
    o=[[DAYS[0]]]
    for d in DAYS[1:]: o[-1].append(d) if (pd.Timestamp(d)-pd.Timestamp(o[-1][-1])).days==1 and d[:7]==o[-1][0][:7] else o.append([d])
    return o
E='E'
if __name__=='__main__':
    V=dict(plan={},late5=dict(lat=5.,slat=5.),late15=dict(lat=15.,slat=15.),through_half=dict(pen=.005),through_1=dict(pen=.01),below5000=dict(minbelow=5000.),vwap=dict(vwap=True),fetched_rank=dict(ranking='fetched'),hard=dict(lat=5.,slat=5.,pen=.005,vwap=True))
    R=[]
    for ch in chains():
        s=Day(ch)
        for v,kw in V.items():
            for f,legs in (('C',C),('R1',R1)):
                for g,l in enumerate(legs):
                    for h in play(s,*l,**kw): h.update(var=v,form=f,leg=g,chain=ch[0]);R.append(h)
        print(ch,len(R),flush=True)
    r=pd.DataFrame(R);r['raw']=r.px/r.e-1;r.to_parquet('/home/user/w/run/r3/rev_kraken/fills.parquet')
