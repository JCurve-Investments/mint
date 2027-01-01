from my import *
g=np.log(ny('xauusd').c[:'2013-01-02']); o=np.log(pd.read_parquet('/tmp/g7/old/raw.parquet').c); o.index=o.index.as_unit('ns'); o=o['2009-03-16':]
G=g.reindex(pd.date_range('2009-03-01','2013-01-02',freq='min'),method='ffill',limit=5); gv=G.values; g0=G.index[0]
pos=((o.index-g0)//pd.Timedelta(minutes=1)).values; res=[]
days=o.index.normalize(); wk=days.to_period('W')
Ls=list(range(-60,541,60))
A=np.array([np.abs(o.values-gv[np.clip(pos-L,0,len(gv)-1)]) for L in Ls]).T*1e4
b=pd.DataFrame(A,columns=Ls).groupby(wk).median(); n=pd.DataFrame(dict(lag=b.idxmin(axis=1),gap=b.min(axis=1))); n['run']=(n.lag!=n.lag.shift()).cumsum()
n['w']=n.index.start_time.date; print(n.groupby('run').agg(lag=('lag','first'),n=('lag','size'),gap=('gap','median'),first=('w','first'),last=('w','last')).to_string())
# within days: is lag constant? fraction of bars per month in best lag
