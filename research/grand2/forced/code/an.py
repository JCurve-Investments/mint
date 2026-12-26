from eng import *
def get(a,b,q=None):
    X=[]
    for m in sorted(U):
        f=RUN+f'fills/{m}.parquet'
        if a<=m<=b and os.path.exists(f): X.append(pd.read_parquet(f,filters=q) if q else pd.read_parquet(f))
    r=pd.concat(X,ignore_index=True);r['day']=r.ts//86400000;r['y']=pd.to_datetime(r.ts,unit='ms').dt.year;return r
HALF=.0015
def net(r,hedge='btc',mult=1,half=HALF):
    h=0 if hedge is None else r[hedge]
    return r.raw-h-mult*(np.where(r.g>0,.0005+half,.0002)+.0005+half+(0 if hedge is None else .0012))
def ev(r,n):
    q=pd.Series(np.asarray(n)).groupby(r.day.values).mean();return len(r),len(q),100*q.mean(),100*q.std()/max(len(q),2)**.5
