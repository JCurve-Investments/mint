from c3_bad import *
O=[]; say=lambda *a:(print(*a),O.append(' '.join(map(str,a))))
W=slice(a0,DAYS.get_loc(T(Z))+1)
for n in '256':
    k=CAND[n][1]; I=F.I[CAND[n][0]]
    for S in(.375,.30):
        for cx in(.001,.004,.008):
            x=led(M,I,**(k|dict(S=S,cx=cx))); y=led(M,I,**(k|dict(S=S,cx=cx,fundonly=1))); say('funds only',n,'coins',S,'fee',cx,'gain',np.round(err(y.r,x.r),3),'lowest T-bills',round(100*x.jm[W,0].min(),1),'->',round(100*y.jm[W,0].min(),1),'cover',round(x.cov,2),'->',round(y.cov,2),'T-bills under 12: % of hours',round(100*x.jm[W,2].mean(),1),'->',round(100*y.jm[W,2].mean(),1))
ir=np.full(ND,(.0434-.0025)/365)
for lab,r in(('past T-bills',None),('T-bills 4.34%',ir)):
    for n in '25':
        k=CAND[n][1]; I=F.I[CAND[n][0]]; v=[]
        xs=[0,.02,.03,.04,.05,.06,.07,.08,.11]
        for f_ in xs: Q=NS(**vars(M)|dict(fund=np.full(ND,f_))|({} if r is None else dict(ir=r))); v.append(err(led(Q,I,**(k|dict(S=.3))).r,led(Q,I,**k).r)[0])
        j=next(i for i in range(len(v)) if v[i]<0); say('.30 coins break-even funding',lab,n,round(100*(xs[j-1]+(xs[j]-xs[j-1])*v[j-1]/(v[j-1]-v[j])),2),dict(zip(xs,np.round(v,2))))
for d in(24,72,120,240,720,1440): say('late',d,{n:(round(g(F.run(n,delay=d)),1),round(f(F.run(n,delay=d)),1)) for n in CAND if n!='3'})
say('all orders missed until next order (no trend ever): growth',{n:round(g(F.run(n,ms=(1.,0),hard=True)),2) for n in CAND})
G0=np.r_[0,F.I['m'].wg[:-1]][W]; say('candidate 1: gold mean',50*G0.mean(),'T-bills mean, min',50*(1-G0).mean(),50*(1-G0).min(),'coins 37.5, idle dollars 12.5; coins that carry the trend',np.minimum(.375,.5*F.I['m'].wb.reshape(-1,4).mean(1)[W]).mean()*100)
q=pd.Series(M.ir*0+IRG,DAYS); say('T-bill mean 2020 on, gross',36500*q[A:Z].mean())
for y in(2020,2021,2022,2023,2024): say('year',y,'refined less record',round(100*(np.log1p(F.run('2').r[str(y)]).sum()-np.log1p(F.run('1').r[str(y)]).sum()),2))
open(OUTX+'c6_notes.txt','w').write('\n'.join(O))
