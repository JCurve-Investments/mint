import warnings; warnings.filterwarnings('ignore'); from lib import *
x=cot(); G=x.drop_duplicates('m').set_index('m').g; M=pd.date_range('1988-01-01','2025-06-01',freq='MS'); C=pd.Series({t:gmean(snap(x,t).z.abs(),G) for t in M})
a=pd.read_csv(R+'aqr.csv',parse_dates=['date']); a=a[a.date<END]; s=pd.Series(a.TSMOM.values,a.date.dt.to_period('M').dt.to_timestamp()); Y=(s/s.rolling(36).std().shift(1)).reindex(M); t=pd.DataFrame(dict(t=np.arange(len(M))),M)
for k,(p,q) in dict(dev=('1988','2012'),exam=('2013','2025'),all=('1988','2025')).items():
    c=C[p:q]; print(k,*['month %d %+.3f (%.3f) n %d |'%((h+1,)+link(c,Y.shift(-h)[p:q])) for h in(0,1,2)],'time off %+.3f (%.3f)'%link(c,Y[p:q],ctl=t)[:2])
mm=pd.concat([cot('disagg'),cot('tff')]).drop_duplicates(['d','code']); W=pd.date_range('2008-06-02','2025-06-23',freq='13W-MON')
for n,u in(('speculators',x),('managed+leveraged',mm)):
    Z=pd.DataFrame({t:snap(u,t).z for t in W}).T.abs(); c=Z.corr(min_periods=30).values; g=G.reindex(Z.columns).values; i,j=np.triu_indices(len(c),1); k=g[i]!=g[j]; print(n,'2008 on, link of |z| between groups %.3f'%np.nanmean(c[i,j][k]),'markets',Z.shape[1])
