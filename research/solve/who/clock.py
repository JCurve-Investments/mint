"""Second design and gold: whose hours made the move. usage: clock.py btc|gold early|late"""
from test import *
import importlib.util
def part(a,b): # a,b: log move of the part and of the rest, per day
    q=lambda x,N:x.rolling(N).sum()/(x.rolling(365,min_periods=250).std()*N**.5)
    return lambda N:std(q(a,N)-q(b,N))
def btc(f='/tmp/who/bfx/h.csv'):
    if 'bfx' in f: h=pd.read_csv(f); ix=pd.to_datetime(h.t,unit='ms'); s=pd.Series(h.c.values,ix+pd.Timedelta(hours=1))
    else: h=pd.read_csv(f,parse_dates=['open_time']); s=pd.Series(h.close.values,h.open_time+pd.Timedelta(hours=1))
    s=s[~s.index.duplicated()].sort_index(); s=s.reindex(pd.date_range(s.index[0].ceil('h'),s.index[-1],freq='h')).ffill(limit=6); r=np.log(s).diff(); o=(r.index-pd.Timedelta(hours=1)); ny=o.tz_localize('UTC').tz_convert('America/New_York'); sg=o.tz_localize('UTC').tz_convert('Asia/Singapore')
    d=o.normalize(); M={'US':(ny.hour>=9)&(ny.hour<16)&(ny.weekday<5),'Asia':(sg.hour>=9)&(sg.hour<17)&(sg.weekday<5),'weekend':o.weekday>=5}
    G=lambda m:r.where(m,0).fillna(0).groupby(d).sum()
    return {k:part(G(m),G(~m)) for k,m in M.items()}
def gold(sym='xauusd',y='/tmp/core/y_GLD.csv'):
    sp=importlib.util.spec_from_file_location('fl',R+'doors/facts/lib.py'); L=importlib.util.module_from_spec(sp); sp.loader.exec_module(L); d=L.hd(sym); s=np.log(d if isinstance(d,pd.Series) else d.iloc[:,0]); ix=pd.bdate_range('2009-03-16','2025-03-21')
    def at(D,h,tz): t=(D+pd.Timedelta(h+':00')).tz_localize(tz).tz_convert('UTC').tz_localize(None); x=s.reindex(s.index.union(t)).ffill(limit=12); return pd.Series(x.reindex(t).values,D)
    c=at(ix,'16:00','America/New_York').ffill(limit=3); tot=c.diff(); P={'Asia':('09:00','15:30','Asia/Shanghai'),'London':('08:00','13:00','Europe/London'),'US':('08:30','16:00','America/New_York')}
    o={}
    for k,(a,b,tz) in P.items(): m=(at(ix,b,tz)-at(ix,a,tz)).fillna(0); o[k]=part(m,tot.fillna(0)-m)
    return o
if __name__=='__main__':
    w,mode=sys.argv[1:3]
    if w=='btc':
        K=btc(); C=ctl(lp,sw); L,S,W,main=lp,sw,{'early':slice('2014','2018'),'late':Zs['late'],'all':slice('2014','2025-06-30')},'US'; lag=2
    else:
        x=pd.read_csv('/tmp/core/y_GLD.csv',index_col=0,parse_dates=True); col=[c for c in x if c.lower().startswith('adj')] or [c for c in x if 'close' in c.lower()]; x=x[col[0]]; x=x[x.index<'2025-07-01'] if x.index.tz is None else x; L=np.log(x); S=L.diff().rolling(60).std(); C=ctl(L,S); K={k:(lambda f:lambda N:f(N).reindex(L.index))(f) for k,f in gold().items()}; W,main={'early':slice('2010','2016'),'late':slice('2017','2025-03-14'),'all':slice('2010','2025-03-14')},'Asia'
    Y=fwd(L,S,5)
    if mode=='early':
        for k in K:
            for N in(5,20,60): show(f'{k} part over {N} days > 5',link(K[k](N).reindex(L.index).shift(1),Y,C,W['early']))
    else:
        N=int(sys.argv[3])
        for nm in('late','all'):
            z=W[nm]; print('##',w,nm)
            for k in [main]+[q for q in K if q!=main]: show(f'{"MAIN " if k==main else ""}{k} part over {N} > 5',link(K[k](N).reindex(L.index).shift(1),Y,C,z))
            if w=='btc': show('U4 US over 5 days (minus expected)',link(K['US'](5).reindex(L.index).shift(1),Y,C,z)); show('U5 Asia over 20 days (plus expected)',link(K['Asia'](20).reindex(L.index).shift(1),Y,C,z))
            c=K[main](N).reindex(L.index)
            for n in(5,20,60):
                if n!=N: show(f'shown {main} over {n}',link(K[main](n).reindex(L.index).shift(1),Y,C,z))
            for k in(1,20): show(f'main > {k}',link(c.shift(1),fwd(L,S,k),C,z))
            show('main no waiting',link(c,Y,C,z)); show('main nothing held equal',link(c.shift(1),Y,C[[]],z)); breaks(c.shift(1),1,L,S,z,nm,cost=5 if w=='btc' else 2)
            if nm=='late': worth((1+.5*c).clip(0,2).shift(2),'btc' if w=='btc' else 'gold',z,'worth '+nm,costs=(5,10) if w=='btc' else (2,4)); c.to_csv(f'{w}_clock_daily.csv',float_format='%.4f')
        if w=='btc': k2=btc('/tmp/ext/coinbase_btcusd_1h.csv')['US'](N).reindex(L.index); show('Coinbase hours, late',link(k2.shift(1),Y,C,W['late']))
        else:
            s2=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','adj']); s2=s2[(s2.m=='SLV')&(s2.date<'2025-07-01')].set_index('date').adj; l2=np.log(s2); q=l2.diff().rolling(60).std(); k2=gold('xagusd')['Asia'](N).reindex(l2.index)
            for nm in W: show('silver '+nm,link(k2.shift(1),fwd(l2,q,5),ctl(l2,q),W[nm]))
