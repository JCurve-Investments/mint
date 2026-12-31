from f2 import *
h=pd.read_parquet('/tmp/bk/um/h.parquet'); print(h.columns.tolist(),h.t.max()); h['s']=h.s.astype(str)
z=h[(h.s=='BTCUSDT')].set_index('t').c['2023-06':]
def at(sh): return np.array([O.get(int((t-pd.Timestamp('1970-01-01')).total_seconds())+sh,np.nan) for t in z.index])
for sh in(-3600,0,3600,7200): print('stamp shift',sh,'median abs gap bp',np.nanmedian(abs(z.values/at(sh)-1))*1e4)
ds=[d for d in days if d>=pd.Timestamp('2023-06-26')]
for ad in(0,3600):
  for lab in('BTCUSDT','ETHUSDT','SOLUSDT','BNBUSDT','XRPUSDT','DOGEUSDT','ADAUSDT','LTCUSDT'):
    y=h[h.s==lab]; D0=dict(zip(((y.t-pd.Timestamp('1970-01-01'))//pd.Timedelta('1s')+ad).tolist(),y.c)); P={k:np.array([D0.get(ts(d,k*60),np.nan) for d in ds]) for k in(16,17)}
    m=np.r_[np.nan,np.log(P[16][1:]/P[16][:-1])]; g=pd.Series(-np.sign(m)*np.log(P[17]/P[16])*1e4,pd.DatetimeIndex(ds)).dropna(); ev=np.array([d.isocalendar()[1]%2==0 for d in g.index]); print(ad,lab,'even',st(g[ev]),'odd',st(g[~ev]),'all',st(g))
