"""Mechanism 5: resting orders on fast signals. Markouts per filled order, bp, market-adjusted, by offset; unfilled orders kept."""
import sys,numpy as np,pandas as pd,json,numba as nb
from core import *
@nb.njit(cache=True)
def go(t,side,C,H,L,live,half,cm,beta,off,out,cnt,HZ):
    # out: horizon sums, cnt: [posted, filled], miss: markout of unfilled at 48
    T=C.shape[0];miss=0.;nm=0
    for a in range(len(t)):
        for i in range(C.shape[1]):
            s=side[a,i]
            if s==0: continue
            x=t[a];p=C[x,i]*(1-s*(half[i]+off));cnt[0]+=1;f=-1
            for b in range(x+1,min(x+4,T-60)):
                if live[b,i] and ((s>0 and L[b,i]<p) or (s<0 and H[b,i]>p)): f=b;break
            if f<0:
                if x+51<T: miss+=s*(C[x+51,i]/C[x,i]-1-beta[i]*(cm[x+51]-cm[x]));nm+=1
                continue
            cnt[1]+=1
            for h in range(len(HZ)):
                e=f+HZ[h];out[h]+=s*(C[e,i]/p-1-beta[i]*(cm[e]-cm[f]))
    return miss,nm
HZ=np.array([0,1,6,12,48]);rows=[]
for m in [q for q in sorted(U) if sys.argv[1]<=q<=sys.argv[2]]:
    S=load(m);CO=pd.read_parquet(D+'cost.parquet').set_index(['m','sym']).loc[m];half=CO.half_bp.reindex(S.syms).to_numpy()/1e4
    t=np.arange(S.Tc,S.Tc+S.T-60,3);cm=np.cumsum(S.mkt);H=np.nan_to_num(S.H).astype(float);L=np.nan_to_num(S.L,nan=1e12).astype(float);rng=np.random.default_rng(5)
    pm=np.cumsum(np.nan_to_num(S.prem),0)
    sc={'none':rng.normal(size=(len(t),S.n)),'REV1':-lag(S.cr,1)[t],'REV12':-lag(S.cr,12)[t],'PREM12':-(pm[t]-pm[t-12])}
    for n,x in sc.items():
        z=xrank(x,S.ok[t]);side=np.where(z>=.4,1.,np.where(z<=-.4,-1.,0.))
        for off in(0.,.0005,.001,.002,.005):
            o=np.zeros(5);c=np.zeros(2);mi,nm=go(t,side,S.C,H,L,S.live,half,cm,S.beta,off,o,c,HZ);rows.append((m,n,off*1e4,*c,*(o*1e4),mi*1e4,nm))
x=pd.DataFrame(rows,columns=['m','sig','off','posted','filled']+[f'mk{h}' for h in HZ]+['miss','nm']);x['y']=x.m.str[:4]
R=[]
for (y,n,o),g in x.groupby(['y','sig','off']):
    r=dict(y=y,sig=n,off=o,fill=g.filled.sum()/g.posted.sum(),miss48=g.miss.sum()/g.nm.sum())
    for h in HZ: r[f'mk{h}']=g[f'mk{h}'].sum()/g.filled.sum()
    v=(g.mk48/g.filled);r['t48_months']=v.mean()/v.std()*len(v)**.5;R.append(r)
R=pd.DataFrame(R).round(2);R.to_csv(OUT+f'maker_markouts_{sys.argv[1]}_{sys.argv[2]}.csv',index=False);print(R.to_string())
