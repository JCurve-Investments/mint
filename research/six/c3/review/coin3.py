import numpy as np,pandas as pd
rng=np.random.default_rng(4);E=pd.read_pickle('/tmp/rev_ac.pkl');e=E[(E.kind=='other')&(E.date>='2016')].dropna(subset=['ret']).reset_index(drop=True)
a=(e.ret-4e-4/(e.sw*5**.5)).values;M=pd.factorize(e.date.dt.to_period('M'))[0];top=e.assign(a=a).sort_values('a',ascending=False).groupby('m').head(10).index.values;n=np.minimum(a,0);s0=np.bincount(M,a).std();R=[]
for _ in range(1000):
    w=np.where(rng.random(len(a))<.5,1.5,.5);f=s0/np.bincount(M,w*a).std();R.append((1-f*(w*n).sum()/n.sum(),f*(w*a)[top].sum()/a[top].sum()))
R=np.array(R);print(len(a),R.mean(0),R.std(0),'both',np.mean((R[:,0]>=.1)&(R[:,1]>=.9)))
