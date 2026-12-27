"""200-day rule forms and other book switches on markets where they were not chosen: ten coins and 419 funds/futures/shares (daily closes). -> out/transfer.csv"""
from base import *
END=eng.END; Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','adj','m','kind']); Y['date']=pd.to_datetime(Y.date); Y=Y[(Y.date<END)&~Y.m.isin(['GC=F','GLD','IAU','BTC-USD','BTC=F','GBTC','IBIT','GLDM'])]
C=eng.cut(pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet')); mk={c:(C[c].dropna(),365.,.4,'coin') for c in C if c not in('BTC','BTCUSDT')}
for m,g in Y.groupby('m'):
    s=g.set_index('date').adj.where(lambda x:x>0).dropna(); s=s[~s.index.duplicated()]
    if len(s)>1500: mk[m]=(s,252.,.12,'other')
V={'rule':{},'none':dict(ma=False),'T1':dict(T=1),'T2':dict(T=2),'E1':dict(E=.5),'D1':dict(D=1),'no brake':dict(brake=9.),'EN':dict(E=.5,ma=False),'GC':dict(look=19,E=.38,brake=.17,ma=False,tk=1.05),'G1':dict(look=15,E=.377,brake=.136,ma=False,tk=.86),'G2':dict(look=26,E=.254,brake=.185,ma=False,tk=1.21),'G3':dict(look=15,E=.5,brake=.203,ma=False,tk=1.1),'E1 free':dict(E=.5,cost=0.),'rule free':dict(cost=0.)}
def r(s,ppy,tgt,ma=True,look=30,tk=1.,cost=1.,**o):
    tgt=tgt*tk
    p=s.values.astype(float); v=eng.evol(p); m=np.zeros(len(p)); m[look:]=p[look:]/p[:-look]-1; H=book(p,m,v,roll(p,200),tgt,ppy,ma,True,False,tuple(float((OPT|o)[k]) for k in OK))[0]; x=np.clip(np.r_[0,p[1:]/p[:-1]-1],-.95,3); return pd.Series(np.r_[0,H[:-1]]*x-np.abs(np.diff(np.r_[H,H[-1]]))*(.0008+.02*np.nan_to_num(v,nan=.04))*cost,s.index)
X={k:{} for k in V}; 
for m,(s,ppy,tgt,kind) in mk.items():
    b=r(s,ppy,tgt)
    if b.std()==0: continue
    for k,o in V.items(): y=r(s,ppy,tgt,**o); X[k][m]=y/y.std()*ppy**.5/(ppy)*1. if y.std()>0 else b*0
out=[]; 
for kind in('coin','other'):
    ms=[m for m in X['rule'] if mk[m][3]==kind]; ppy=365 if kind=='coin' else 252; A=pd.DataFrame({m:X['rule'][m] for m in ms})
    for k in V:
        D=(pd.DataFrame({m:X[k][m] for m in ms})-A).mean(axis=1).dropna().sort_index(); n=len(D); g=np.random.default_rng(5); z=D.values[eng.cb(n,2000,91,5)].mean(1)*ppy; out.append((kind,len(ms),k,D.mean()*ppy,z.std(),pd.DataFrame({m:X[k][m] for m in ms}).mean().mean()*ppy))
O=pd.DataFrame(out,columns='markets n form sharpe_less_rule err sharpe'.split()); O.to_csv('out/transfer.csv',index=False,float_format='%.4f'); print(O.round(3).to_string())
