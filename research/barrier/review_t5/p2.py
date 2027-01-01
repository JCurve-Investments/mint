from core import *
import glob
p=price(); s=obm('supply_btc'); S=obm('spent_value_ge365d_btc'); W=zlog(S,s); Y=zlog(obm('spent_value_lt155d_btc'),s); lp=np.log(p); r=lp.diff()
m=lambda k:lp.diff(k); y=lp.shift(-5)-lp; sw=lambda k:np.log(r.rolling(k).std())
tot=zlog(obm('spent_value_btc'),s); tx=zlog(obm('tx_count'),s); P2=(E1_,E2_)
b=obm('spent_value_age_band_btc',None); c=[x for x in b if x.startswith('spent_value')]; print(c)
h=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',parse_dates=['open_time']).set_index('open_time'); h=h[h.index<'2025-07-01']
print('coinbase columns',h.columns.tolist())
def show(n,x,y=y,C=None,w=P2,hh=5,B=0,step=3):
    C=[m(30),Y.shift(1)] if C is None else C; o=[]
    for a,e in w:
        t=test(x,y,C,a,e,B=B,step=step,h=hh); o.append('%+.3f (%.3f) t %+.1f'%(t['link'],t['se_shift'],t['t']))
    print(f'{n:52s}',' | '.join(o),flush=True)
x=W.shift(1)
print('## controls'); show('none',x,C=[pd.Series(0.,p.index)*0+1]) if 0 else None
show('30-day move only',x,C=[m(30)]); show('5/20/30/60/120 moves',x,C=[m(k) for k in(5,20,30,60,120)])
ab=[m(k).abs() for k in(5,20,30,60)]; show('absolute moves and swings',x,C=[m(30)]+ab+[sw(7),sw(20),sw(60)])
full=[m(k) for k in(5,20,30,60,120)]+ab+[sw(7),sw(20),sw(60),Y.shift(1),tot.shift(1),tx.shift(1)]
show('ALL: moves, abs, swings, young, total spent, tx count',x,C=full,B=300)
adr=pd.read_csv('/tmp/rt5/cm/btc.csv',index_col='time',parse_dates=True).asfreq('D'); print([c_ for c_ in adr if 'vol' in c_.lower() or 'Flow' in c_ or 'MVRV' in c_])
ex=zlog(adr.AdrActCnt,s); mv=np.log(adr.CapMVRVCur); show('ALL + active addresses + price over cost (MVRV)',x,C=full+[ex.shift(1),mv.shift(1)])
if 'FlowInExNtv' in adr: fl=zlog(adr.FlowInExNtv,s); show('ALL + exchange inflow',x,C=full+[fl.shift(1)]); show('exchange inflow itself',fl.shift(1)); print('link W with inflow',W.corr(fl,method='spearman'))
print('links of W with past 30-day move, abs 30, swing20, total',[round(W.corr(q,method='spearman'),2) for q in(m(30),m(30).abs(),sw(20),tot)])
print('## window'); [show(f'{k} days',zlog(S,s,k).shift(1)) for k in(3,5,7,10,14)]
print('## horizon'); [show(f'{k} days',x,lp.shift(-k)-lp,hh=k) for k in(1,2,3,5,7,10,15,20)]
print('## lateness'); [show(f'{k} days',W.shift(k)) for k in(0,1,2,3,5)]
print('## ages')
g={'6m-1y':['6m_1y'],'1-2y':['1y_2y'],'2-3y':['2y_3y'],'3-5y':['3y_5y'],'>2y':['2y_3y','3y_5y','5y_7y','7y_10y','10y_plus'],'>3y':['3y_5y','5y_7y','7y_10y','10y_plus'],'>5y':['5y_7y','7y_10y','10y_plus'],'>6m':['6m_1y','1y_2y','2y_3y','3y_5y','5y_7y','7y_10y','10y_plus'],'3m-6m':['3m_6m']}
for n,k in g.items():
    q=b[[z for z in c if any(u in z for u in k)]].sum(axis=1); show(n,zlog(q,s).shift(1),w=P2 if n not in('>5y',) else (('2015-01-01','2018-12-31'),E2_))
show('>=155 days',zlog(obm('spent_value_ge155d_btc'),s).shift(1)); show('old share of all spent',zlog(S,obm('spent_value_btc').rolling(7).sum()).shift(1))
show('count-capped: day value cut at its 365-day 90% point',zlog(pd.concat([S,S.rolling(365).quantile(.9)],axis=1).min(axis=1),s).shift(1))
print('## entry hours later, Coinbase, mid-2015 on')
for k in(0,12,24):
    cl=np.log(h.close.copy()); cl.index=cl.index+pd.Timedelta(hours=1); q=cl[cl.index.hour==k]; q.index=q.index.normalize()-pd.Timedelta(days=1); q=q.asfreq('D').ffill(); show(f'+{k} h' if k<24 else '+24 h (one more day)',x,q.shift(-5)-q,w=(('2015-08-01','2018-12-31'),E2_)) if k<24 else show('+24 h',x,(lp.shift(-6)-lp.shift(-1)),w=(('2015-08-01','2018-12-31'),E2_),hh=6)
print('## leave out each year')
for (a,e) in P2:
    o=[]
    for yr in range(int(a[:4]),int(e[:4])+1):
        d=pd.concat([x,y,m(30),Y.shift(1)],axis=1).loc[a:pd.Timestamp(e)-pd.Timedelta(days=5)].dropna(); k=d.index.year!=yr; v=d.values; u=v[~k]; o.append((yr,round(plink(v[k,0],v[k,1],v[k,2:]),3),round(plink(u[:,0],u[:,1],u[:,2:]),3)))
    print('year, without it, alone',o)
