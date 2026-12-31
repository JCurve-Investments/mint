import pandas as pd,numpy as np,sys
b=pd.read_parquet('/tmp/bk/flows/btc.parquet'); cb=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',index_col=0,parse_dates=True)
Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m']); D=pd.DatetimeIndex(sorted(Y[Y.m=='SPY'].date.pipe(pd.to_datetime))); D=D[(D<'2025-07-01')&(D>='2015-07-22')].as_unit('ns')
def at(o,days,m,tz='America/New_York'):
    t=(pd.DatetimeIndex(days)+pd.Timedelta(minutes=m)).tz_localize(tz,nonexistent='shift_forward',ambiguous=True).tz_convert('UTC').tz_localize(None).as_unit('ns'); i=o.index.as_unit('ns').get_indexer(t,method='ffill',tolerance=pd.Timedelta('10min') if len(o)>2e5 else pd.Timedelta('0min')); return np.where(i>=0,o.values[np.maximum(i,0)],np.nan)
def F(o,days,H,tz='America/New_York',delay=1):
    p=pd.Series(at(o,days,H,tz),days); q=pd.Series(at(o,days,H-60,tz),days); e=pd.Series(at(o,days,H-60+delay,tz),days); x=np.log(q/p.shift()); y=np.log(p/e); a=pd.Series(at(o,days,H+1 if delay else H,tz),days); z=pd.Series(at(o,days,H+960,tz),days)
    r=pd.DataFrame(dict(x=x,y=y,full=np.log(p/p.shift()),aft=np.log(z/a)))
    r['mom']=np.sign(r.x)*r.y; r['rev']=-np.sign(r.full)*r.aft; return r.replace([np.inf,-np.inf],np.nan).dropna()
def m(s): # basis points a day, error with months as blocks
    s=s.dropna(); k=s.groupby(s.index.to_period('M')).sum(); n=len(s); mu=s.mean(); kk=k-s.groupby(s.index.to_period('M')).size()*mu; return '%+.1f (%.1f)'%(1e4*mu,1e4*(kk**2).sum()**.5/n)
def link(r): return '%+.3f'%np.corrcoef(np.clip(r.x/r.x.std(),-3,3),np.clip(r.y/r.y.std(),-4,4))[0,1]
odd=lambda i: pd.DatetimeIndex(i).isocalendar().week.values.astype(int)%2==1
if __name__=='__main__':
    S='2023-06-27'; r=F(b.o,D,960); o=r[(r.index>=S)&odd(r.index)]
    print('B1 MAIN odd weeks: n',len(o),'gross bp a day',m(o.mom),'link',link(o),'after',m(o.rev),'net taking %.1f resting %.1f'%(1e4*o.mom.mean()-12,1e4*o.mom.mean()-6)); 
    for n,q in (('to Jan 24',o[:'2024-01-10']),('since US funds',o['2024-01-11':])): print('  ',n,len(q),m(q.mom),link(q),'after',m(q.rev))
    pre=r[r.index<S]; print('PLACEBO before, minutes 2017-23',len(pre),m(pre.mom),link(pre),'after',m(pre.rev),{str(y):m(q.mom) for y,q in pre.groupby(pre.index.year)})
    rc=F(cb.open,D,960,delay=0); rc=rc[:'2017-08-17']; print('Coinbase 2015-17',len(rc),m(rc.mom),link(rc),'after',m(rc.rev))
    A=pd.date_range(S,'2025-06-29'); w=F(b.o,A,960); w=w[(w.index.dayofweek>=5)&odd(w.index)]; print('PLACEBO weekends',len(w),m(w.mom),link(w),'after',m(w.rev))
    T=[]
    for h in range(24):
        q=F(b.o,D,h*60); f=q[(q.index>=S)&odd(q.index)]; g=q[q.index<S]; T.append((h,1e4*f.mom.mean(),m(f.mom),link(f),m(g.mom),link(g),m(f.rev)))
    T=pd.DataFrame(T,columns=['NY','g','odd fund era','link','before','link0','after']).set_index('NY'); print(T.drop(columns='g').to_string()); print('rank of 16:00:',int(T.g.rank(ascending=False)[16]))
    l=F(b.o,D,960,'Europe/London'); q=l[(l.index>=S)&odd(l.index)]; print('16 London: fund era',m(q.mom),link(q),'before',m(l[l.index<S].mom))
    A=pd.date_range('2017-08-18','2025-06-29'); q=F(b.o,A,480,'UTC'); print('Deribit 08 UTC',{n:(m(x.mom),link(x)) for n,x in (('2017-20',q[:'2020']),('2021 to Jun23',q['2021':'2023-06-26']),('odd since',q[(q.index>=S)&odd(q.index)]))})
    f=pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv',index_col=0,parse_dates=True).iloc[:,0]; f.index=f.index.round('h'); k=f.shift()-1e-4*0; t=f.index; O=b.o.reindex(b.index.union(t)).ffill(); g=lambda mi: O.reindex(t+pd.Timedelta(minutes=mi),method='ffill').values
    s=np.sign(k.values-f.shift(1).rolling(270).median().values); fr=pd.DataFrame(dict(b=-s*np.log(g(0)/g(-59)),a=s*np.log(g(60)/g(1))),index=t).dropna(); fr0=pd.DataFrame(dict(b=-np.sign(k.values)*np.log(g(0)/g(-59)),a=np.sign(k.values)*np.log(g(60)/g(1))),index=t).dropna()
    for n,x in (('plain sign',fr0),('against 90-day middle',fr)): print('funding',n,{p:(m(v.b),m(v.a)) for p,v in (('2020-22',x[:'2022']),('odd 2023-',x['2023':][odd(x['2023':].index)]))})
