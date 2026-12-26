import sys; sys.path.insert(0,'/home/user/w/r/research/grand/review3')
from engine2 import *
R={}
T=pd.Timestamp
def usdt(p):
    s=pd.read_parquet('/home/user/w/data/p226c2/news/btc1h.parquet').c; s=s[s.index<T('2025-07-01')]; s.index=(s.index+pd.Timedelta(hours=1)).tz_localize('UTC') if s.index.tz is None else s.index+pd.Timedelta(hours=1)
    q=p.copy(); x=spot_at(s,p.index,16).values; q['b']=(q.F/x-1).ffill(); print('USDT hours missing',int(np.isnan(x).sum())); q['S']=q.F/(1+q.b); return q
def go(c,k,r):
    o=summ(r,'2017-12-18' if c=='BTC' else '2021-02-05'); o={a:(tuple(map(float,b)) if isinstance(b,tuple) else float(b)) for a,b in o.items()}|r.attrs
    R[f'{c} {k}']=o; print(c,k,o,flush=True)
for c in ['BTC','ETH']:
    p=panel(c); st=signal(p); h=heldof(p,st)
    go(c,'their arithmetic',theirs(p,h))
    if c=='BTC':
        u=usdt(p); hu=heldof(u,signal(u)); go(c,'their arithmetic USDT',theirs(u,hu)); go(c,'real USDT',real(u,hu))
    m=real(p,h); go(c,'REAL',m); y=(m.ex.groupby(m.index.year).sum()*100).round(2); R[f'{c} years']=y.to_dict(); print(y.to_dict())
    print('drop one year',{int(k):round(float((m.ex[m.index.year!=k].sum()*100)/((m.index[-1]-m.index[0]).days/365.25-(m.index.year==k).sum()/252)),2) for k in y.index})
    mo=(m.ex.groupby([m.index.year,m.index.month]).sum()*100).sort_values(ascending=False); print('best months',mo.head(5).round(2).to_dict(),'worst',mo.tail(3).round(2).to_dict(),'sum',round(mo.sum(),2))
    for l in (0,2,3): go(c,f'REAL lag{l}',real(p,heldof(p,st,l)))
    go(c,'REAL cost x2',real(p,h,cost=.003,roll=.001)); go(c,'REAL cost x3',real(p,h,cost=.0045,roll=.0015)); 
    go(c,'REAL always',real(p,np.ones(len(p),int)))
    for nd in (.0001,.10,.20,.30,.35): go(c,f'REAL refill below {nd}',real(p,h,need=nd))
    go(c,'REAL 50/50',real(p,h,w=.5)); go(c,'REAL 50/50 refill .5',real(p,h,w=.5,need=.5)); go(c,'REAL 50/50 refill .5 costs x2 fee .25',real(p,h,w=.5,need=.5,cost=.003,roll=.001))
    go(c,'REAL 70/30 refill .3 costs x2',real(p,h,need=.3,cost=.003,roll=.001))
    go(c,'REAL unhedged over the roll weekend',real(p,h,unhedged=True))
    # flat in last five sessions
    g=p.groupby('exp').cumcount(ascending=False).values
    for cc in (0,.0005): go(c,f'REAL flat last 5 sessions, trade cost {cc}',real(p,h*(g>5),cost=cc,roll=0))
    go(c,'REAL trade cost 0',real(p,h,cost=0,roll=0))
    # switch dates: best break per month from basis itself, months with clear next premium
    ks=[]; b=p.b.values
    for e,gr in p.groupby('exp'):
        i=p.index.searchsorted(e); 
        if i<8 or i+7>=len(p) : continue
        a=np.median(b[i+1:i+6]/p.dte.values[i+1:i+6])
        old=np.median(np.abs(b[i-3:i]))
        if a*28<.004: continue
        nx=[(p.exp.iloc[i+1]-x).days*a for x in p.index[i-7:i+6]]; 
        mod=lambda k:[abs(b[j]-(max(a*p.dte.values[j],0) if j<k else nx[j-(i-7)])) for j in range(i-7,i+6) if j!=i]
        s={k-i:sum(mod(k)) for k in range(i-6,i+5) if k!=i}; ks.append(min(s,key=s.get))
    print('best-fitting switch, sessions after expiry day (1 = right after)',pd.Series(ks).value_counts().to_dict()); R[f'{c} switch fit']={int(k):int(v) for k,v in pd.Series(ks).value_counts().items()}
    pe=[abs(b[i-1])*1e4 for i in np.where(p.dte.values==0)[0] if i>0]; print('eve-of-expiry |basis| bp median, max',np.median(pe),max(pe))
    # hour sensitivity / misdating by one session early
    for k in (1,2):
        q=p.copy(); E=[]
        ends=sorted(set(p.exp)|{T('2025-07-25')}); idx=p.index
        ne=[idx[max(idx.searchsorted(e)-k,0)] if e<=idx[-1] else e for e in ends]
        for x in idx: E.append(next(z for z in ne if z>=x))
        q['exp']=E; q['dte']=[(z-x).days for z,x in zip(E,idx)]; hq=heldof(q,signal(q)); go(c,f'REAL if switch is dated {k} sessions early',real(q,hq))
    # placebo: signal shifted by random time
    rng=np.random.default_rng(3); n=len(p); N=250
    sh=[stat(real(p,np.roll(h,int(z)).copy()).ex,'2017-12-18' if c=='BTC' else '2021-02-05')[0] for z in rng.integers(40,n-40,N)]
    R[f'{c} placebo shift']=dict(mean=float(np.mean(sh)),p05=float(np.percentile(sh,5)),p95=float(np.percentile(sh,95)),share_above=float(np.mean(np.array(sh)>=R[f'{c} REAL']['all'][0]))); print('placebo',R[f'{c} placebo shift'])
json.dump(R,open('/home/user/w/r/research/grand/review3/results.json','w'),indent=1)
# hourly highs against margin, monthly sizing only and with refills at the close
for c in ['BTC','ETH']:
    raw=pd.read_csv(f'/tmp/e8/raw/grand_reg/cb_{c}-USD.csv'); hi=pd.Series(raw.h.values,index=pd.to_datetime(raw.t+3600,unit='s',utc=True)).sort_index()
    p=panel(c); h=heldof(p,signal(p)); out={}
    ts=pd.DatetimeIndex(p.index+pd.Timedelta(hours=16)).tz_localize('America/New_York').tz_convert('UTC')
    mx=np.array([hi[(hi.index>ts[i])&(hi.index<=ts[i+1])].max() for i in range(len(ts)-1)])/p.S.values[:-1]
    for w in (.7,.5):
        for nd in (None,.2,.3,.5*(w<.6) or .35):
            r=real(p,h,w=w,need=nd).ratio.values; k=0; k35=0
            for i in range(len(mx)):
                if h[i] and p.dte.iloc[i]>0:
                    r0=(1-w)/w if (np.isnan(r[i]) or (nd and r[i]<nd)) else r[i]
                    a=(1+r0)-mx[i]          # equity cash left over coin value (approx)
                    k+=a<=0; k35+=a/mx[i]<.35
            out[f'w{w} refill{nd}']=(int(k),int(k35),int(h.sum()))
    R[f'{c} hourly-high: sessions margin gone / under 35% of short / held']=out; print(c,out)
json.dump(R,open('/home/user/w/r/research/grand/review3/results.json','w'),indent=1,default=float)
