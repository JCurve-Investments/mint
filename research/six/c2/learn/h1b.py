"""H1 extras. python3 h1b.py sim | coins build | coins dev | coins exam"""
import sys; A=sys.argv[1:]; from h1 import *; import warnings; warnings.filterwarnings('ignore')
if A[0]=='sim':
    g=np.random.default_rng(5); R=[]
    for w in range(24):
        ix=pd.bdate_range('2009-01-01','2016-12-31'); ix=pd.DatetimeIndex(np.add.outer(ix.values,np.arange(0,24*60,5).astype('timedelta64[m]')).ravel()); vol=np.exp(np.repeat(pd.Series(g.normal(0,.35,len(ix)//288)).ewm(halflife=20).mean().values*2,288)); c=pd.Series(np.exp(np.cumsum(g.normal(0,.0005,len(ix))*vol)),ix); c.attrs['all']=False
        z=pd.DataFrame({b:quarter(strength(c,b,f),m) for b,(f,m) in SP.items()}); R.append(z.corr()['1D'])
    R=pd.DataFrame(R); print('pure chance prices (no trend at any speed): link of SLOW with 5min, 30min, 3h in the SAME quarter',R.mean().round(3).to_dict(),'error',(R.std()/len(R)**.5).round(3).to_dict())
    Z=pd.read_pickle('/tmp/c2learn/h1.pkl'); P=panel(Z,ALL,'2009Q2','2016Q4'); d=P[['m','5min','30min','3h','1D']].dropna(); print('real, development',(d.drop(columns='m')-d.groupby('m').transform('mean')).corr()['1D'].round(3).to_dict())
else:
    SPC={'1h':(True,1500),'3h':(True,500),'1D':(False,70)}
    if A[1]=='build':
        h=pd.read_parquet('/tmp/bk/um/h.parquet',columns=['t','c','s']); h=h[h.t<'2025-07-01']; h['s']=h.s.astype(str); O={}
        for s,g in h[h.s.str.endswith('USDT')].groupby('s'):
            k=s[:-4]
            if len(g)<24*450 or k in('BTCDOM','DEFI','USDC','PAXG','XAU','BTCST'): continue
            c=g.drop_duplicates('t').set_index('t').c.sort_index(); c=c[c>0]; c=c.reindex(pd.date_range(c.index[0],c.index[-1],freq='h')).ffill(limit=3).dropna(); c.index=c.index+pd.Timedelta('1h'); d=(c.diff()==0).rolling(240).mean()
            if (d>.9).any(): c=c[:(d>.9).idxmax()-pd.Timedelta('10D')]
            if len(c)<24*400 or (c/c.shift(24)-1).abs().max()>12: continue
            c.attrs['all']=True
            for b,(f,m) in SPC.items(): O[(k,b)]=quarter(strength(c,b,f),m)
        pd.DataFrame(O).to_pickle('/tmp/c2learn/h1c.pkl'); print(len(O)//3,'coins')
    else:
        Z=pd.read_pickle('/tmp/c2learn/h1c.pkl'); a,b=('2020Q1','2021Q4') if A[1]=='dev' else ('2022Q1','2025Q2'); R=[]
        for s in Z.columns.levels[0]:
            z=Z[s].copy(); z['F']=z[['1h','3h']].mean(axis=1,skipna=False); z['m']=s; R.append(z)
        P=pd.concat(R); P.index.name='q'; P=P.reset_index(); P['A']=P.groupby('q').F.transform('mean'); P=P.sort_values(['m','q'])
        for c in('F','1h','3h','1D','A'): P[c+'1']=P.groupby('m')[c].shift(1)
        P=P[(P.q>=pd.Period(a))&(P.q<=pd.Period(b))]; nc=P[P.m!='BTC']; print(a,b,'coins',P.m.nunique(),'mean z',{c:P[c].mean().round(3) for c in('1h','3h','1D')})
        import h1
        def rr(P,y,x):   # five quarters at least
            d=P[['q','m',y,x]].dropna(); d=d[d.groupby('m')[y].transform('size')>=5]; Y=d[y]-d.groupby('m')[y].transform('mean'); X=d[x]-d.groupby('m')[x].transform('mean'); b=(X*Y).sum()/(X*X).sum(); u=(X*(Y-b*X)).groupby(d.q).sum(); G=len(u); return b,(u**2).sum()**.5/(X*X).sum()*(G/(G-1))**.5,len(d),G
        for n,y,x in(('FAST lasts','F','F1'),('same quarter','1D','F'),('MAIN next quarter','1D','F1'),('1h','1D','1h1'),('3h','1D','3h1'),('SLOW lasts','1D','1D1'),('all coins mean, next quarter','1D','A1')): b_,s,n_,G=rr(nc,y,x); print(f'{n:30s} slope {b_:+.3f} ({s:.3f}) t {b_/s:+.1f} n {n_} q {G}')
        B=P[P.m=='BTC'][['q','1D','A1','F1']].dropna(); print('Bitcoin SLOW next quarter on mean of all coins FAST: corr',B['1D'].corr(B.A1).round(2),'own',B['1D'].corr(B.F1).round(2),'n',len(B))
