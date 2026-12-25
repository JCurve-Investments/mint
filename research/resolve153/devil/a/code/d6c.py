"""Devil A: engine with the repair 'an idea counts once it has traded on 250 days', against copies without skill."""
from d6_engine import *
Z0=Zf.copy()
for q in range(len(C)): i=S[:,q]; be=np.cov(Zf[i,q],m[i])[0,1]/m[i].var(); Z0[i,q]-=Zf[i,q].mean()-be*m[i].mean()
for act in (20,60,250):
    e,P=run(Zf,S,m,active=act); g=np.random.default_rng(5); o=[]
    for _ in range(100): k=(g.integers(0,n-91,n//91+1)[:,None]+np.arange(91)).ravel()[:n]; y=m[k]; q=S&S[k]; f,_=run(np.where(q,Z0[k],0.),q,y,active=act); o.append(score(f,y))
    o=np.array(o); print(act,f"past trading days asked: {score(e):+.2f} ({boot((m+e)[t],m[t],B=1500):.2f}) raw {36500*e[t].mean():+.2f} risk {e[t].std()/m[t].std():.2f}; no skill {o.mean():+.2f} ({o.std():.2f}), share at or below {np.mean(o<=score(e)):.2f}",{yr:round(float(eq((m+e)[Y==yr],m[Y==yr])),1) for yr in range(2019,2026)},flush=True)
