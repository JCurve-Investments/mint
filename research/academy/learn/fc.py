"""Part B forecasts. python3 -B fc.py eight|swing|cont"""
import sys,json,math,os; sys.dont_write_bytecode=True
S0='/tmp/ac_learn/research/intelligence'; sys.path.insert(0,S0)
import numpy as np,pandas as pd,warnings; warnings.filterwarnings("ignore")
from numba import njit
import core as C,forecast as FC,measure as M
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=HERE+'/out/'; LAM=C.LAM; END=pd.Timestamp('2025-07-01'); BF,GF=S0+'/data/btc_past.json',S0+'/data/gold_past.json'
def dump(n,o): json.dump(o,open(OUT+n+'.json','w'),indent=1,default=float)
@njit(cache=True)
def ew(x,lam):
    o=np.full(len(x),np.nan); v=np.nan
    for i in range(len(x)):
        if np.isfinite(x[i]): v=x[i] if v!=v else lam*v+(1-lam)*x[i]
        o[i]=v
    return o
@njit(cache=True)
def level(a,b):
    """past mean of a over past mean of b (daily variances), known the day before"""
    o=np.ones(len(a)); A=B=0.
    for i in range(len(a)):
        if i>60 and B>0: o[i]=A/B
        if np.isfinite(a[i]+b[i]): A+=a[i]; B+=b[i]
    return o
def readings(p,park=None,hour=None,two=False):
    """20-day half-life swing; today's reading and the others, each brought to the level of today's by its own past"""
    r2=C.returns(p)**2; r2[0]=np.nan; o={'today':np.sqrt(ew(r2,LAM))}
    f=lambda x:np.sqrt(ew(x,LAM)*level(r2,x))
    if hour is not None: o['hourly moves']=f(hour)
    if park is not None: o['high-low range']=f(park)
    if hour is not None and park is not None: o['mean of both']=.5*(o['hourly moves']+o['high-low range'])
    if two: o['two speeds (5 and 60 days)']=.5*(np.sqrt(ew(r2,.5**(1/5)))+np.sqrt(ew(r2,.5**(1/60))))
    return o
@njit(cache=True)
def book(p,on,v,tgt,ppy,fee,start,lag):
    n=len(p); H=np.zeros(n); x=np.zeros(n); w=0.; e=k=1.
    for i in range(start,n):
        if i>start: h=H[i-lag] if i-lag>=start else 0.; x[i]=h*(p[i]/p[i-1]-1); e*=1+x[i]; k=max(k,e)
        z=min(min(tgt/(v[i]*ppy**.5),1.)*(.5 if e<.85*k else 1.),.85) if on[i] and v[i]==v[i] else 0.
        nw=z if abs(z-w)>.2 or (z==0 and w>0) else w; x[i]-=abs(nw-w)*(fee+.02*v[i]); H[i]=w=nw
    return x,H
def even(a,b,ppy,B=2000,L=91,seed=1):
    """yearly gain of a over b at b's swing, points; error by 91-day blocks"""
    f=lambda A,Bb:100*ppy*(A.mean(-1)/A.std(-1)-Bb.mean(-1)/Bb.std(-1))*Bb.std(-1); g=np.random.default_rng(seed); n=len(a); i=((g.integers(0,n,(B,n//L+1))[...,None]+np.arange(L))%n).reshape(B,-1)[:,:n]; return float(f(a,b)),float(f(a[i],b[i]).std())
def size_skill(p,V,base,frm,h=5):
    """standard's skill 2: smaller error of the stated size of the next 5 days' move; V over base; quantiles from past sizes"""
    r,_=FC.windows(p,h); y=np.abs(r); n=len(p); out=[]
    for s in(V,base):
        z=y/s; q=np.full((n,3),np.nan)
        for t in range(0,n,5):
            z0=z[:max(0,t-h)]; z0=z0[np.isfinite(z0)]
            if len(z0)>=300: q[t:t+5]=np.quantile(z0,FC.Q)
        out.append(FC.pinball(y,q*s[:,None]))
    k=np.isfinite(out[0]+out[1])&(np.arange(n)>=frm); d=np.where(k,(out[1]-out[0])/out[1][k].mean(),np.nan); m=M.cluster(d,size=60); return m[0],m[1]
def fall_link(p,V,on,frm,fall=.10,h=10):
    _,low=FC.windows(p,h); n=len(p); y=np.where(np.isfinite(low),low<=-fall,np.nan); z=low/V; m=np.full(n,np.nan); b=m.copy()
    for t in range(n):
        u=z[:max(0,t-h)]; ok=np.isfinite(u)
        if ok.sum()>=100 and np.isfinite(V[t]): k=ok.sum()/h; b[t]=np.nanmean(y[:t-h]); m[t]=(np.mean(u[ok]<=-fall/V[t])*k+20*b[t])/(k+20)
    R=dict(t=np.arange(n),y=y,mint=m,base=b,seen=np.full(n,1e3),need=1,sep=h,ok=np.ones(n,bool)); q=M.probability(R,on&(np.arange(n)>=frm),quick=True)[0]; return q['link'],q['link_error']
def ohlc():
    a,b=[pd.read_csv(f'/tmp/ext/{f}',index_col=0,parse_dates=True) for f in('coinbase_btcusd_1h.csv','binance_btcusdt_1h.csv')]; a.columns=b.columns=list('ohlc'); x=pd.concat([a[a.index<b.index[0]],b]); x=x[x.index<END]; x.index=x.index.floor('h'); x=x[~x.index.duplicated(keep='last')]; x=x.reindex(pd.date_range('2015-07-21',END-pd.Timedelta('1h'),freq='h')); assert x.index.max()<END; c=x.c.ffill().bfill(); pv=c.shift(1).fillna(c.iloc[0]); lo=x.l.fillna(c).where(lambda z:z>.6*pv,np.minimum(c,pv)); hi=x.h.fillna(c); return c,hi,lo
def by_day(c,hi,lo):
    r=np.log(c/c.shift(1)).fillna(0); d=c.index.normalize(); hr=(r**2).groupby(d).sum(); pk=np.log(hi.groupby(d).max()/lo.groupby(d).min())**2/(4*math.log(2)); return c.groupby(d).last().values,pk.values,hr.values,hr.index       # day's last close = next midnight
if __name__=='__main__': 
    what=sys.argv[1]
    if what=='eight':
        for a in('btc','gold'): pass
        M.HERE='/tmp/ac_learn'; os.makedirs('/tmp/ac_learn/out',exist_ok=True); M.main(BF,GF); json.dump(json.load(open('/tmp/ac_learn/out/past.json')),open(OUT+'eight_before.json','w'),indent=1)
    if what=='swing':
        o={}; c,hi,lo=ohlc(); p,pk,hr,days=by_day(c,hi,lo); on,_=C.trend('btc',list(days),p); s=int(np.searchsorted(days,pd.Timestamp('2018-01-01'))); V=readings(p,pk,hr); R={}
        for k,v in V.items(): R[k]=book(p,on,v,.4,365.,.0008,60,1)[0][s:]
        T=o['Bitcoin 2018 to June 2025']={}
        for k,v in V.items():
            if k=='today': T[k]=dict(link_fall=fall_link(p,v,on,s),points=100*365*R[k].mean()); continue
            T[k]=dict(size_skill=size_skill(p,v,V['today'],s),link_fall=fall_link(p,v,on,s),money_book=even(R[k],R['today'],365),link_to_today=float(np.corrcoef(np.log(v[s:]),np.log(V['today'][s:]))[0,1]),worst_fall=(lambda e:float(100*(1-e/np.maximum.accumulate(e)).max()))(np.cumprod(1+R[k])))
        # perfect knowledge of the next 5 days' swing, as a ceiling
        fut=np.sqrt(pd.Series(hr).rolling(5).mean().shift(-5).values*level(C.returns(p)**2,hr)); fut=np.where(np.isfinite(fut),fut,V['today']); T['ceiling: true swing of the next 5 days']=dict(money_book=even(book(p,on,fut,.4,365.,.0008,60,1)[0][s:],R['today'],365))
        # ten coins, closes only
        q=pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet'); q=q[q.index<END]; pool=[]; Z=[]; sk=[]
        for n in q.columns:
            z=q[n].dropna().values.astype(float); on2,_=C.trend('btc',list(range(len(z))),z); v=readings(z,two=True); k='two speeds (5 and 60 days)'; a,b=[book(z,on2,v[x],.4,365.,.0015,60,1)[0] for x in(k,'today')]; sk.append(size_skill(z,v[k],v['today'],365)); full=np.full(len(q),np.nan); f2=full.copy(); full[-len(z):]=a; f2[-len(z):]=b; pool.append(full); Z.append(f2)
        a,b=np.nanmean(pool,0),np.nanmean(Z,0); a,b=a[100:],b[100:]; o['ten coins, closes only, two speeds']=dict(size_skill_mean=float(np.mean([x[0] for x in sk])),size_skill_positive=int(sum(x[0]>0 for x in sk)),money_pool=even(a,b,365))
        z=p; v=readings(p,two=True); k='two speeds (5 and 60 days)'; T[k]=dict(size_skill=size_skill(p,v[k],v['today'],s),money_book=even(book(p,on,v[k],.4,365.,.0008,60,1)[0][s:],R['today'],365))
        # other markets: range against closes
        y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet'); y=y[pd.to_datetime(y.date)<END]; o['kinds']=y.groupby('kind').m.nunique().to_dict(); P={}
        for kind in y.kind.unique():
            A,B2,sk,ln=[],[],[],[]
            for m,g in y[y.kind==kind].groupby('m'):
                g=g.dropna(subset=['h','l','c']); g=g[(g.l>0)&(g.h>=g.l)]
                if len(g)<2500: continue
                z=g.c.values.astype(float); pkk=np.log(g.h.values/g.l.values)**2/(4*math.log(2)); gapv=np.log(np.r_[g.o.values[:1],g.c.values[:-1]]/g.o.values)**2; gapv=np.where(np.isfinite(gapv),gapv,0); v=readings(np.maximum(z,1e-9),park=pkk+gapv); on2=np.r_[np.zeros(100,bool),z[100:]>z[:-100]]; vv=100*0+252.; t=.10; k='high-low range'
                if not (np.isfinite(v[k][100:]).all() and (v[k][100:]>0).all() and (v['today'][100:]>0).all()): continue
                a,b=[pd.Series(book(z,on2,v[x],t,252.,.0005,100,2)[0],pd.to_datetime(g.date.values)) for x in(k,'today')]; A.append(a); B2.append(b); sk.append(size_skill(z,v[k],v['today'],1000)[0])
            if not A: continue
            a,b=[pd.concat(q,axis=1).mean(axis=1) for q in(A,B2)]; P[kind]=dict(markets=len(A),size_skill_mean=float(np.mean(sk)),positive=int(np.sum(np.array(sk)>0)),money=even(a.values[250:],b.values[250:],252))
        o['other markets, 100-day trend, range against closes']=P; print(json.dumps(o,indent=1,default=float)); dump('swing_real',o)
