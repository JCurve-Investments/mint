"""Crowding numbers and trend portfolio. Data in /tmp/crowd/raw (never in the project)."""
import numpy as np,pandas as pd
R='/tmp/crowd/raw/'; END=pd.Timestamp('2025-07-01')
Q=pd.date_range('1988-01-01','2025-04-01',freq='QS')                 # first days of the quarters scored
def avail(d):
    d=pd.DatetimeIndex(d); k=np.where(d<'1992-10-01',20,np.where(d<'2000-01-01',13,6))
    for a,b in(('2013-09-24','2013-10-31'),('2018-12-18','2019-03-01'),('2023-01-24','2023-03-15')): k=np.where((d>=a)&(d<=b),42,k)
    return d+pd.to_timedelta(k,'D')
def cot(f='legacy'):
    x=pd.read_parquet(R+f+'.parquet').sort_values(['m','code','d']); x=x[(x.d<END)&(x.oi>0)]; out=[]
    for (m,c),u in x.groupby(['m','code']):
        u=u.set_index('d').copy(); u['x']=(u.l-u.s)/u.oi; r=u.x.rolling('1095D',min_periods=30); u['z']=((u.x-r.mean())/r.std()).clip(-3,3); u['gross']=(u.l+u.s+2*u.sp)/(2*u.oi)
        p=u.gross.copy(); p.index=p.index+pd.Timedelta(days=364); u['dg']=u.gross-p.reindex(u.index,method='nearest',tolerance=pd.Timedelta(days=10)).values; out.append(u.reset_index())
    x=pd.concat(out); x['av']=avail(x.d); return x[x.g!='btc']
def snap(x,t,age=45):                                                 # last usable report of each market before t; of two codes the larger one with a z
    u=x[(x.av<t)&(x.d>=t-pd.Timedelta(days=age))&x.z.notna()].sort_values('d'); u=u.groupby('code').last().sort_values('oi'); return u.groupby('m').last()
def gmean(v,g,ng=4,nm=15):
    v=v.dropna(); 
    if len(v)<nm: return np.nan
    k=v.groupby(g.reindex(v.index)).mean(); return k.mean() if len(k)>=ng else np.nan
def aqr():
    a=pd.read_csv(R+'aqr.csv',parse_dates=['date']).set_index('date'); a=a[a.index<END]; a.index=a.index.to_period('M').to_timestamp(); s=a.TSMOM; vol=s.rolling(36).std().shift(1)*3**.5; q=s.resample('QS').sum(min_count=3); v=vol.reindex(q.index); return pd.DataFrame(dict(Y=q/v,y1=(s.rolling(12).sum().shift(1)).reindex(q.index)/(2*v),yq=(s.rolling(3).sum().shift(1)).reindex(q.index)/v))
YA={'metal':'GC=F SI=F HG=F PL=F PA=F','energy':'CL=F HO=F RB=F NG=F','farm':'ZC=F ZS=F ZW=F ZL=F ZM=F KC=F SB=F CT=F OJ=F LE=F HE=F GF=F','fx':'6E=F 6J=F 6B=F 6C=F 6A=F 6S=F 6M=F 6N=F DX-Y.NYB','rate':'ZB=F ZN=F ZF=F ZT=F','share':'^GSPC ^N225 DIA IJR ^FTSE ^GDAXI ^HSI'}
NM={'^GSPC':'ES','^N225':'NK','DIA':'YM','IJR':'RTY','DX-Y.NYB':'DX'}
def rolls(m,I):
    """days on which the continuous front contract may change, one day either side"""
    o=[];B=pd.offsets.BDay
    def add(t): o.extend([t,t+B(1),t+B(2)])                            # t = expiry; the jump shows the day after
    for p in pd.period_range('2000-01','2025-06',freq='M'):
        f=p.to_timestamp(); e=(f+pd.offsets.BMonthEnd(0)).normalize(); k=p.month
        if m=='CL=F': d=f+pd.Timedelta(days=24); d=d if d.weekday()<5 else d-B(1); add(d-B(3))
        elif m in('HO=F','RB=F'): add(e)
        elif m=='NG=F': add(e-B(2))
        elif m in('ZC=F','ZW=F') and k in(3,5,7,9,12) or m in('ZS=F','ZL=F','ZM=F') and k in(1,3,5,7,8,9,10,11,12): add(f+pd.Timedelta(days=14)-B(1))
        elif m=='LE=F' and k%2==0: add(e)
        elif m=='HE=F' and k in(2,4,5,6,7,8,10,12): add(f-B(1)+B(10))
        elif m=='GF=F' and k in(1,3,4,5,8,9,10,11): add(e-pd.Timedelta(days=(e.weekday()-3)%7))
        elif m=='SB=F' and k in(2,4,6,9): add(e)
        elif m=='KC=F' and k in(3,5,7,9,12): add(e-B(8))
        elif m=='CT=F' and k in(3,5,7,10,12): add(e-B(16))
        elif m=='OJ=F' and k in(1,3,5,7,9,11): add(e-B(14))
    return pd.DatetimeIndex(o)
def own(cost=3e-4):
    y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c','adj']); y=y[y.date<END]; g={m:k for k,v in YA.items() for m in v.split()}; y=y[y.m.isin(g)]; y['p']=np.where(y.m.isin(['DIA','IJR']),y.adj,y.c)
    P=y.pivot_table(index='date',columns='m',values='p')['1999':]; P=P[P.index.weekday<5]; P=P.where(P>0); r=P.ffill(limit=5).pct_change(fill_method=None).clip(-.25,.25)
    for m in r: 
        k=r.index.isin(rolls(m,r.index)); r.loc[k&r[m].notna().values,m]=0.
    L=(1+r.fillna(0)).cumprod().where(P.ffill(limit=5).notna()); T=sum(np.sign(L/L.shift(n)-1) for n in(63,126,252))/3; T=T.where(L.shift(252).notna()); vol=r.rolling(60,min_periods=40).std()*252**.5; h=T/vol.clip(lower=.005)
    wk=pd.Series(h.index.weekday,h.index); reb=pd.Series(h.index.to_period('W'),h.index); last=~reb.duplicated(keep='last'); h=h.mul(last.map({True:1.,False:np.nan}).values,axis=0).ffill(limit=6)
    G=pd.Series(g); w=h.copy()
    act=h.notna().T.groupby(G).sum().T; ng=(act>0).sum(axis=1)
    for m in h: w[m]=h[m]/act[G[m]].replace(0,np.nan)/ng.replace(0,np.nan)
    x=w.shift(2)*r; c=(w.fillna(0).diff().abs()*cost).shift(2); net=(x.sum(axis=1)-c.sum(axis=1))[ng.shift(2)>=5]; return net,T,(h.shift(2)*r),G
def rk(a,b): d=pd.DataFrame(dict(a=a,b=b)).dropna(); return (d.a.rank().corr(d.b.rank()),d) 
def link(a,b,seed=1,ctl=None):
    d=pd.DataFrame(dict(a=a,b=b)); 
    if ctl is not None: d=d.join(ctl)
    d=d.dropna(); r=d.rank(); 
    if ctl is not None:
        X=np.c_[np.ones(len(r)),r[ctl.columns]]; 
        for k in 'ab': r[k]=r[k]-X@np.linalg.lstsq(X,r[k],rcond=None)[0]
    A,B=r.a.values,r.b.values; n=len(r); c=np.corrcoef(A,B)[0,1]; z=[np.corrcoef(np.roll(A,k),B)[0,1] for k in range(2,n-1)]; return c,max(1/n**.5,float(np.std(z))),n
