import sys;sys.path.insert(0,'/home/user/mint/research/fusion/audit')
import rebuild as R; from engine_audit import *
s=pd.concat([R.CB[R.CB.index<R.BN.index[0]],R.BN]); s=s[~s.index.duplicated(keep='last')]; s.index=s.index+pd.Timedelta('1h'); q=s.reindex(pd.date_range('2015-07-21','2025-07-01',freq='h'),method='ffill').values
i=np.flatnonzero(np.abs(q/REAL.p-1)>1e-9); print(len(i)); t=pd.date_range('2015-07-21',periods=len(q),freq='h'); print(t[i].min(),t[i].max())
for n in V: a=go(n,REAL)[0][W2]; b=go(n,cp(REAL,p=q))[0][W2]; print(n,round(cagr(b)-cagr(a),3),round(fall(b)-fall(a),3))
