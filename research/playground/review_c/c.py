"""Reviewer: breakdown formula from the episode file, and world A re-made with own path code and an own small filter."""
import numpy as np,pandas as pd
D=pd.read_csv('/home/user/mint/research/academy/history/out/episodes_v6.csv'); print(D.groupby('part').size().to_dict(),D.entry.min(),D.exit.max()); D=D[D.part=='bitcoin']; x=D.points.values; r0=np.random.default_rng(1)
def f(x,cut,top=None):
    w=x>cut if top is None else x>=np.sort(x)[-top]; p=w.mean(); G=x[w].mean(); L=-x[~w].mean(); return p,G,L,L/(G+L)
for nm,a in(('winners',(0,)),('>=5',(4.99999,)),('ten best',(0,10))): v=f(x,*a); b=np.array([f(r0.choice(x,len(x)),*a) for _ in range(2000)]); print(nm,'p %.3f G %.2f L %.3f breakeven %.3f'%v,'errors',b.std(0).round(3),'winners',(x>a[0]).sum())
print('total',x.sum(),'without ten best',np.sort(x)[:-10].sum())
# ---- world A
import sys; N=int(sys.argv[1]) if len(sys.argv)>1 else 3000; g=np.random.default_rng(77); p=.2; S=np.array([.10,.18,.30]); LV=np.array([.6,1,1.6])/(3.2/3); FM=np.array([.4,.35,.25]); c=p/(1-p)*S.mean()*80/(.4*.35*10+.35*.08*70); print('scale of falls',c)
dr=np.r_[S,-.35*c*LV,-.08*c*LV,0.,0.]; life=np.r_[[80.]*3,[10.]*3,[70.]*4,1e12]; pr=np.r_[np.ones(3)/3*.5,np.repeat(FM[:2],3)/3*.5,FM[2]*.5]; tr=np.r_[np.ones(3,bool),np.zeros(7,bool)]
def ma(q,n): z=np.r_[0,np.cumsum(q)]; o=np.full(len(q),np.nan); o[n-1:]=(z[n:]-z[:-n])/n; return o
def mint(P,plain=False):
    """four daily books; my own writing of the rule. holding by 6-hour bar"""
    n=len(P); W=np.zeros(n); C=np.zeros(n)
    for h in range(4):
        q=P[h::4]; r=np.r_[0,q[1:]/q[:-1]-1]; L=.5**.05; v2=r[1]**2; m=ma(q,200); E=K=1.; w=0.; old=(1.,1.); H=np.zeros(len(q)); V=np.zeros(len(q))
        for i in range(1,len(q)):
            v2=L*v2+(1-L)*r[i]**2; E*=1+w*r[i]; K=max(K,E); a=.5 if E<.85*K and not plain else 1.; b=.5 if m[i]==m[i] and q[i]<m[i] and not plain else 1.; v=v2**.5; V[i]=v
            t=min(min(.4/(v*365**.5),1)*a*b,.85) if i>=30 and q[i]>q[i-30] else 0.; new=t if (abs(t-w)>.2 or plain or (t==0 and w>0) or (b!=old[1] and t!=w) or (t>0 and (w==0 or a!=old[0]))) else w
            C[h+4*i]+=abs(new-w)*(.0008+.02*v)*12.5; w=new; old=(a,b); H[i]=w
        W+=np.repeat(np.r_[0,H],4)[4-h:][:n]/4
    return W,C,V[-1]
def prefix():
    while 1:
        s=g.uniform(.022,.042)/2; n=1640+600; mu=np.zeros(n); i=0
        while i<n: d=int(4*np.exp(g.uniform(np.log(5),np.log(200)))); mu[i:i+d]=g.choice([-1,0,1])*g.uniform(.05,.25)*s/2; i+=d
        P=100*np.cumprod(1+mu+s*np.clip(g.standard_t(5,n)/(5/3)**.5,-7,7)); on=np.r_[np.zeros(120,bool),P[120:]>P[:-120]]; j=[k for k in range(1640,n) if on[k] and not on[k-4:k].any()]
        if j: k=g.choice(j); return P[k-1639:k+1]
rows=[]; POL=[]; WG=np.array([.05,.15,.25,.35,.45,.5,.55,.65,.75,.85,.95]); ZN=np.array([.005,.02,.05])
for i in range(N):
    A=prefix(); v0=mint(A[-1640:])[2]
    for k in range(4):
        d=max(int(np.ceil(g.exponential(4*[80,10,70,70][k]))),1); d=min(d,1200); l=g.integers(3); m=[S[l],-.35*c*LV[l],-.08*c*LV[l],0.][k]*v0/4; n=min(d+180,1440); r=np.where(np.arange(n)<d,m,0)+v0/2*g.standard_normal(n); Q=np.r_[A,A[-1]*np.cumprod(1+r)]; W,C,_=mint(Q); y=50*W[1639:1639+n]*r-C[1639:1639+n]; pure=50*mint(Q,True)[0][1639:1639+n]*r
        # filter: ten running states, two finished ones
        a=np.r_[pr,0,0]; al=np.r_[dr[:10],0,0]*.5; h=np.r_[1-np.exp(-1/(4*life[:10])),0,0]; z=r/(v0/2); T=np.zeros(n+1); O=np.zeros((n+1,4)); isT=np.r_[tr,True,False]
        for t in range(n+1):
            T[t]=a[isT].sum(); O[t]=T[t],(a*al)[isT].sum()*2,(a*al)[~isT].sum()*2,1-T[t]
            if t<n: a=a*np.exp(al*z[t]-al*al/2); e=a*h; a-=e; a[10]+=e[:3].sum(); a[11]+=e[3:10].sum(); a/=a.sum()
        X=T if k==0 else 1-T; o=dict(i=i,k=k,mint=y.sum(),pure=pure.sum(),cost=C[1639:1639+n].sum())
        for q in(.6,.75,.9): j=np.flatnonzero(X>=q); j=j[0] if len(j) else -1; o|={f'd{q}':j/4 if j>=0 else np.nan,f'b{q}':pure[:j if j>=0 else n].sum(),f'm{q}':y[:j if j>=0 else n].sum(),f'wrong{q}':((1-X)[:j if j>=0 else n]>=q).any()}
        rows.append(o); b=min(.4/(v0*365**.5),.85); L=[]
        for w in WG:
            D_=(w*O[:n,1]+(1-w)*O[:n,2])/(w*O[:n,0]+(1-w)*O[:n,3])
            for e in ZN:
                s=np.where(D_>e,1,np.where(D_<-e,0,-1)); ix=np.maximum.accumulate(np.where(s>=0,np.arange(n),-1)); H=np.where(ix>=0,s[ix],0)*b; L.append(50*(H*r).sum()-50*np.abs(np.diff(np.r_[0,H])).sum()*(.0008+.02*v0))
        POL.append(L)
D=pd.DataFrame(rows); M=lambda z:np.median(np.where(np.isnan(z),1e9,z)); q=lambda s:s.values.reshape(N,4)[:,1:]@FM; e=lambda z:f'{z.mean():.2f} ({z.std()/N**.5:.2f})'
for k,nm in enumerate('trend reversal decline sideways'.split()): d=D[D.k==k]; print(nm,'MINT',e(d.mint),'days to 60/75/90:',[M(d[f'd{z}']) for z in(.6,.75,.9)],'never 75: %.2f'%d['d0.75'].isna().mean(),'by 75%%: %.2f'%d['m0.75'].mean(),'first wrong at 60: %.2f'%d['wrong0.6'].mean())
F=-q(D.mint); G=D.mint.values.reshape(N,4)[:,0]; print('false loss',e(F),'| pure rule before 75%',e(-q(D['b0.75'])),'after',e(-q(D.pure)+q(D['b0.75'])),'before 90%',e(-q(D['b0.9'])),'costs',e(q(D.cost)),'| MINT as run, before 75%',e(-q(D['m0.75'])),'share %.2f'%(q(D['m0.75']).mean()/-F.mean()))
B=np.array(POL).reshape(N,4,-1); Pg=B[:,0]; Pf=-np.einsum('nkp,k->np',B[:,1:],FM); a=np.arange(N)%2==0
from scipy.optimize import linprog
sv=[]; 
for s in(a,~a):
    z=linprog(Pf[s].mean(0),A_eq=[Pg[s].mean(0)],b_eq=[.9*G[s].mean()],A_ub=[np.ones(Pg.shape[1])],b_ub=[1.]).x; sv.append(F[~s]*(Pg[~s]@z).mean()/G[~s].mean()-Pf[~s]@z)
sv=np.concatenate(sv); print('saved at 90% of trend profit',e(sv))
