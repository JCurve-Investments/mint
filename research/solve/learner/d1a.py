"""development: fixed swing measures and two oracles in place of the twin's, same engine"""
from score import *; import time
D=dev(); R={}; Q={}
def measures(M):
    r,v,ppy=M['r'],M['v'],M['ppy']; n=len(r); O={}; r2=np.r_[np.nan,r[1:]**2]
    for h in(3,5,10,40,80): O[f'close {h}']=ew(r,.5**(1/h))
    rg=pd.Series(M['rg']); ra=(pd.Series(r2).expanding(60).mean()/rg.expanding(60).mean()).clip(.3,5)
    for h in(5,10,20): O[f'range {h}']=(rg.ewm(halflife=h,ignore_na=True).mean()*ra).values**.5
    O['const']=np.where(M['tg']==M['tg'],M['tg']/.7/ppy**.5,np.nan)
    f=pd.Series(r2).shift(-1)[::-1]
    for h in(5,20): O[f'oracle {h}']=f.rolling(h,min_periods=1).mean()[::-1].fillna(1e9).values**.5
    O['var size']=v**2/(M['tg']/.7/ppy**.5); O['half size']=(v*M['tg']/.7/ppy**.5)**.5
    return O
t=time.time()
for i,(m,M) in enumerate(D.items()):
    M=prep(M); y=years(M); O=measures(M); fut=pd.Series(np.r_[M['r'][1:]**2,np.nan]).rolling(5).mean().shift(-4).values
    H0={f:hold(M,f,size(M,M['v'])) for f in 'BG'}
    for k,v in O.items():
        w=size(M,v); ok=np.isfinite(fut)&(fut>0)&np.isfinite(M['v'])&np.isfinite(v)&(v>0); ok[:M['s0']]=False; a=fut[ok]/v[ok]**2; b=fut[ok]/M['v'][ok]**2
        c=(b.mean(),a.mean()); ql=(np.log(M['v'][ok]**2*b.mean())-np.log(v[ok]**2*a.mean())) if k!='const' else np.zeros(1)+np.nan     # each scaled to fit: QLIKE gain
        for f in 'BG': R.setdefault((k,f),[]).append((M['kind'],y,compare(M,hold(M,f,w),H0[f])))
        Q.setdefault((k,M['kind']),[]).append(ql.mean())
    if i%200==0: print(i,round(time.time()-t),flush=True)
pickle.dump(R,open(W+'d1a.pkl','wb'))
for (k,f),r in R.items():
    g=pool(r,'g',FAM);n=pool(r,'n',FAM);fl={kd:np.mean([x[2]['fall'][0]/x[2]['fall'][1] for x in r if x[0]==kd and x[2] and x[2]['fall'][1]>0]) for kd in FAM}
    print(f"{k:10s} {f} gross {g[0]:+.3f} ({g[1]:.3f}) net {n[0]:+.3f} ({n[1]:.3f}) | "+' '.join(f"{kd} {n[2][kd][0]:+.3f}({n[2][kd][1]:.3f}) fall {fl[kd]:.3f} ql {np.nanmean(Q[k,kd]):+.3f};" for kd in FAM))
