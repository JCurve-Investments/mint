"""S1 data: daily payments and price moves (01:00 to 01:00 UTC) of both contracts and spot, 49 coins. Rebuilds coin-margined funding before July 2022 from the premium index."""
import numpy as np,pandas as pd,hashlib
B='/tmp/bk/structure/'; END=pd.Timestamp('2025-07-01')
half=lambda c:'A' if int(hashlib.md5(c.encode()).hexdigest(),16)%2==0 else 'B'
def day(t): return (pd.to_datetime(t,unit='s')-pd.Timedelta(seconds=3700)).dt.normalize()   # payment at 08,16 of D and 00 of D+1 -> D
def pay(d): d=d[pd.to_datetime(d.t,unit='s')<END].copy(); d['d']=day(d.t); return d.groupby(['d','b'],observed=True).f.sum().unstack()
def build():
    f=pd.read_parquet(B+'cmf.parquet'); f=f.drop_duplicates(['s','t']); f['b']=f.s.astype(str).str.split('USD_').str[0]; real=pay(f)
    p=pd.read_parquet(B+'cmp.parquet'); p=p.drop_duplicates(['s','t']); p['b']=p.s.astype(str).str.split('USD_').str[0]; p['x']=(p.o+p.c)/2; p['k']=p.t//28800; p['w']=(p.t%28800)//3600+1; p['xw']=p.x*p.w
    g=p.groupby(['b','k']).agg(xw=('xw','sum'),w=('w','sum'),n=('w','size')).reset_index(); g=g[g.n>=6]; P=g.xw/g.w; g['f']=P+np.clip(.0001-P,-.0005,.0005); g['t']=(g.k+1)*28800; reb=pay(g)
    n8=g.assign(d=day(g.t)).groupby(['d','b']).size().unstack(); reb=reb.where(n8==3)
    u=pd.read_parquet('/tmp/e8/raw/income/funding.parquet'); u['b']=u.s.str.replace('USDT',''); C=real.columns; u=u[u.b.isin(C)]; um=pay(u)
    idx=pd.date_range('2020-08-01','2025-06-30'); real,reb,um=[x.reindex(index=idx,columns=C) for x in(real,reb,um)]
    def px(k,suf):
        d=pd.read_parquet(B+k+'.parquet',columns=['s','t','o','q']); d['b']=d.s.astype(str).str.replace(suf,''); d['T']=pd.to_datetime(d.t,unit='s'); d=d[d['T'].dt.hour==1]; o=d.groupby([d['T'].dt.normalize(),'b']).o.first().unstack(); return o.reindex(index=pd.date_range('2020-08-01','2025-07-01'),columns=C)
    P={k:px(a,b) for k,a,b in(('cm','cm1h','USD_PERP'),('um','um1h','USDT'),('sp','sp1h','USDT'))}
    # a dead coin contract keeps a frozen price and no trades in the archive: count it only while it trades
    d=pd.read_parquet(B+'cm1h.parquet',columns=['s','t','c','q']).drop_duplicates(['s','t']); d['b']=d.s.astype(str).str.replace('USD_PERP',''); d['v']=d.q*d.c; d['T']=day(d.t+3700); P['vol']=d.groupby(['T','b']).v.sum().unstack().reindex(index=pd.date_range('2020-08-01','2025-07-01'),columns=C)
    return real,reb,um,P
if __name__=='__main__':
    real,reb,um,P=build(); v=P['vol']>0; live=(v&v.shift(1).fillna(False).astype(bool)&P['cm'].notna()&P['cm'].shift(-1).notna()&P['um'].notna()&P['um'].shift(-1).notna()).reindex(real.index); real,reb,um=[x.where(live) for x in(real,reb,um)]; ok=real.notna()&reb.notna(); a,b=real.where(ok).stack(),reb.where(ok).stack(); d=(a-b)*36500
    print('payments real/rebuilt: days',len(a),'link',round(np.corrcoef(a,b)[0,1],3),'mean real',round(a.mean()*36500,2),'mean rebuilt',round(b.mean()*36500,2),'mean abs diff',round(d.abs().mean(),2))
    m=(real.where(ok).rolling(30).mean()-reb.where(ok).rolling(30).mean()).stack()*36500; print('30-day mean diff: rms',round((m**2).mean()**.5,2),'by year',(real.where(ok)-reb.where(ok)).stack().groupby(lambda i:i[0].year).mean().mul(36500).round(2).to_dict())
    F=real.fillna(reb); G=(F-um)*365
    pd.to_pickle(dict(real=real,reb=reb,cm=F,um=um,P=P),B+'s1.pkl')
    A=[c for c in F if half(c)=='A']; print('half A',len(A),A)
    # development only from here
    g=G[A][:'2023-12-31']; print('coins with data (dev) at year ends',g.notna().sum(axis=1).resample('YE').last().to_dict()); print('dev gap mean/abs 30d by year',(100*g.stack().groupby(lambda i:i[0].year).mean()).round(1).to_dict(),(100*g.rolling(30).mean().abs().stack().groupby(lambda i:i[0].year).mean()).round(1).to_dict())
    last={c:str(P['cm'][c].last_valid_index())[:10] for c in F}; dead={c:str(cm.index[-1])[:10] for c in F for cm in [F[c].dropna()] if len(cm)}; print('dead before the end:',{k:v for k,v in dead.items() if v<'2025-06-28'}); mv=P['vol'].rolling(90).median().iloc[-2].sort_values(); print('median dollar volume a day at the end, millions',(mv/1e6).round(2).to_dict())
