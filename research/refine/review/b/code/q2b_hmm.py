"""Q2b: a richer model. Markov chain with K states of joint drift and swing, fitted on the old panel, judged on the new markets; and worlds made from it."""
from q1_exits import *
def slow(r,half=250): v=ew(r,half); s=np.r_[np.nan,v[:-1]]; s[:60]=np.nan; return s      # scale known the day before
def prep(MK,g):
    o=[]
    for k,(s,h,_) in MK.items():
        if h!=g: continue
        r=s.values.astype(float); sc=np.maximum(slow(r),1e-5); x=np.clip(r/sc,-8,8); o.append((k,s.index,r,sc,x))
    return o
@njit(cache=True)
def estep(x,P,mu,sd,pi):
    T=len(x); K=len(mu); a=np.zeros((T,K)); c=np.zeros(T); b=np.ones((T,K)); f=np.zeros((T,K))
    for t in range(T):
        for k in range(K): f[t,k]=np.exp(-.5*((x[t]-mu[k])/sd[k])**2)/sd[k]+1e-12
    for t in range(T):
        for k in range(K):
            q=pi[k] if t==0 else 0.
            if t>0:
                for j in range(K): q+=a[t-1,j]*P[j,k]
            a[t,k]=q*f[t,k]
        c[t]=a[t].sum(); a[t]/=c[t]
    X=np.zeros((K,K)); G0=np.zeros(K); G1=np.zeros(K); G2=np.zeros(K)
    for t in range(T-1,-1,-1):
        if t<T-1:
            nb=np.zeros(K)
            for j in range(K):
                for k in range(K): z=P[j,k]*f[t+1,k]*b[t+1,k]/c[t+1]; nb[j]+=z; X[j,k]+=a[t,j]*z
            b[t]=nb
        for k in range(K): w=a[t,k]*b[t,k]; G0[k]+=w; G1[k]+=w*x[t]; G2[k]+=w*x[t]*x[t]
    return np.log(c).sum(),X,G0,G1,G2
@njit(cache=True)
def filt(x,P,mu,sd,pi,ahead):
    """expected return and variance `ahead` days on, known at each close"""
    T=len(x); K=len(mu); p=pi.copy(); M=np.zeros(T); V=np.zeros(T)
    for t in range(T):
        if x[t]==x[t]:
            for k in range(K): p[k]*=np.exp(-.5*((x[t]-mu[k])/sd[k])**2)/sd[k]+1e-12
            p/=p.sum()
        q=p.copy()
        for i in range(ahead):
            n=np.zeros(K)
            for j in range(K):
                for k in range(K): n[k]+=q[j]*P[j,k]
            q=n
            if i==0: nx=n.copy()
        m=(q*mu).sum(); M[t]=m; V[t]=(q*(sd**2+mu**2)).sum()-m*m; p=nx
    return M,V
def fit(L,K,seeds=4,it=60):
    X=[x[60:] for *_,x in L]; best=None
    for sd0 in range(seeds):
        g=np.random.default_rng(sd0); sd=np.sort(g.uniform(.4,1.8,K)); mu=g.normal(0,.05,K); P=np.full((K,K),.03/(K-1)); np.fill_diagonal(P,.97); pi=np.full(K,1/K); ll0=-1e18
        for _ in range(it):
            A=[estep(x,P,mu,sd,pi) for x in X]; ll=sum(a[0] for a in A); S=[sum(a[i] for a in A) for i in range(1,5)]; P=(S[0]+.5)/(S[0]+.5).sum(1,keepdims=True); mu=S[2]/S[1]; sd=np.sqrt(np.maximum(S[3]/S[1]-mu**2,.01)); pi=S[1]/S[1].sum()
            if ll-ll0<1: break
            ll0=ll
        if best is None or ll>best[0]: best=(ll,P,mu,sd,pi)
    return best
@njit(cache=True)
def pol(r,M,V,sc,c,band,coin,cost,fund,ann,warm=200):
    """hold c x expected return over variance, long only, at most .85 for others 1.; trades when more than band x wished size away"""
    T=len(r); lag=0 if coin else 1; o=np.zeros(T); W=np.zeros(T); h=0.
    for t in range(warm,T-1-lag):
        s=sc[t+1] if t+1<T else sc[t]; m=M[t]*s-fund; w=min(max(c*m/(V[t]*s*s),0.),.85)
        if abs(w-h)>band*max(w,.1): o[t+1+lag]-=abs(w-h)*cost; h=w
        W[t+1+lag]=h; o[t+1+lag]+=h*(r[t+1+lag]-fund)
    return o,W
def evalset(L,g,F,c,band,base):
    coin=g=='coin'; D_=[]; S_=[]
    for k,ix,r,sc,x in L:
        M,V=filt(x,*F[1:],1 if coin else 2); s=np.nan_to_num(sc,nan=np.nanmedian(sc)); a,_=pol(r,M,V,s,c,band,coin,.0015 if coin else .0005,.03/365 if coin else 0.,1.); b=base(r,coin); a,b=a[250:],b[250:]
        if b.std()<1e-9 or len(a)<100: continue
        if a.std()<1e-9: a=b*0; sa=1.
        else: sa=a.std()
        D_.append((pd.Series(a/sa-b/b.std(),ix[250:]),g)); S_.append((sharpe(a,365 if coin else 252),sharpe(b,365 if coin else 252)))
    return D_,np.array(S_)
def mk(fix,br): return lambda r,coin: rule(r,coin,0,0,fix,br,.0015 if coin else .0005,.03/365 if coin else 0.)[0]
BASES={'MINT':mk(False,True),'repaired, with brake':mk(True,True),'repaired, no brake':mk(True,False)}
if __name__=='__main__':
    MK=markets(); NEW={**MK['unused'],**{'f:'+k:x for k,x in MK['fresh'].items()}}; O={}; PICK={}
    for g in('coin','other'):
        L=prep(MK['old'],g); L=[l for l in L if len(l[2])>400]; tr,ho=L[::2],L[1::2]; y=365 if g=='coin' else 252
        for K in(2,3,4):
            F=fit(tr,K); hl=sum(estep(x[60:],*F[1:])[0] for *_,x in ho); n=sum(len(x)-60 for *_,x in ho); flat=(F[1],np.full(K,(F[4]*F[2]).sum()),F[3],F[4]); h0=sum(estep(x[60:],*flat)[0] for *_,x in ho); o=np.argsort(F[2])
            O[f'{g} fit {K} states']=dict(drift_yearly_sharpe=(F[2]/F[3]*y**.5)[o].tolist(),swing=F[3][o].tolist(),days_in_state=(1/(1-np.diag(F[1])))[o].tolist(),share=F[4][o].tolist(),heldout_gain_of_letting_drift_vary=hl-h0,heldout_days=n)
            for c in(.1,.25,.5,1.,2.):
                for band in(.1,.3):
                    d,s=evalset(tr,g,F,c*(1. if g=='coin' else 1.),band,BASES['repaired, with brake']); v=float(np.mean(s[:,0]-s[:,1]))
                    if g not in PICK or v>PICK[g][0]: PICK[g]=(v,K,c,band,F)
            print(g,K,clean(O[f'{g} fit {K} states']),flush=True)
        print(g,'chosen on half the old panel',PICK[g][:4]); O[f'{g} chosen (gain on the tuning half, states, caution, band)']=list(PICK[g][:4])
    for nm,S in(('old, other half',MK['old']),('new',NEW)):
        for bn,b in BASES.items():
            D_=[]; Q=[]
            for g in('coin','other'):
                L=prep(S,g); L=[l for l in L if len(l[2])>400]
                if nm.startswith('old'): L=L[1::2]
                d,s=evalset(L,g,PICK[g][4],PICK[g][2],PICK[g][3],b); D_+=d; Q.append(s.mean(0).tolist())
            O[f'chain planner minus {bn} | {nm}']=boot2(D_)|dict(sharpes_coin_other=Q); print(nm,bn,clean(O[f'chain planner minus {bn} | {nm}']),flush=True)
    # worlds: from the fit, and two bolder ones by hand
    def sim(P,mu,sd,pi,s0,n=150,T=365*15,seed=3):
        g=np.random.default_rng(seed); K=len(mu); C=np.cumsum(P,1); k=g.choice(K,n,p=pi/pi.sum()); R=np.zeros((T,n))
        for t in range(T): u=g.random(n); k=np.minimum((u[:,None]>C[k]).sum(1),K-1); R[t]=np.clip(s0*(mu[k]+sd[k]*g.standard_normal(n)),-.9,2)
        return R
    def facts(r):
        o,W=rule(r,True,0,0,True,True,.0015,.03/365); i=np.flatnonzero(np.diff(np.r_[0,W>0,0])); a,b=i[::2],i[1::2]; return [(e-s,o[s:e].sum(),max(np.cumsum(W[s:e]*r[s:e]).max(),0),(W[s:e]*r[s:e]).sum()) for s,e in zip(a,b)]
    def P3(d): d=np.array(d,float); K=len(d); P=np.zeros((K,K)); [P.__setitem__((i,j),(1-1/d[i]) if i==j else 1/d[i]/(K-1)) for i in range(K) for j in range(K)]; w=np.linalg.matrix_power(P,4000)[0]; return P,w
    y=365**.5; FC=PICK['coin'][4]; H={'fitted coins':(FC[1],FC[2],FC[3],FC[4],.055)}
    for nm,(d,sh_,sd) in {'calm rise, sideways, wild fall':((45,45,20),(2.6,0.,-3.5),(.75,.9,1.7)),'the same, stronger':((60,60,25),(3.5,0.,-5.),(.7,.9,1.7)),'trend eras':((60,60,400),(3.,-3.,.3),(.9,1.1,.9))}.items(): P,w=P3(d); sd=np.array(sd); H[nm]=(P,np.array(sh_)*sd/y,sd,w,.033)
    for nm,(P,mu,sd,pi,s0) in H.items():
        R=sim(P,mu,sd,pi,s0); res=[]
        for c in(.1,.25,.5,1.,2.):
            for band in(.1,.3):
                q=[]; 
                for i in range(R.shape[1]): x=R[:,i]/s0; M,V=filt(x,P,mu,sd,pi/pi.sum(),1); q.append(sharpe(pol(R[:,i],M,V,np.full(len(x),s0),c,band,True,.0015,.03/365,1.)[0][250:],365))
                res.append((float(np.mean(q)),c,band))
        b=[sharpe(BASES['repaired, with brake'](R[:,i],True)[250:],365) for i in range(R.shape[1])]; ho=[sharpe(R[250:,i],365) for i in range(R.shape[1])]; A=np.array(sum([facts(R[:,i]) for i in range(R.shape[1])],[])); w=A[:,1]>0; ex=[np.mean([sharpe(rule(R[:,i],True,e,1,True,True,.0015,.03/365)[0][250:],365) for i in range(R.shape[1])])-np.mean(b) for e in(1,2)]
        O[f'world: {nm}']=dict(best_planner=max(res)[0],mint_repaired=float(np.mean(b)),gap=max(res)[0]-float(np.mean(b)),se=float(np.std(b)/len(b)**.5),hold=float(np.mean(ho)),win=float(w.mean()),days=float(A[:,0].mean()),trades=float(len(A)/(R.size/365)),giveback=float((A[w,2]-A[w,3]).sum()/A[w,2].sum()),win_over_loss=float(A[w,1].mean()/-A[~w,1].mean()),exit_gain_trailing_low20=[float(e) for e in ex]); print(nm,clean(O[f'world: {nm}']),flush=True)
    save('q2b_chain',O)
