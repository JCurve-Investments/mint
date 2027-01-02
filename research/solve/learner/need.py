"""how good must a swing forecast be? twin's measure moved a share s of the way (in logs) to the true next 20 days. Development markets"""
from learner1 import *
D=dev(); R={}; Q={}
for m,M in D.items():
    M=prep(M); y=years(M); fu=pd.Series(np.r_[M['r'][1:]**2,np.nan])[::-1].rolling(20,min_periods=1).mean()[::-1].fillna(1e9).values**.5; v=M['v']; fu=np.where(np.isfinite(fu)&(fu<1e3),np.fmax(fu,1e-5),v)
    for f in 'BG':
        H0=hold(M,f,size(M,v))
        for s in(.1,.2,.35,.5,1.): x=np.fmax(v,1e-5)**(1-s)*fu**s; R.setdefault((s,f),[]).append((M['kind'],y,compare(M,hold(M,f,size(M,x)),H0))); f=='B' and Q.setdefault((s,M['kind']),[]).append(ql(M,x) if 'ql' in globals() else np.nan)
for s in(.1,.2,.35,.5,1.): print(s,{k:round(float(np.nanmean(Q[s,k])),3) for k in FAM},{k:f"{np.mean([pool(R[s,f],'n',(k,),None)[0] for f in 'BG']):+.2f}" for k in FAM})
