"""TREES: boosted trees on the 32 raw inputs, refitted each quarter on the last 12 months, trades only predictions above cost. Descriptive."""
import numpy as np, os, json
from sklearn.ensemble import HistGradientBoostingRegressor as H
F='/home/user/w/data/r2/intraday/feat/';ms=sorted(f[:7] for f in os.listdir(F) if len(f)==11 and f>='2020-07');r=np.random.default_rng(1)
def load(m):
    z=np.load(F+m+'.npz',allow_pickle=True);ret=np.where(z['can'],np.nan_to_num(z['ret']),0);n=len(ret)
    c=np.vstack([np.zeros((1,ret.shape[1])),np.cumsum(ret,0)]);e=np.minimum(np.arange(n)+8,n);y=c[e]-c[np.arange(n)];cn=z['can'];y=y-(y*cn).sum(1,keepdims=True)/np.maximum(cn.sum(1,keepdims=True),1)
    return z['X'].astype('f4'),y,ret,cn,z['ts']
S={}
def samp(m):
    if m not in S:
        X,y,_,c,_=load(m);X=X[:-8];y=y[:-8];c=c[:-8];i=np.flatnonzero(c.ravel());i=r.choice(i,min(20000,len(i)),False);S[m]=(X.reshape(-1,32)[i],np.clip(y.ravel()[i],-.1,.1))
    return S[m]
out={k:[] for k in('net','gross','act','day')};sh=os.environ.get('SHUF')
for q in range(12,len(ms),3):
    A=[samp(m) for m in ms[q-12:q]];X=np.concatenate([a[0] for a in A]);y=np.concatenate([a[1] for a in A])
    if sh:y=r.permutation(y)
    h=H(max_iter=120,learning_rate=.05,max_leaf_nodes=15,min_samples_leaf=1000,l2_regularization=10).fit(X,y)
    for m in ms[q:q+3]:
        X,y,ret,c,ts=load(m);p=h.predict(X.reshape(-1,32)).reshape(c.shape)*c;p-=p.sum(1,keepdims=True)/np.maximum(c.sum(1,keepdims=True),1)*c
        w=np.where(np.abs(p)>.0006,np.sign(p),0)/100.;cs=np.cumsum(w,0);P=cs.copy();P[8:]-=cs[:-8];P/=8
        g=(P*ret).sum(1);d=np.abs(np.diff(P,axis=0,prepend=0*P[:1])).sum(1);dy=ts//86400
        for u in np.unique(dy):
            k=dy==u;out['gross'].append(g[k].sum());out['net'].append(g[k].sum()-3e-4*d[k].sum());out['act'].append(np.abs(P[k]).sum(1).mean());out['day'].append(int(u))
D=np.array(out['day']).astype('datetime64[D]');res={}
for a,b in(('2021-07-01','2023-01-01'),('2023-01-01','2024-01-01'),('2024-01-01','2025-01-01'),('2025-01-01','2025-07-01'),('2024-01-01','2025-07-01')):
    k=(D>=np.datetime64(a))&(D<np.datetime64(b));f=lambda v:np.array(v)[k];s=lambda x:round(float(x.mean()/x.std()*365**.5),2)
    res[a[:7]+' to '+b[:7]]=dict(sharpe_gross=s(f(out['gross'])),sharpe_net=s(f(out['net'])),net_pct_year=round(float(f(out['net']).mean()*36500),1),exposure=round(float(f(out['act']).mean()),2))
json.dump(res,open('learning/out/trees'+('_shuffled' if sh else '')+'.json','w'),indent=1);print(json.dumps(res))
