"""T3 second design: one-day premium shock, same-day entry. usage: t3s.py dev|exam"""
import sys; mode=sys.argv[1]; sys.argv=['x','none']; from t3 import *
D=basis('GC=F','xauusd',13*60+29)
if mode=='exam':
    k=pd.read_parquet('/tmp/binfo/duka_gold.parquet'); f=F['GC=F']; f=f[(f.index>='2016-01-05')&(f.index.weekday<5)]; e=front_end(f.index,'GC=F'); tau=(e-f.index).days.values; D2=pd.DataFrame(dict(b=np.log(f/k.mid.reindex(f.index))*1e4,tau=tau,tb=tb.reindex(f.index,method='ffill').values*1e4*tau/365),f.index)
    a=(D.b-D.tb); b=D2.b-D2.tb; j=pd.concat([a,b],axis=1).dropna()['2016':]; print('two spot sources: levels differ by year, bp:',(j[0]-j[1]).groupby(j.index.year).median().round(1).to_dict(),'link of daily changes',round(j.diff().corr(method='spearman').iloc[0,1],2)); print('Dukascopy premium over interest by year:',b.groupby(b.index.year).median().round(1).to_dict(),' middle absolute day change',round(b.diff().abs().median(),1),' spread bp',round(k.sp.median(),1)); D=D2
e=front_end(D.index,'GC=F'); new=np.r_[True,e[1:]!=e[:-1]]; x=(D.b-D.tb).where(~new); dx=x.diff(); q=(dx/dx.rolling(250,min_periods=120).std().shift(1)).clip(-4,4)
g=pd.read_csv('/tmp/e8/raw/y_GLD.csv',parse_dates=['t']).set_index('t').adj[:'2025-06-30']; r=np.log(g).diff().to_frame('G'); Y,past=fwd(r,(1,5)); q=q.reindex(r.index); cut=lambda s:s[:'2016'] if mode=='dev' else s['2017':]; f=lambda v:cut(v).values[:,None]
led('T3s','MAIN premium shock > next day, same-day entry',plink(f(q),f(Y[1].G),lo=60)); led('T3s','same > 5',plink(f(q),f(Y[5].G),lo=60)); led('T3s','link with the same day',plink(f(q),f((r.G/r.G.rolling(60).std())),lo=60))
