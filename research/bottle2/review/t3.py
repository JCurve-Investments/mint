import numpy as np,pandas as pd; END=pd.Timestamp('2025-07-01')
# N1, own code: same report, own past-year norm, against sectors-free cross-section, Monday close + 5 sessions
C=pd.read_parquet('/tmp/bk/cot.parquet'); C['d']=pd.to_datetime(C.d); C=C[C.d<END]; print('report weekdays',C.d.dt.dayofweek.value_counts().to_dict(),'markets',C.m.nunique())
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c']); y['date']=pd.to_datetime(y.date).astype('datetime64[ns]'); y=y[(y.date<END)&y.m.str.endswith('=F')]; P=y.pivot_table(index='date',columns='m',values='c'); P.columns=[c[:-2] for c in P]; P=P[[c for c in C.m.unique() if c in P]]; P=P.where(P>0); lr=np.log(P).diff(); lr=lr.where(lr.abs()<.2); sd=lr.rolling(60,min_periods=40).std()
n=C.assign(n=(C.ml-C.ms)/C.oi).pivot_table(index='d',columns='m',values='n').reindex(columns=P.columns); dn=n.diff(); z=(dn-dn.shift(1).rolling(52,min_periods=26).mean())/dn.shift(1).rolling(52,min_periods=26).std(); o=[]
for t in z.index[z.index>='2006-06-01']:
    i=P.index.searchsorted(t+pd.Timedelta(days=6)); k=P.index.searchsorted(t,'right')-1
    if i+5>=len(P): continue
    d=pd.DataFrame(dict(z=z.loc[t],f=lr.iloc[i+1:i+6].sum(min_count=4)/sd.iloc[i],a=lr.iloc[max(k-4,0):i+1].sum(min_count=3)/sd.iloc[i])).dropna()
    if len(d)<10: continue
    r=d.rank(); r-=r.mean(); u=r.z-r.a*(r.z@r.a)/(r.a@r.a); o.append((P.index[i],-u.corr(r.f)))
o=pd.Series(dict(o)); 
for a,b in(('2006','2015'),('2016','2025')): x=o[a:b]; m=x.groupby(x.index.to_period('M')).mean(); print('N1 own code, + = gives back',a,b,'%+.3f (%.3f) weeks %d'%(x.mean(),m.std()/len(m)**.5,len(x)))
# N2: January, sessions 6-10; all markets and without energy; roll jumps cut; per-year signs
def n2(cols,mo=1,cut=.2):
    q=[]
    for yr in range(2003,2026):
        D=P.index[(P.index.year==yr)&(P.index.month==mo)]
        if len(D)<10: continue
        i=P.index.get_loc(D[3]); b=P.index.searchsorted(pd.Timestamp(yr-1,mo,8)); g=lr[cols].iloc[b+1:i+1].sum(min_count=150); f=lr[cols].iloc[i+2:i+7].clip(-cut,cut).sum(min_count=4); k=g.notna()&f.notna()
        if k.sum()<8: continue
        w=np.sign(g[k].median()-g[k]); q.append((yr,100*(w*f[k]).sum()/w.abs().sum()))
    q=pd.Series(dict(q)); return q
al=list(P.columns); print(al); q=n2(al); print('N2 %.2f (%.2f), years won %d of %d'%(q.mean(),q.std()/len(q)**.5,(q>0).sum(),len(q))); com=[c for c in al if c in('GC','SI','HG','CL','HO','RB','NG','ZC','ZW','ZS','KC','CT','SB','CC','LE','HE','BZ','PL','PA','ZL','ZM','KE','GF')]; q=n2(com); print('commodities only (%d) %.2f (%.2f)'%(len(com),q.mean(),q.std()/len(q)**.5)); z=[n2(al,m).mean() for m in range(2,13)]; print('other months',np.round(z,2))
# S1a, funding alone from 2024
c=pd.read_parquet('/tmp/bk/structure/cmf.parquet'); print(c.head(3),c.dtypes)
