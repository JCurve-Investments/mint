"""Reviewer: P1's situations beside MINT's brake, 200-day halving and size by swing on the real path to June 2025."""
from a import *
import stream,core as C,learner as L
A={k:[r for r in v if r['date']<='2025-06-30'] for k,v in jl0.reals().items()}; r=jl0.arr(A['btc']); d=pd.DatetimeIndex([x['date'] for x in A['btc']])
b=json.load(open(jl0.I0+'/data/btc_past.json')); days,grid=stream.btc_books({k:v for k,v in b.items() if k<='2025-06-30T23:00:00Z'}); s=days.index('2016-03-15'); ix=np.array([days.index(x['date']) for x in A['btc']])
BR=[];LO=[];SW=[];W6=[]
for h in range(4):
    p=grid[h]; n=len(p); on,_=C.trend('btc',days,p); v=C.volatility(p); m=C.mean_last(p,200); w=0.; e=k=1.; old=None; H=np.zeros(n); B=np.zeros(n)
    for i in range(s,n):
        if i>s: e*=1+H[i-1]*(p[i]/p[i-1]-1); k=max(k,e)
        fb=.5 if e<.85*k else 1.; fl=.5 if p[i]<m[i] else 1.; t=min(min(.4/(v[i]*365**.5),1)*fb*fl,.85) if on[i] else 0.
        if abs(t-w)>.2 or (t==0 and w>0) or ((fb,fl)!=old and t>0 and t!=w) or (w==0 and t>0): w=t
        old=(fb,fl); H[i]=w; B[i]=fb<1
    BR.append(B[ix-2]); LO.append((p<m)[ix-2]*1.); SW.append(np.minimum(.4/(v*365**.5),.85)[ix-2]); W6.append(H[ix-1])
br,lo,sw,w6=[np.mean(z,0) for z in(BR,LO,SW,W6)]; c=r[4]; print('days',len(d),'held by version 6',(w6>0).mean().round(2),'mean holding',w6[w6>0].mean().round(3))
for a in('2016-01-01','2020-01-01'):
    h=(w6>0)&(d>=a); hv=(br>=.5)|(lo>=.5); print('\nsince',a,'held days',h.sum(),'| brake',(br[h]>=.5).mean().round(2),'200-day',(lo[h]>=.5).mean().round(2),'either',hv[h].mean().round(2),'both',((br>=.5)&(lo>=.5))[h].mean().round(2),'| book alone, share of risk unit',(w6[h]/sw[h]).mean().round(2))
    for k,nm in enumerate(L.CONDS[:4]):
        x=c[:,k]&h; z=w6*(1-.5*c[:,k]); g=lambda q:q[x].mean(); print(f'{nm:7s} days {x.sum()/h.sum():.2f} | halving already on: then {g(hv):.2f}, otherwise {hv[h&~c[:,k]].mean():.2f} | size by swing then {g(sw):.2f}, otherwise {sw[h&~c[:,k]].mean():.2f} | version 6 holds then {g(w6):.2f}, otherwise {w6[h&~c[:,k]].mean():.2f}; with a full lesson {g(z):.3f}; days under .20 of the book: {100*(w6[h]<.2).mean():.0f}% -> {100*(z[h]<.2).mean():.0f}%, under .125: {100*(w6[h]<.125).mean():.0f}% -> {100*(z[h]<.125).mean():.0f}%; mean {w6[h].mean():.2f} -> {z[h].mean():.2f}')
for a in('btc','gold'):
    R=jl0.arr(A[a]); dd=pd.DatetimeIndex([x['date'] for x in A[a]]); y=365 if a=='btc' else 252; q=soft.run(R,y,**P1); x,sz=q[0],q[1]; w=R[1]; ge=R[0]-w*R[2]; i=dd>='2020-01-01'; hh=(w>0)&i; print('\n',a,'real P1: held days with changed size since 2020',(sz[hh]!=1).mean().round(3),'all years',(sz[w>0]!=1).mean().round(3),'smallest',sz.min(),'plain gain since 2020, points a year',(100*y*x[i].mean()).round(2),'book',(100*y*ge[i].mean()).round(2))
    for k,nm in enumerate(L.CONDS[:4]): u=(q[2][:,k]!=0)&hh; print('  ',nm,'in use',u.mean().round(3),'cuts on days',(u&R[4][:,k]).sum(),'plain gain',(100*x[u].sum()).round(2),'points total', 'mean use',q[2][u,k].mean() if u.any() else 0)
    yr=pd.Series(100*x,dd).groupby(dd.year).sum().round(2); print('  by year',yr[yr.abs()>.01].to_dict()); 
    if a=='btc': cu=(sz<1)&(w>0); print('  days P1 cuts',cu.sum(),'of these halving already on',hv[cu].mean() if cu.any() else None)
i=jl0.arr(A['btc']); q=soft.run(i,365,**P1); cu=(q[1]<1)&(i[1]>0); print('P1 cut days: brake on',(br[cu]>=.5).mean().round(2),'200-day on',(lo[cu]>=.5).mean().round(2),'| holding of version 6 then',w6[cu].mean().round(3),'after the cut',(w6*q[1])[cu].mean().round(3)); ge=np.r_[0,np.diff(grid[0])/grid[0][:-1]][ix]*w6-w6*.03/365
for nm,m in (('P1 size on version 6',q[1]),('today',jl0.run(i)[1])):
    x=(m-1)*ge-np.abs(np.diff(np.r_[1,m]))*w6*.0015
    for a in('2016-01-01','2020-01-01'): z=d>=a; print(nm,a,'gain at equal swing, points of the book',round(eq(x[z],ge[z]),2))
