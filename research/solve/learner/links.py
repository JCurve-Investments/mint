"""Design 3: learn how markets move together (daily, strong feedback); earn by not holding the same risk twice. No pay forecast: every trend is assumed to pay alike per unit of its own swing."""
from score import *
CAL=pd.bdate_range('1962-01-01','2025-06-30'); CP=((CAL.year-1920)*2+(CAL.month>6)).values.astype(np.int64)
def series(M):
    """b: wanted risk units of E1 (B and G mean), g: units of holding per risk unit, u: next move in target units, cs; all on CAL, known at that day's close"""
    if M['ppy']==365.:
        k=M['ix'].dayofweek<5; ix=M['ix'][k]; p=M['p'][k]; nx=np.r_[p[1:]/p[:-1]-1,0.]; M=dict(M,ix=ix,p=p,ex=nx,rg=M['rg'][k],still=M['still'][k],ppy=261.)
    M=prep(M); s=M['s0']; w0=size(M,M['v']); H=(hold(M,'B',w0)+hold(M,'G',w0))/2; sg=np.fmax(M['v']*M['ppy']**.5,1e-4); g=M['tg']/sg; b=H/g
    d=M['ix'].normalize(); q=CAL.get_indexer(d); ok=(q>=0)&np.isfinite(g)&(np.arange(len(q))>=s)&(np.arange(len(q))<len(q)-1); T=len(CAL); O=np.zeros((5,T),np.float64); O[3]=np.nan
    O[0,q[ok]]=b[ok]; O[1,q[ok]]=g[ok]; O[2,q[ok]]=M['u'][ok]; O[3,q[ok]]=(M['r']/np.fmax(np.r_[np.nan,M['v'][:-1]],1e-5))[ok].clip(-6,6); O[4,q[ok]]=M['cs'][ok]
    # holidays: keep yesterday's wish and size, no move
    a,z=q[ok][0],q[ok][-1]; miss=np.ones(T,bool); miss[q[ok]]=False
    for t in range(a+1,z+1):
        if miss[t]: O[0,t],O[1,t],O[4,t]=O[0,t-1],O[1,t-1],O[4,t-1]; O[2,t]=0.; O[3,t]=0.
    live=np.zeros(T,bool); live[a:z+1]=True; return O,live
@njit(cache=True)
def solve(C,b,n):
    """max b.x - x C x / 2, x >= 0, by coordinate steps"""
    x=b.copy()
    for it in range(60):
        m=0.
        for i in range(n):
            if b[i]<=0: x[i]=0.; continue
            s=b[i]
            for j in range(n):
                if j!=i: s-=C[i,j]*x[j]
            z=max(s/C[i,i],0.); m=max(m,abs(z-x[i])); x[i]=z
        if m<1e-4: break
    return x
@njit(cache=True)
def run(Bq,G,U,Z,CS,live,hl,sh,freeze,lag,line,cm,norm=0):
    """one book. freeze=0: no links (x=b); >0: each pair's link is learnt for that many days and then held; <0: learnt for ever. Returns gross, cost, lowest etc. per day"""
    N,T=Bq.shape; L=.5**(1/hl); S=np.zeros((N,N)); Wt=np.zeros((N,N)); D=np.zeros((N,N)); E=np.zeros((N,N)); nd=np.zeros((N,N)); C=np.eye(N); k=np.zeros(N); O=np.zeros((2,T)); pz=np.zeros(N); K=np.zeros((N,T)); ks=np.zeros(N)
    for t in range(T):
        q=np.zeros(N)
        for i in range(N): z=Z[i,t] if (live[i,t] and Z[i,t]==Z[i,t]) else 0.; q[i]=z+pz[i]; pz[i]=z
        if freeze!=0:
            for i in range(N):
                for j in range(i+1,N):
                    if live[i,t] and live[j,t] and (freeze<0 or nd[i,j]<freeze):
                        S[i,j]=L*S[i,j]+q[i]*q[j]; D[i,j]=L*D[i,j]+q[i]**2; E[i,j]=L*E[i,j]+q[j]**2; nd[i,j]+=1
            r=0.;c=0
            for i in range(N):
                for j in range(i+1,N):
                    if nd[i,j]>0: a=S[i,j]/max((D[i,j]*E[i,j])**.5,1e-9); w=min(nd[i,j]/60.,1.); C[i,j]=a*w
                    if live[i,t] and live[j,t]: r+=C[i,j]; c+=1
            r=r/c if c else 0.; A=np.eye(N)
            for i in range(N):
                for j in range(i+1,N): a=(1-sh)*C[i,j]+sh*max(r,0.); A[i,j]=A[j,i]=min(a,.95)
        b=np.zeros(N)
        for i in range(N): b[i]=Bq[i,t] if live[i,t] else 0.
        x=solve(A,b,N) if freeze!=0 else b
        if norm>0 and b.sum()>0:
            if norm==1: x=x*b.sum()/max(x.sum(),1e-9)                       # same total risk as today's rule, other shares
            if norm>=2:
                y=x if norm==2 else b; r2=0.; r3=0.
                for i in range(N):
                    for j in range(N): r2+=y[i]*y[j]*A[i,j]
                x=y*b.sum()/N**.5/max(r2,1e-9)**.5*(1. if norm==2 else 1.)            # book swing as if the links were zero on average: size by the book's own forecast swing
        if norm<0 and b.sum()>0:                                       # design 3b: more where the link with the rest is higher; same total risk
            x=np.zeros(N)
            for i in range(N):
                r1=0.; c1=0
                for j in range(N):
                    if j!=i and live[j,t] and live[i,t]: r1+=C[min(i,j),max(i,j)]; c1+=1
                if c1>0: x[i]=b[i]*(.1+max(r1/c1,0.))**(-norm)
            x=x*b.sum()/max(x.sum(),1e-9)
        for i in range(N):
            w=x[i]*G[i,t]; 
            if abs(w-k[i])>line or (w==0 and k[i]>0) or (w>0 and k[i]==0): O[1,t]+=abs(w-k[i])*CS[i,t]*cm; k[i]=w
            K[i,t]=k[i]
            O[0,t]+=(k[i] if lag==0 else ks[i])*U[i,t]; ks[i]=k[i]
    return O,K
def draw(kinds,names,live,nb,size_,seed):
    """random books: kinds in turn, markets with at least 8 years (coins 4) of life"""
    g=np.random.default_rng(seed); G={k:[i for i,(kk,n) in enumerate(zip(kinds,names)) if kk==k] for k in dict.fromkeys(kinds)}; ks=list(G); B=[]
    for b in range(nb): B.append(np.array(sorted(sum([list(g.choice(G[ks[(b+i)%len(ks)]],min(size_//len(ks)+(i<size_%len(ks)),len(G[ks[(b+i)%len(ks)]])),replace=False)) for i in range(len(ks))],[]))))
    return B
