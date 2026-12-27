"""Rule 2 (sum): chosen on coins 1 to 30."""
from fund import *; T=bill(); F=panel(); ix=cb(len(F)); R=[]
for ck,c in COST.items():
    for K in(.25,.5,1.,1.5,2.,3.,4.):
        on={s:rule2(F[s].dropna(),T,K) for s in F}; g=pd.DataFrame({s:gain(F[s].dropna(),T,on[s],c) for s in F}); m=g.mean(axis=1).values; R.append(dict(cost=ck,K=K,gain=365*m.mean(),se=365*m[ix].mean(1).std(),switches=np.mean([o.diff().abs().sum()/len(o)*365 for o in on.values()]),off=100*np.mean([1-o.mean() for o in on.values()]),better=100*float((g.mean()>0).mean()),worst_coin=365*g.mean().min()))
R=pd.DataFrame(R); R.to_csv(OUT+'fund_grid_rule2.csv',index=False,float_format='%.3f'); print(R.round(2).to_string())
f=F['ETHUSDT'].copy(); a=rule2(f,T,1.); f2=f.copy(); f2.iloc[1000:]+=60; b=rule2(f2,T,1.); assert (a.iloc[:1001]==b.iloc[:1001]).all(); print('no future data')
