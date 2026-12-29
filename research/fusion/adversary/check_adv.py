from adversary import *; import time; O=['o1 ordinary, like the past','o2 ordinary, slower']
k=REAL.kd[RD>=pd.Timestamp('2020-01-01')]; print('real crash book days since 2020: best',np.sort(k)[-8:].round(3),'worst',np.sort(k)[:8].round(3),'mean/yr',k.mean()*365,'days under -1%',(k<-.01).sum(),'days -1..-.2%',((k<-.002)&(k>-.01)).sum())
rows=[]
for w in WORLDS+O:
    z=[]; t=time.time()
    for h in range(24):
        M,x=make(w,h); p=M.p[24*S0::24]; assert np.isfinite(M.p).all() and np.isfinite(M.fund).all() and len(M.kd)==DT and (M.H>=np.maximum(M.p[1:],M.p[:-1])-1e-6).all() and (M.L<=np.minimum(M.p[1:],M.p[:-1])+1e-6).all(); d=np.diff(p)/p[:-1]; c={}
        r,l,e=account(M,x,CYC3['D2'],c); r1=account(M,x,{},c)[0]; assert np.isfinite(r).all()
        z.append((100*((p[-1]/p[0])**(1/3)-1),100*d.std()*365**.5,100*d.min(),100*d.max(),fall(d),100*M.fund[S0:].mean(),M.kd[S0:].sum()*100/3,len(x.get('seen',[])),e['closed'],100*e['hold'][S0:].mean(),cagr(r[S0:]),fall(r[S0:]),cagr(r1[S0:]),fall(r1[S0:])))
    q=np.array(z); rows.append([w]+list(np.median(q,0).round(1))+[q[:,2].min().round(0),round(1000*(time.time()-t)/24)])
print(pd.DataFrame(rows,columns='world btc swing worst best fall fund kd%/y blows closed hold D2ret D2fall X1ret X1fall worstall ms'.split()).to_string())
