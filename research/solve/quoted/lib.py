"""Engine. Position = coin held as collateral, one dated coin-margined contract sold against it (face = coin value). Its dollars grow as S/F, so the day's return is (1+b0)/(1+b1)-1, b = future/index-1. All the money works; no T-bill on it."""
import numpy as np,pandas as pd,glob,sys
sys.dont_write_bytecode=True
R='/tmp/quoted/'; T=pd.Timestamp; END=T('2025-06-30')
COST=dict(bn=(.0012,.0010),kr=(.0012,.0015),drb=(.0012,.0010)); DELIV=.0002   # coin side, future side; each contract that runs out
def csv(f):
    d=pd.read_csv(f); i=pd.to_datetime(d.t,unit='s'); d.index=i; return d[~d.index.duplicated()].sort_index().loc[:'2025-06-30']
def days(a,z=END): return pd.bdate_range(a,z)
def clock(ix): return (pd.DatetimeIndex(ix)+pd.Timedelta(hours=15)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None)  # bar 15:00-16:00 New York
def bill(ix):
    x=pd.read_csv('/tmp/ext/dtb3.csv',parse_dates=['date'],index_col='date').DTB3; x=pd.to_numeric(x,errors='coerce')/100; return x.reindex(pd.date_range(x.index[0],END)).ffill().reindex(ix)
def index(coin):
    s=csv(R+f'bn/{coin}.index.csv').c
    try: c=csv(R+f'cb/{coin}.csv').c; s=pd.concat([c[:s.index[0]-pd.Timedelta(hours=1)],s])
    except FileNotFoundError: pass
    return s
def panel(venue,coin,price=None,start='2019-03-01'):
    """basis of every contract at 16:00 New York. Binance: mark (quotes) less index, if the contract traded in the last 24 hours; others: last trade of the last 24 hours against the index of the same hour."""
    ix=days(start); w=clock(ix); S=index(coin); B={}; V={}; price=price or ('mark' if venue=='bn' else 'trade')
    for f in sorted(glob.glob(R+f'{venue}/{coin}USD_*'+('.trade' if venue=='bn' else '')+'.csv')):
        q=f.split('USD_')[1][:6]; e=T('20'+q); d=csv(f); d=d[d.v>0]
        if not len(d): continue
        last=pd.Series(d.index,d.index).reindex(w,method='ffill',tolerance=pd.Timedelta(hours=23))
        if price=='mark': m=csv(f.replace('.trade','.mark')).c; at=pd.Series(w,w); b=(m.reindex(w).values/S.reindex(w,method='ffill',tolerance=pd.Timedelta(hours=3)).values-1)
        else: b=d.c.reindex(last.values).values/S.reindex(last.values).values-1
        b=pd.Series(b,ix).where(last.notna().values); b[ix>=e]=np.nan; b=b.where(b.abs()<.3); B[e]=b
        cv=d.v.resample('D').sum()*d.c.resample('D').last(); V[e]=cv.rolling(7,min_periods=1).mean().reindex(ix).values
    return pd.DataFrame(B,index=ix),pd.DataFrame(V,index=ix)
def front(B):
    """for each close: contract to hold from here (nearest running out later than today), its basis, and today's closing basis of the contract held since yesterday"""
    E=list(B.columns); ix=B.index; F=B.ffill(limit=5); n=len(ix); c=[next((e for e in E if e>x),None) for x in ix]; b=np.full(n,np.nan); q=b.copy(); be=b.copy(); dte=b.copy(); roll=np.zeros(n,bool)
    for t,x in enumerate(ix):
        e=c[t]
        if e is not None: b[t]=F.at[x,e]; q[t]=B.at[x,e]; dte[t]=(e-x).days
        if t and c[t-1] is not None: o=c[t-1]; roll[t]=o<=x; be[t]=0. if o<=x else F.at[x,o]
    p=pd.DataFrame(dict(b=b,q=q,be=be,dte=dte,roll=roll),ix); p['rf']=bill(ix); dd=np.r_[0,np.diff(ix.values).astype('timedelta64[D]').astype(int)]; p['tb']=p.rf.shift(1).fillna(0)*dd/365
    p['yb']=(p.q*365/p.dte.where(p.dte>=5)).dropna().rolling(5).median().reindex(ix).ffill(limit=15); p['x']=(1+p.b.shift(1))/(1+p.be)-1-p.tb; return p
def state(yb,rf,enter=.10):
    """frozen rule of solve/funding/core.py: in above 10%, out below bills"""
    s=0; o=[]
    for x,r in zip(yb,rf):
        if np.isfinite(x):
            if s==0 and x>enter: s=1
            elif s==1 and x<r: s=0
        elif s==1: s=0
        o.append(s)
    return pd.Series(o,yb.index)
def run(p,want,venue='bn',k=1.):
    """want = wanted from this close on, already one session late. Trades only on a day with a live quote. Returns daily excess over bills on the money of the position."""
    cs,cf=COST[venue]; w=0.; n=len(p); out=np.zeros(n); held=np.zeros(n); cost=np.zeros(n); X,Q,b,rl=p.x.values,p.q.values,p.b.values,p.roll.values; want=np.asarray(want,float)
    for t in range(n):
        g=w*X[t] if w and np.isfinite(X[t]) else 0.; f=0.
        if w and rl[t]:
            f+=w*DELIV
            if np.isfinite(Q[t]) and want[t]>0: f+=w*cf
            else: f+=w*cs; w=0.
        elif w and not np.isfinite(b[t]): f+=w*(cs+cf); w=0.
        z=want[t] if np.isfinite(want[t]) else 0.
        if z!=w and np.isfinite(Q[t]): f+=abs(z-w)*(cs+cf); w=z
        cost[t]=k*f; out[t]=g-k*f; held[t]=w
    return pd.DataFrame(dict(x=out,held=held,cost=cost),p.index)
def both(p,venue,k=1.,enter=.10,lag=1):
    live=p.yb.notna()&(p.yb.notna().cumsum()>0); st=state(p.yb,p.rf,enter).shift(lag).fillna(0); al=live.astype(float).shift(lag).fillna(0); return run(p,st,venue,k),run(p,al,venue,k),live
def err(x,block=91):
    """points a year and error by 91-day blocks (calendar blocks from the first day)"""
    x=x.dropna(); g=(x.index-x.index[0]).days//block; B=x.groupby(g).sum(); 
    if len(B)>4: B=B.iloc[:-1]
    y=((x.index[-1]-x.index[0]).days+1)/365.25; return 100*x.sum()/y,100*B.std()/len(B)**.5*365.25/block
def yrs(x): return {int(a):round(100*float(g.sum()),1) for a,g in x.groupby(x.index.year)}
