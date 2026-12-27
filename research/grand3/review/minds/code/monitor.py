"""MONITOR.md from its words alone, on Best MINT. State on 30 June 2025 and months until 'dead'."""
import numpy as np,pandas as pd,json
from t1 import prior,G
W='/home/user/w/';a=pd.read_csv(W+'run/front/candidate_daily.csv',index_col=0,parse_dates=True);s=(a['MINT']-a['T-bills']).dropna();s=s[s.index<'2025-07-01'];A=365;O={}
P0=prior()
def run(z,A,h,p=None):
    p=P0.copy() if p is None else p.copy()
    for v in np.clip(z,-4,4): p=((1-h)*p+h*P0)*np.exp(-.5*(v-G/A**.5)**2);p/=p.sum()
    return p
for lab,mp,n in(('250 days, first z after 180',180,250),('250 days, first z after 250',250,250),('first z after 90',90,250)):
    sd=s.rolling(n,min_periods=mp).std().shift(2);z=(s/sd).dropna();p=run(z.values,A,.1/A);O[f'state, {lab}']=dict(E=round(float(p@G),2),Q=round(float(p[G<=0].sum()),3),days=len(z));
    if mp==180: Z,PP=z,p
for y in('2022','2023','2024'): p=run(Z[y:].values,A,.1/A);O[f'state from {y} on alone']=[round(float(p@G),2),round(float(p[G<=0].sum()),2)]
d2=pd.read_csv(W+'r/research/grand3/portfolio/out/daily.csv',index_col=0,parse_dates=True);print('same MINT in the two files',float((d2.MINT-a.MINT.reindex(d2.index)).abs().max()))
def months(p0,mean,B=1500,blk=63,T=15*365,seed=5,Z=Z,A=A,h=.1/A,pool=None):
    v=Z.values-Z.values.mean() if pool is None else pool;g=np.random.default_rng(seed);i=(g.integers(0,len(v)-blk,(B,T//blk+1))[:,:,None]+np.arange(blk)).reshape(B,-1)[:,:T];X=np.clip(v[i]+mean/A**.5,-4,4);p=np.tile(p0,(B,1));de=np.full(B,T);do=de.copy();g_=G/A**.5
    for t in range(T):
        p=((1-h)*p+h*P0)*np.exp(X[:,t,None]*g_-.5*g_**2);p/=p.sum(1,keepdims=True);E=p@G;Q=p[:,G<=0].sum(1);de=np.where((E<0)&(de==T),t+1,de);do=np.where((Q>.5)&(do==T),t+1,do)
    q=lambda x:[round(float(v)/A*12) for v in np.quantile(x,[.25,.5,.75])];return dict(doubtful=q(do),dead=q(de),dead_within_5y=round(float((de<5*A).mean()),2),dead_within_1y=round(float((de<A).mean()),2))
S0=float(Z.mean()/Z.std()*A**.5);O['Sharpe of z']=round(S0,2);m1=float(Z.mean()*A**.5)
for lab,m in(('as before',m1),('half',m1/2),('planning level, 14 a year = about .8',.8),('nothing',0),('pays half back',-m1/2),('drops to -1',-1)): O['from June 2025, '+lab]=months(PP,m);print(lab,O['from June 2025, '+lab],flush=True)
O['from June 2025, nothing, even independent days']=months(PP,0,pool=np.random.default_rng(1).standard_normal(20000))
O['from an empty record (forward part alone), nothing']=months(P0,0);O['from an empty record, as before: wrongly dead']=months(P0,m1);O['from an empty record, half as good']=months(P0,m1/2)
for b in(21,126): O[f'nothing, blocks of {b} days']=months(PP,0,blk=b)
# words left open: h as .1/A or 1-exp(-.1/A); sample std; start day
O['h as 1-exp']=round(float(run(Z.values,A,1-np.exp(-.1/A))@G),3)
O['clock: 0.1 a year read as a daily chance of .1/252']=round(float(run(Z.values,A,.1/252)@G),3)
print(json.dumps(O,indent=0));json.dump(O,open('../out/monitor.json','w'),indent=1)
