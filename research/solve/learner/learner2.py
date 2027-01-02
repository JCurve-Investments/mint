"""design 1, repair: adds what all markets say together (common storm) and the fear index"""
from learner1 import *
import learner1
EX=['com_c','com_r','vix','vixgap']; N2=NAMES[:-1]+EX+['one']; TW2=np.array([1. if n=='c20' else 0. for n in N2])
def vix():
    y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c']); y=y[y.m=='^VIX']; s=y.set_index(pd.to_datetime(y.date)).c; s=s[s.index<END]; l=np.log(s); l=l[~l.index.duplicated()]; return pd.DataFrame(dict(a=2*(l-l.rolling(1000,min_periods=250).median()),b=2*(l-l.ewm(halflife=20).mean())))
def stack2(Ms,hz,lag):
    cal,X,Y,DN=stack(Ms,hz); i=[NAMES.index(z) for z in('c5','c20','r5')]; n=np.isfinite(X[:,:,0]).sum(1)
    a=np.nanmean(X[:,:,i[0]]-X[:,:,i[1]],1); b=np.nanmean(X[:,:,i[2]]-X[:,:,i[1]],1); a[n<5]=b[n<5]=0
    # many calendars: use last known common value
    V=vix().reindex(cal,method='ffill',limit=5); E=pd.DataFrame(dict(a=a,b=b,c=V.a.values,d=V.b.values),index=cal); E=E.where(pd.Series(n>=5,index=cal),np.nan) if False else E
    E=E.shift(lag).fillna(0.).clip(-3,3).values.astype(np.float32); T,N,K=X.shape; Z=np.concatenate([X[:,:,:-1],np.repeat(E[:,None,:],N,1),X[:,:,-1:]],2); return cal,Z,Y,DN
