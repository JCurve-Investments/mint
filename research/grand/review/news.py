"""Own leak map: share of -2 h..+24 h movement done at the stamp, big stories against random times."""
import numpy as np,pandas as pd,json
E=29188800;p=pd.read_parquet('/tmp/e8/raw/t3/btc1m.parquet');p=p[p.t<E].drop_duplicates('t').set_index('t').c
s=np.log(p.reindex(range(p.index[0],p.index[-1]+1)).ffill()).values;t0=p.index[0];r=np.r_[0,np.diff(s)]
h=pd.read_parquet('/tmp/e8/raw/grand_news/heads.parquet');h['m']=h.t.values.astype('datetime64[m]').astype('int64')
z=h[(h.prev<.4)&~h.price&h.mkt&(h.ns4>=3)];k=z.m.values-t0;k=k[(k>1700)&(k<len(s)-4500)]
c=np.r_[0,np.cumsum(r*r)];V=lambda k,a,b:c[k+b]-c[k+a]
base=lambda k:V(k,-1560,-120)
def share(k,x): b=base(k);return 100*(V(k,-120,x)/b).mean()/(V(k,-120,1440)/b).mean()
g=np.random.default_rng(4);X=[0,5,15,60];R=dict(n=len(k),big={x:round(share(k,x),1) for x in X})
sims=[]
for _ in range(200):
    d=g.integers(1,7,len(k))*7*g.choice([-1,1],len(k));q=k+d*1440;q=q[(q>1700)&(q<len(s)-4500)];sims.append([share(q,x) for x in X])
sims=np.array(sims);R['random_same_weekday_and_minute']={x:[round(float(sims[:,i].mean()),1),round(float(np.quantile(sims[:,i],.05)),1),round(float(np.quantile(sims[:,i],.95)),1)] for i,x in enumerate(X)}
wk=(k+t0)//10080;u=np.unique(wk);bs=[]
for _ in range(500): w=np.concatenate([k[wk==a] for a in g.choice(u,len(u))]) if _<200 else None; bs.append(share(w,0)) if w is not None else None
R['big_at_stamp_se']=round(float(np.std(bs)),2)
b=base(k)/1440;R['two_hours_after_over_day_before']=round(float((V(k,0,120)/120/b).mean()),2);q=k-7*1440;R['same_random']=round(float((V(q,0,120)/120/(base(q)/1440)).mean()),2)
json.dump(R,open('news.json','w'));print(R)
