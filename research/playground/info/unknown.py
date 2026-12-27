"""Truth unknown: swing read as MINT reads it; (own) true laws, (other) laws of another world, (fit) one of 54 laws x 3 shares fitted to 129 breakouts, 20 draws"""
from ana import *; from core import *; from main import paths,WG,EG
import itertools,time,sys
K0=spec('A',1.)
def cand_(ts,tl,fs,nu):
    kd,dr,pr,_,_,_,_=K0; dr=np.r_[S_T*ts,dr[3:]*fs]; L=[tl,10,70,70]; ph=np.array([np.exp(-G_/(4*x)) for x in L]); ph/=ph.sum(1)[:,None]; sv=np.c_[np.ones(4),1-np.cumsum(ph,1)]; hz=np.c_[np.where(sv[:,:-1]>1e-12,ph/np.maximum(sv[:,:-1],1e-12),1.),np.ones((4,HF-1200))]; return kd,dr,pr,np.clip(hz,0,1),nu,0.,1.
CA=[(a,cand_(*a)) for a in itertools.product((.5,1.,2.),(30,80,160),(0.,1.,3.),(0.,3.))]
from math import lgamma,log,pi
@njit(cache=True)
def loglik(r,sg,v0,kd,dr,pr,hz,nu):
    a=pr.copy(); E=np.zeros(2); L=0.
    for t in range(len(r)):
        x=r[t]/sg[t]; x=min(max(x,-8.),8.) if nu==0 else x; q=v0/4/sg[t]; l0=np.exp(-.5*x*x) if nu==0 else (1+x*x/(nu-2))**(-(nu+1)/2); E*=l0
        for k in range(len(kd)):
            y=x-dr[k]*q; a[k]*=np.exp(-.5*y*y) if nu==0 else (1+y*y/(nu-2))**(-(nu+1)/2); z=a[k]*hz[kd[k],t]; a[k]-=z; E[0 if kd[k]==0 else 1]+=z
        S=a.sum()+E.sum(); L+=np.log(S); a/=S; E/=S
    g=E[0]
    for k in range(len(kd)): g+=a[k] if kd[k]==0 else 0.
    return L,g
def const(nu): return -.5*log(2*pi) if nu==0 else lgamma((nu+1)/2)-lgamma(nu/2)-.5*log(pi*(nu-2))
def swing(P,r): q=np.r_[P[0],P[0][-1]*np.cumprod(1+r)]; return mint(q)[1][PB-1:-1]
def fit(w,p,j,rng):
    ep=[]; it=paths(w,p,129,1000+j); byi={}
    for i,k,P,v0,h,(r,sg,mu,d) in it: byi.setdefault(i,[]).append((r,swing(P,r)/2,v0))
    ep=[byi[i][0 if rng.random()<p else 1+rng.choice(3,p=FM)] for i in byi]; best=(-1e99,)
    for a,S in CA:
        l=[loglik(r,s,v,S[0],S[1],S[2],S[3],S[4]) for r,s,v in ep]; L=np.array([x[0] for x in l])+HF*const(S[4]); g=np.array([x[1] for x in l])
        for q in(.1,.2,.4): t=L.sum()+np.log(2*(q*g+(1-q)*(1-g))).sum(); best=max(best,(t,a,q),key=lambda x:x[0])
    return best
if __name__=='__main__':
    w=sys.argv[1]; p=.2; N=700; t0=time.time(); rng=np.random.default_rng(5); fits=[fit(w,p,j,rng) for j in range(20)]; print(w,'fitted laws',pd.Series([str(f[1:]) for f in fits]).value_counts().head(4).to_dict(),round(time.time()-t0))
    uniq={}; [uniq.setdefault(f[1],cand_(*f[1])) for f in fits]; oth={x:spec(x,fair(x,p)) for x in'ABC'}; SPE={('law',x):s for x,s in oth.items()}|{('fit',a):s for a,s in uniq.items()}
    Y={k:[] for k in SPE}; M=[]
    for i,k,P,v0,h,(r,sg,mu,d) in paths(w,p,N,1):
        n=min((d+183)//4*4,HF); q=np.r_[P[0],P[0][-1]*np.cumprod(1+r)]; W,V,TO=mint(q); sl=slice(PB-1,PB-1+n); v=V[sl]; rr=r[:n]; M.append((50*W[sl]*rr-50*TO[sl]*(.0008+.02*v)).sum()); b=np.minimum(.4/(v*365**.5),.85)
        for key,S in SPE.items():
            F=filt(rr,v/2,v0,*S); Y[key].append([[policy(F,b,rr,v,x,e,1.,.2).sum() for e in EG] for x in WG])
    M=np.array(M); Gm=M[::4]; Fm=M.reshape(-1,4)[:,1:]@FM; res=[]
    for key in Y:
        A=np.array(Y[key]).reshape(N*4,-1); P_,Q_=GF(None,A); z=frontier(P_,Q_,[.9*Gm.mean()])[0]; s=saving(z[0],z[1],Gm,Fm) if np.isfinite(z).all() else (np.nan,np.nan); c=1 if key[0]=='law' else sum(f[1]==key[1] for f in fits); res.append(dict(world=w,kind=key[0],law=str(key[1]),draws=c,saved_at_90=round(s[0],3),error=round(s[1],3)))
    res=pd.DataFrame(res); res.to_csv(f'out/unknown_{w}.csv',index=False); print(res.to_string()); f=res[res.kind=='fit']; print('fitted: mean saved',np.average(f.saved_at_90.fillna(0),weights=f.draws).round(3),'MINT false loss',Fm.mean().round(3),round(time.time()-t0),'s')
