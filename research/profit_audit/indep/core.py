import json,zipfile,glob,csv,io,numpy as np,pandas as pd
D='/tmp/audit/indep/data/'; LAM=.5**(1/20); DAY=pd.Timedelta('1D')
def btc_hourly():
    cb=json.load(open('/tmp/e8/raw/cb.json')); s={}
    for r in cb:
        if r[0]<1502928000: s[r[0]+3600]=float(r[4])      # keyed by bar END
    b={}
    for f in sorted(glob.glob('/tmp/e8/raw/spot/BTCUSDT-1h-*.zip')):
        assert f[-11:-4]<='2025-06'
        z=zipfile.ZipFile(f)
        for l in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
            if not l[0].isdigit(): continue
            t=int(l[0]); t=t//1000000 if t>1e14 else t//1000
            b[t//3600*3600+3600]=float(l[4])
    s.update(b); p=pd.Series(s).sort_index(); p.index=pd.to_datetime(p.index,unit='s')
    full=pd.date_range(p.index[0].ceil('h'),p.index[-1],freq='h')
    miss=len(full)-len(p); return p.reindex(full).ffill(),miss
def ewvar(r):
    v=np.full(len(r),np.nan); x=np.nan
    for i,y in enumerate(r):
        if np.isnan(y): v[i]=x; continue
        x=y*y if np.isnan(x) else LAM*x+(1-LAM)*y*y
        v[i]=x
    return v
def btc_book(px,h,cost=(.0005,.0003,.02),lag=0,cap=.85,band=.2,brake=True):
    """px hourly; decide at hour h daily. rows: decision date d, w held d->d+1, r = return d->d+1 (from price lag hours later)"""
    p=px[px.index.hour==h]; r=p.pct_change().values; sd=np.sqrt(ewvar(r)); m=p.values>p.shift(30).values
    f=px.shift(-lag).reindex(p.index).values if lag else p.values
    n=len(p); w=np.zeros(n); eq=pk=1.; held=0.; c=np.zeros(n); tgt=np.zeros(n); dw=np.zeros(n)
    for i in range(n):
        if i:
            eq*=1+held*(f[i]/f[i-1]-1 if f[i]==f[i] else 0); pk=max(pk,eq)
        t=0.
        if i>=30 and m[i]: t=min(cap,min(.4/(sd[i]*365**.5),1)*(.5 if brake and eq<.85*pk else 1))
        tgt[i]=t
        if abs(t-held)>band or (t==0 and held>0):
            dw[i]=t-held; c[i]=abs(dw[i])*(cost[0]+cost[1]+cost[2]*sd[i]); held=t
        w[i]=held
    fr=np.append(f[1:]/f[:-1]-1,np.nan)
    return pd.DataFrame(dict(price=f,sd=sd,w=w,dw=dw,cost=c,r=fr,gross=w*fr,net=w*fr-c),index=p.index)
def rd(n): 
    x=pd.read_csv(D+n+'.csv',index_col=0,parse_dates=True); return x[x.index<'2025-07-01']
def gold_book(pc=None,ret=None,cost=(.0025,.0007,.02),brake=True,floor=False,lag=1,iadj=.0025):
    pc=rd('GCF')['close'] if pc is None else pc
    cal=pd.date_range(pc.index[0],'2025-06-30'); cc=pc.reindex(cal).ffill()
    sig=((cc.rolling(50).mean()>cc.rolling(200).mean())&cc.rolling(200).mean().notna()).reindex(pc.index).values
    r=pc.pct_change().values; sd=np.sqrt(ewvar(r)); rr=r if ret is None else ret.reindex(pc.index).values
    n=len(pc); w=np.zeros(n)  # decided at j
    eq=pk=1.; held=0.; dw=np.zeros(n); c=np.zeros(n)
    for j in range(n):
        if j>lag: eq*=1+w[j-1-lag]*rr[j]; pk=max(pk,eq)
        t=min(.85,min(.12/(sd[j]*252**.5),1)*(.5 if brake and eq<.85*pk else 1)) if sig[j] else 0.
        if abs(t-held)>.2 or (t==0 and held>0):
            dw[j]=t-held; c[j]=abs(dw[j])*(cost[0]+cost[1]+cost[2]*sd[j]); held=t
        w[j]=held
    s=lambda a:pd.Series(a,pc.index).shift(lag).fillna(0)     # position in force AFTER close j (filled at close j)
    pos=s(w); fdw=s(dw); fc=s(c)
    g=pos.shift(1).fillna(0)*pd.Series(rr,pc.index)           # return j-1 -> j
    irx=rd('IRX')['close']/100
    P=pos.reindex(cal).ffill(); rf=irx.reindex(pd.date_range(irx.index[0],cal[-1])).ffill().reindex(cal).ffill()-iadj
    if floor: rf=rf.clip(lower=0)
    out=pd.DataFrame(dict(price=pc.reindex(cal),pos=P,dw=fdw.reindex(cal).fillna(0),gross=g.reindex(cal).fillna(0),cost=fc.reindex(cal).fillna(0)))
    out['rf']=rf; out['int']=(1-P.shift(1).fillna(0))*rf.shift(1).fillna(0)/365; out['sd']=pd.Series(sd,pc.index).shift(lag).reindex(cal).ffill()
    out['net']=out.gross-out.cost+out.int; return out
def funding():
    x=[]
    for f in sorted(glob.glob(D+'fund/*.zip')):
        z=zipfile.ZipFile(f); a=pd.read_csv(z.open(z.namelist()[0])); x.append(a.iloc[:,[0,2]])
    a=pd.concat(x); s=pd.Series(a.iloc[:,1].values,pd.to_datetime(a.iloc[:,0].values,unit='ms').round('h')); return s[s.index<'2025-07-01']
def stat(x):
    x=x.dropna(); e=(1+x).cumprod(); n=len(x); pk=np.maximum(e.cummax(),1)
    return dict(days=n,cagr=round(100*(e.iloc[-1]**(365/n)-1),2),arith=round(36500*x.mean(),2),sharpe=round(x.mean()/x.std()*365**.5,3),mdd=round(100*(1-e/pk).max(),2),end10k=round(1e4*e.iloc[-1],2))
def published(px=None,fund=.03,label='start',lag=0,bcost=(.0005,.0003,.02),gold=None,real=None,up=.01,brake=True,parts=False):
    px=btc_hourly()[0] if px is None else px
    B=[btc_book(px,h,lag=lag,cost=bcost,brake=brake) for h in (0,6,12,18)]
    N=[];W=[]
    for b in B:
        i=b.index.normalize()+(DAY if label=='end' else 0*DAY)
        N.append(pd.Series(b.net.values,i)); W.append(pd.Series(b.w.values,i))
    n=pd.concat(N,axis=1).mean(axis=1,skipna=False); w=pd.concat(W,axis=1).mean(axis=1,skipna=False)
    fr=pd.Series(fund/365,n.index) if real is None else real.reindex(n.index).fillna(fund/365)
    car=-(w-.75)*fr-up/365
    g=(gold_book() if gold is None else gold).net
    d=pd.DataFrame(dict(btc=n,carry=car,gold=g,w=w)); d['total']=.5*(d.btc+d.carry+d.gold)
    return (d,B) if parts else d
W1=('2020-01-01','2025-06-26'); W2=('2016-01-01','2025-06-30')
