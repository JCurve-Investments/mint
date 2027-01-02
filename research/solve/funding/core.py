import numpy as np,pandas as pd,sys
sys.dont_write_bytecode=True
Y='/tmp/solve_fund/yh/'; T=pd.Timestamp; END=T('2025-06-30')
def yh(s,c='close'): return pd.read_csv(Y+s.replace('=','_')+'.csv',parse_dates=['date'],index_col='date')[c].loc[:END]
def hourly(coin='BTC'):
    if coin=='BTC': d=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv'); s=pd.Series(d.close.values,pd.to_datetime(d.open_time).dt.tz_localize('UTC'))
    else: d=pd.read_csv('/tmp/solve_fund/eth_1h.csv'); s=pd.Series(d.close.values,pd.to_datetime(d.t,unit='s').dt.tz_localize('UTC'))
    return s
def at16(s,ix,h=16,tz='America/New_York'):
    want=(pd.DatetimeIndex(ix)+pd.Timedelta(hours=h-1)).tz_localize(tz).tz_convert('UTC'); return pd.Series(s.reindex(want,method='ffill',tolerance=pd.Timedelta(hours=3)).values,ix)
def lastfri(y,m): e=T(y,m,1)+pd.offsets.MonthEnd(0); return e-pd.Timedelta(days=(e.weekday()-4)%7)
def bill(ix):
    d=pd.read_csv('/tmp/ext/dtb3.csv',parse_dates=['date'],index_col='date').DTB3.replace('.',np.nan).astype(float)/100; return d.reindex(pd.date_range(d.index[0],END)).ffill().reindex(ix)
def panel(coin='BTC'):
    F=yh(coin+'=F'); S=at16(hourly(coin),F.index); p=pd.DataFrame(dict(F=F,S=S)).dropna(); ex=[]
    for x in p.index:
        e=lastfri(x.year,x.month)
        if x>e: n=x+pd.offsets.MonthBegin(1); e=lastfri(n.year,n.month)
        ex.append(e)
    p['dte']=[(e-x).days for e,x in zip(ex,p.index)]; p['rf']=bill(p.index); p['b']=p.F/p.S-1; p['days']=np.r_[0,np.diff(p.index.values).astype('timedelta64[D]').astype(int)]; p['tb']=p.rf.shift(1).fillna(0)*p.days/365
    p['yb']=(p.b*365/p.dte.where(p.dte>=5)).dropna().rolling(5).median().reindex(p.index).ffill()
    S_,F_,d=p.S.values,p.F.values,p.dte.values; r=np.zeros(len(p))
    for t in range(1,len(p)):       # future's day; on settlement day it ends at spot; next month taken over at next close's yearly basis
        a=t-1; r[t]=S_[t]/S_[a]-1-p.b.values[t]*p.days.values[t]/max(d[t],1) if d[a]==0 else (S_[t] if d[t]==0 else F_[t])/F_[a]-1
    p['fr']=r; return p
def state(yb,rf,enter=None,leave=None):
    """file rule: in above 10%, out below bills; enter/leave = points above bills"""
    st=0; o=[]
    for x,r in zip(yb,rf):
        if np.isfinite(x):
            if st==0 and x>(.10 if enter is None else r+enter): st=1
            elif st==1 and x<(r if leave is None else r+leave): st=0
        o.append(st)
    return pd.Series(o,yb.index)
def pair(ix,want,rc,rs,tb,lev=1,k=1.,band=.05,c=5e-4):
    """want: held from this close on (already lagged). rc, rs: day returns of coin fund and short fund. Returns extra above bills per day on the money: main (pair put back daily, less real band cost), with drift, and cost"""
    w=lev/(1+lev); n=len(ix); ex=np.zeros(n); pure=np.zeros(n); cost=np.zeros(n); a=b=0.; E=1.; resets=0
    rc,rs,tb,want=(np.asarray(x,float) for x in(rc,rs,tb,want))
    for t in range(1,n):
        E0=E
        if a>0: pure[t]=w*rc[t]+(1-w)*rs[t]-tb[t]
        E+=a*rc[t]+b*rs[t]+(E0-a-b)*tb[t]; a*=1+rc[t]; b*=1+rs[t]; f=0.; on=want[t]>0
        if on and a==0: f=c*E; a,b=w*E,(1-w)*E
        elif not on and a>0: f=c*(a+b); a=b=0.
        elif on and abs(a-lev*b)/E>band: f=c*(abs(a-w*E)+abs(b-(1-w)*E)); a,b=w*E,(1-w)*E; resets+=1
        f*=k; E-=f; cost[t]=f/E0; ex[t]=E/E0-1-tb[t]
    r=pd.DataFrame(dict(main=pure-cost,drift=ex,cost=cost,want=want),ix); r.attrs['resets']=resets; return r
def stat(x,a=None,z=None):
    x=x.loc[a:z]; y=((x.index[-1]-x.index[0]).days+1)/365.25; g=(x.index-x.index[0]).days//91; B=x.groupby(g).sum(); B=B.iloc[:-1] if len(B)>4 else B; m=100*x.sum()/y; se=100*B.std()/len(B)**.5*365.25/91; e=(1+x).cumprod()
    return round(float(m),2),round(float(se),2),round(100*float((1-e/np.maximum(e.cummax(),1)).max()),2)
def years(x): y=x.groupby(x.index.year); return {int(a):round(100*float(g.sum()),2) for a,g in y}
