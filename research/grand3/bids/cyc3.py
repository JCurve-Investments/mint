"""Cycle 3 (question C3): size by predicted win, net cents, or dollars per waiting dollar. Expanding training on fills settled before each quarter; test July 2024 to June 2025.
usage: cyc3.py [plant|shuffle]  (controls)"""
import pandas as pd,numpy as np,sys,json,warnings;warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingRegressor as GB,HistGradientBoostingClassifier as GC
from sklearn.linear_model import RidgeCV,LogisticRegressionCV
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
import eng
mode=sys.argv[1] if len(sys.argv)>1 else '';rng=np.random.default_rng(5)
d=pd.read_parquet(eng.MY+'panel_kalshi.parquet');d=d[(d.bid>=1)&d.v.notna()].reset_index(drop=True)
if mode: d=d[d.fill==1].reset_index(drop=True)
d['hod']=(d.h//3600%24);d['adj']=d['last']-d.med;d['own']=(d['last']-d.p1);d['lv']=np.log1p(d.vol24);d['ln']=np.log1p(d.no24);d['ls']=np.log1p(d.since);d['la']=np.log1p(d.age.clip(0));d['lt']=np.log1p(d.toend);d['lu']=np.log1p(d.u1);d['spr']=d.spr.clip(-20,60).fillna(0);d['excl']=(d.nsib>=2)*(d.sump-100).clip(-60,100)
for c in('Climate and Weather','Entertainment','Mentions','Sports','Politics','Economics'): d['c_'+c[:4]]=(d['cat']==c).astype(float)
i=d.index[d.fill==1]
if mode=='shuffle': d.loc[i,'pnl']=100*(rng.random(len(i))<(d.pnl[i].mean()+d.bid[i])/100)-d.bid[i]
if mode=='plant': d.loc[i,'pnl']=100*(rng.random(len(i))<np.clip((d.pnl[i].mean()+d.bid[i]+20*np.where(d.spr[i]>5,1,-1))/100,0,1))-d.bid[i]
d['ts_c']=d.close.astype('datetime64[s]').astype('i8')
f=d.loc[i].copy();f['usd']=f.pnl*np.minimum(1000,.5*f.vs)/100
# past record of the series: fills settled before the hour, shrunk to the past mean of all
def record(x):
    out=np.zeros((len(x),3));fs=f.sort_values('ts_c');A={s:(r.ts_c.values,np.r_[0,r.pnl.values.cumsum()]) for s,r in fs.groupby('series',observed=True)};al=(fs.ts_c.values,np.r_[0,fs.pnl.values.cumsum()])
    ka=np.searchsorted(al[0],x.h.values);mu=np.where(ka>0,al[1][ka]/np.maximum(ka,1),15.)
    for s,ix in x.groupby('series',observed=True).indices.items():
        if s in A: k=np.searchsorted(A[s][0],x.h.values[ix]);out[ix,0]=k;out[ix,1]=A[s][1][k]
    return (out[:,1]+20*mu)/(out[:,0]+20),np.log1p(out[:,0])
d['rec'],d['nrec']=record(d);f['rec']=d.rec[f.index];f['nrec']=d.nrec[f.index]
X='bid adj own rng lv ln ls la lt lu spr smv nsib excl hod rec nrec'.split()+[c for c in d if c.startswith('c_')]
Q=[pd.Timestamp(x).timestamp() for x in('2024-07-01','2024-10-01','2025-01-01','2025-04-01','2025-07-01')];P={k:np.full(len(d),np.nan) for k in('win_lin','win_gb','net_lin','net_gb','usd_gb','haz')}
gb=dict(max_iter=120,learning_rate=.04,max_leaf_nodes=6,min_samples_leaf=60,l2_regularization=5.)
for a,b in zip(Q[:-1],Q[1:]):
    tr=f[f.ts_c<a];te=np.flatnonzero((d.h>=a)&(d.h<b));Z=d.loc[te,X];y=tr.pnl+tr.bid;be=d.bid.values[te]
    P['win_lin'][te]=100*make_pipeline(StandardScaler(),LogisticRegressionCV(Cs=np.logspace(-4,0,8),cv=5)).fit(tr[X],(y>50)).predict_proba(Z)[:,1]
    P['win_gb'][te]=100*GC(**gb).fit(tr[X],(y>50)).predict_proba(Z)[:,1]
    P['net_lin'][te]=make_pipeline(StandardScaler(),RidgeCV(np.logspace(1,5,9))).fit(tr[X],tr.pnl).predict(Z);P['net_gb'][te]=GB(**gb).fit(tr[X],tr.pnl).predict(Z)
    P['usd_gb'][te]=GB(**gb).fit(tr[X],tr.usd.clip(-300,500)).predict(Z)
    if mode: continue
    past=d[(d.h<a)&(d.h>a-365*86400)];s=pd.concat([past[past.fill==1],past[past.fill==0].sample(min(150000,(past.fill==0).sum()),random_state=1)]);w=np.where(s.fill==1,1,(past.fill==0).sum()/max(1,(s.fill==0).sum()))
    P['haz'][te]=GB(loss='poisson',max_iter=150,learning_rate=.05,max_leaf_nodes=8,min_samples_leaf=200,l2_regularization=5.).fit(s[X],s.fill,sample_weight=w).predict(Z)
for k,v in P.items(): d['p_'+k]=v
T=d[(d.h>=Q[0])&(d.h<Q[4])].copy();G=T[T.fill==1].copy();G['day']=G.close.dt.date;G['event']=G.event.astype(str);G['s']=np.minimum(1000,.5*G.vs);G['e_win_lin']=G.p_win_lin-G.bid;G['e_win_gb']=G.p_win_gb-G.bid;R=[]
for nm,c in(('win, linear: chance alone','p_win_lin'),('win, linear, less the bid','e_win_lin'),('win, trees, less the bid','e_win_gb'),('net cents, linear','p_net_lin'),('net cents, trees','p_net_gb'),('dollars, trees','p_usd_gb'),('series record alone','rec')):
    q=pd.qcut(G[c],3,labels=['low','mid','high'],duplicates='drop');o=dict(model=nm,rank_corr=round(G[c].corr(G.pnl,method='spearman'),3))
    for z in('low','mid','high'):
        r=G[q==z];a=eng.two(r);b=eng.two(r,r.s);o|={z+'_pred':round(r[c].mean(),1),z:round(a[0],1),z+'_se':round(a[1],1),z+'_size':round(b[0],1),z+'_usd':round((r.s*r.pnl).sum()/100)}
    hi,lo=G[q=='high'],G[q=='low'];o['gap']=round(hi.pnl.mean()-lo.pnl.mean(),1);o['gap_se']=round(np.hypot(eng.two(hi)[1],eng.two(lo)[1]),1);R.append(o)
R=pd.DataFrame(R);print(mode or 'real',len(G));print(R.to_string(index=False));R.to_csv(f'out/cyc3_models{"_"+mode if mode else ""}.csv',index=False)
if mode: sys.exit()
print('hazard check: predicted fills',round(T.p_haz.sum()),'seen',int(T.fill.sum()));hq=pd.qcut(T.p_haz,5,labels=False);print(pd.DataFrame(dict(pred=T.p_haz.groupby(hq).sum(),seen=T.fill.groupby(hq).sum(),cash=T.bid.groupby(hq).mean())).round(0).to_string())
if not mode: T.to_parquet(eng.MY+'cyc3_test.parquet')
