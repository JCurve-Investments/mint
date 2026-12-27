"""How long until forward rows could change the status: the real past to June 2025, then made-up years (A, B) with one lasting lesson of the given size starting on day 1"""
from two import *
lab.ready(); PD=P1|dict(dl=1); n0=len(R1[0]); R=[]; ge0=R6[0]-R6[1]*R6[2]
for b in 'AB':
    for pts in (0,5,10,20):
        for s in range(32000,32150):
            r1,r6,h,ci,*_=world(b,'none',s,pts=float(pts)); j=[np.concatenate([x,y]) for x,y in zip(R1,r1)]; g,w,f,u=r6[:4]; ge=g-w*f; q=soft2.run(j,**PD); t=jl0.run(j); xd,xt=lay(r6,q[1][n0:]),lay(r6,t[1][n0:]); pr=[e[0]-n0 for e in q[3] if e[2]==3 and int(e[1])==2*ci and e[0]>=n0]
            for y in (1,2,3,5,10,20): z=y*Y; R.append(dict(b=b,pts=pts,years=y,used=q[2][n0+z-1,ci]>=.249,proven=any(p<z for p in pr),D=eq(xd,ge,0,z)/2,D_less_today=(eq(xd,ge,0,z)-eq(xt,ge,0,z))/2))
D=pd.DataFrame(R); T=D.groupby(['pts','years']).agg(used=('used','mean'),proven=('proven','mean'),D=('D','mean'),D_sd=('D','std'),less=('D_less_today','mean'),less_sd=('D_less_today','std'),ahead=('D_less_today',lambda x:(x>0).mean())); print(T.round(2).to_string()); T.round(3).to_csv(H2+'/out/forward.csv')
