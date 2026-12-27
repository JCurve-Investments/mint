"""Other markets, own code: Sharpe of rule less Sharpe of unchanged rule; blocks by date over the mean of all markets."""
import sys; sys.path.insert(0,'/home/user/mint/research/playground/review_b')
import pandas as pd; from v import *
END=pd.Timestamp('2025-07-01'); C=pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet'); C=C[C.index<END]; mk={('coins',c):(C[c].dropna(),365.,.4) for c in C if c not in('BTC','BTCUSDT')}
Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','adj','m','kind']); Y['date']=pd.to_datetime(Y.date); Y=Y[(Y.date<END)&~Y.m.isin(['GC=F','GLD','IAU','BTC-USD','BTC=F','GBTC','IBIT','GLDM'])]; kinds=Y.groupby('m').kind.first()
for m,g in Y.groupby('m'):
    s=g.set_index('date').adj.where(lambda x:x>0).dropna(); s=s[~s.index.duplicated()]
    if len(s)>1500: mk['others',m]=(s,252.,.12)
def r(s,ppy,tgt,cost=1.,**k):
    a=dict(look=30,f1=False,c1=False,brake=.15,usema=True,usesize=True)|k; p=s.values.astype(float); H,V=book(p,ppy=ppy,tgt=tgt,**a); x=np.clip(np.r_[0,np.diff(p)/p[:-1]],-.95,3); return pd.Series(np.r_[0,H[:-1]]*x-cost*np.abs(np.diff(np.r_[0,H]))*(.0008+.02*V),s.index)
print(kinds.value_counts().to_dict())
for nm,o in {'F1':dict(f1=True),'C1':dict(c1=True),'no brake':dict(brake=9.),'no 200':dict(usema=False),'size 70':None}.items():
    for cost in(1.,0.) if nm=='F1' else (1.,):
        for kd in('coins','others'):
            D={}
            S0=[]; S1=[]
            for (a,m),(s,ppy,t) in mk.items():
                if a!=kd: continue
                y=r(s,ppy,t,cost)
                if y.std()==0: continue
                x=r(s,ppy,t,cost,**o) if o else y*.7
                q=ppy**.5; D[m]=(x/x.std()-y/y.std())*q; S0.append(y.mean()/y.std()*q); S1.append(x.mean()/x.std()*q)
            D=pd.DataFrame(D).sort_index(); d=D.mean(axis=1).values; res=[]
            for L in(91,250): z=d[cb(len(d),2000,L)].mean(1); res.append(z.std())
            print(f'{nm:9s} cost {cost} {kd:7s} n {D.shape[1]} Sharpe {np.mean(S0):.3f}->{np.mean(S1):.3f}; pooled daily gain {d.mean():+.4f} err {res[0]:.4f}/{res[1]:.4f}; share of markets better {np.mean(np.array(S1)>np.array(S0)):.2f}',flush=True)
