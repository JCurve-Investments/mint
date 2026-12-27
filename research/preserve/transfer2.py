"""Bitcoin's book on ten other coins and 419 other markets (daily closes to June 2025), refinements against the same book made smaller: difference in Sharpe above T-bills is size-free. -> out/transfer.csv"""
from rules2 import *
Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','adj','m','kind']); Y['date']=pd.to_datetime(Y.date); Y=Y[(Y.date<eng.END)&~Y.m.isin(['GC=F','GLD','IAU','BTC-USD','BTC=F','GBTC','IBIT','GLDM'])]; C=eng.cut(pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet')); mk={c:(C[c].dropna(),365.,.4,'coins') for c in C if c not in('BTC','BTCUSDT')}
for m,g_ in Y.groupby('m'):
    s=g_.set_index('date').adj.where(lambda x:x>0).dropna(); s=s[~s.index.duplicated()]
    if len(s)>1500: mk[m]=(s,252.,.12,'others')
def r(s,ppy,tgt,cost,HD=0.,NS=0.,F1=0.,up=1.):
    p=s.values.astype(float); v=eng.evol(p); z=np.zeros(len(p)); z[30:]=p[30:]/p[:-30]-1; H=book3(p,z,v,v,roll(p,200),tgt*up,ppy,True,True,False,tup(dict(F1=F1)),HD,NS,.85); x=np.clip(np.r_[0,p[1:]/p[:-1]-1],-.95,3); return pd.Series(np.r_[0,H[:-1]]*x-cost*np.abs(np.diff(np.r_[H,H[-1]]))*(.0008+.02*np.nan_to_num(v,nan=.04)),s.index)
V={'base':{},'F1':dict(F1=1.),'A2':dict(F1=1.,HD=1.),'A3':dict(F1=1.,NS=1.),'A4':dict(F1=1.,NS=1.,up=.47/.4)}; T=[]
for cost in(1,0):
    A={k:{} for k in V}
    for m,(s,ppy,tgt,kind) in mk.items():
        if r(s,ppy,tgt,cost).std()>0:
            for k,o in V.items(): y=r(s,ppy,tgt,cost,**o); A[k][m]=y/y.std()/ppy**.5
    for kind,ppy in(('coins',365),('others',252)):
        ms=[m for m in A['base'] if mk[m][3]==kind]; B=pd.DataFrame({m:A['base'][m] for m in ms})
        for k in V: d=(pd.DataFrame({m:A[k][m] for m in ms})-B).mean(axis=1).dropna().sort_index(); z=d.values[eng.cb(len(d),2000,91,5)].mean(1)*ppy; T.append(dict(costs=cost,markets=kind,n=len(ms),name=k,sharpe=pd.DataFrame({m:A[k][m] for m in ms}).mean().mean()*ppy,gain=d.mean()*ppy,err=z.std()))
T=pd.DataFrame(T); T.to_csv('out/transfer.csv',index=False,float_format='%.4f'); print(T.round(3).to_string())
