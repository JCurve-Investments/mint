"""T2 Bitfinex margin longs and shorts, Bitcoin. usage: t2.py dev|exam"""
from lib import *
mode=sys.argv[1]; rd=lambda s:(lambda d:pd.Series(d.v.values,pd.to_datetime(d.t,unit='ms')))(pd.read_parquet(f'/tmp/binfo/bfx/{s}.parquet'))
h=pd.concat([pd.read_csv('/tmp/ext/'+f,parse_dates=['open_time']).set_index('open_time') for f in('coinbase_btcusd_1h.csv','binance_btcusdt_1h.csv')]); h=h[~h.index.duplicated()].sort_index()
D=pd.date_range('2016-11-07','2025-06-30'); day=lambda s:s.resample('D').last().reindex(D).ffill(limit=3)      # last reading of the day
lg,st=day(rd('long')),day(rd('short')); net=lg-st
p=h.close[h.index.hour==0]; p.index=p.index.normalize()-pd.Timedelta(days=1); p=p[~p.index.duplicated()].reindex(pd.date_range('2016-06-01','2025-06-30')).ffill(limit=3)   # label D: price 00:59 after day D, one hour after the reading
r=np.log(p).diff().to_frame('B'); Y,past=fwd(r,(1,5,20)); z=lambda x,k=5:(lambda d:(d/d.rolling(180,min_periods=120).std().shift(1)).clip(-4,4))(x.diff(k)); cut=lambda s:s[:'2020'] if mode=='dev' else s['2021':]; f=lambda s:cut(s.reindex(D)).values[:,None]; kw=dict(lo=60)
print('longs, shorts by year (coins):',{y:(int(lg[str(y)].median()),int(st[str(y)].median())) for y in range(2016,2026)})
led('T2','MAIN net margin 5-day change > 5 days',plink(f(z(net)),f(Y[5].B),**kw))
for k in(1,20): led('T2',f'same > {k}',plink(f(z(net)),f(Y[k].B),**kw))
led('T2','net of past 5 and 20 day moves',plink(f(z(net)),f(Y[5].B),[f(past[5].B),f(past[20].B)],**kw)); led('T2','longs alone > 5',plink(f(z(np.log(lg))),f(Y[5].B),**kw)); led('T2','shorts alone > 5',plink(f(z(np.log(st))),f(Y[5].B),**kw)); led('T2','link with past 5 days',plink(f(z(net)),f(past[5].B),**kw))
s=breaks(p.to_frame('B'),r).B; e=pd.DataFrame(dict(D=p.index,s=s.values,w=z(net,20).reindex(p.index).values,y20=Y[20].B.values,y5=Y[5].B.values)); e=e[(e.s!=0)&e.D.isin(cut(pd.Series(0,D)).index)]
for c in('w','y20','y5'): e[c]*=e.s
led('T2b','MAIN 20-day margin change, signed, at breaks > 20',blink(e,'w','y20')); led('T2b','same > 5',blink(e,'w','y5')); led('T2b','ups only > 20',blink(e[e.s>0],'w','y20'))
