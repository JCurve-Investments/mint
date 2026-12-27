from eng import *
M=real(); r=account(M,mint(M)); s=Sim(M); print("cagr", 100*cagr(r.values),100*s.g0,"gap max",np.abs(r.values-s.base).max(), 100*float(mdd(r.values)),100*float(mdd(s.base)), "median fall",s.f0)
print(np.abs(s.wb0-mint(M)["wb"]).max())
t=time.time(); p=Sim(M,.12); print("plan",p.g0,p.cut,p.f0,p.base.std()*365**.5,time.time()-t); t=time.time(); print(p.score(p.base),time.time()-t)
b=s.M; tr=s.sig; x=s.run(books(s.px,s.size)); print("always on",100*cagr(x))
