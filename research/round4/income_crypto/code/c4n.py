from t5 import *
d=pd.read_parquet(O+'hl_candles.parquet');d['date']=pd.to_datetime(d.t,unit='ms');assert d.date.max()<=E;d=d[d.n>0];h0=d.groupby('s').date.min()
al={'k':'1000'}
def bn(s): 
    for q in(s+'USDT','1000'+s.lstrip('k')+'USDT','1000000'+s.lstrip('k')+'USDT',s.lstrip('k')+'USDT'):
        if q in g.index: return g[q]
    return pd.NaT
T_=pd.DataFrame(dict(h0=h0));T_['b0']=[bn(s) for s in T_.index];T_['lead']=(T_.b0-T_.h0).dt.days;T_=T_[(T_.h0>='2023-06-01')&(T_.h0+pd.Timedelta(days=30)<=E)]
T_['kind']=np.where(T_.lead.abs()<=45,'same event',np.where(T_.lead.isna()|(T_.lead>45),'new here',np.where(T_.lead<-365,'old','middle')))
if __name__=='__main__': print(len(T_),T_.kind.value_counts());print(T_[T_.kind=='new here'].sort_values('h0').to_string())
