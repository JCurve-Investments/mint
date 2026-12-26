"""Own planning simulator: every candidate is a set of weights on the same random histories."""
from cand import *
ST=['O','M','L','E','C','cheap','crash','res','ins','sh','one','new']; IX={k:i for i,k in enumerate(ST)}
EV=['ex1','ex2','ex3','keep1','keep2','gold1','gold2','broker','btc50']; RATE=np.array([.01,.01,.01,.005,.005,.001,.001,.001,.01])
W_={'1':dict(O=1),'2':dict(M=1,cheap=1),'3':dict(C=.6,cheap=.6,res=.2,crash=1),'3b':dict(C=.6,cheap=.6,res=.2,crash=1,ins=.1),'4':dict(L=.9,cheap=.9,crash=1),'5':dict(L=1,cheap=1,crash=1),'6':dict(E=1,cheap=1,crash=1),'7a':dict(L=1,cheap=1,crash=1),'7b':dict(L=1,cheap=1,crash=1),'8':dict(L=1,cheap=1,crash=1,sh=1,one=-.13),'9':dict(L=.6,cheap=.6)}
FLOOR={'7a':.10,'7b':.15}; vec=lambda d:np.array([float(d.get(k,0)) for k in ST])
def shapes(M,I=None,late=False,vol=None):
    I=I or allin(M); P=past(M,I,only=['1','2','L','E']); c=fundtrend(M,I['l']); ir=pd.Series(M.ir,DAYS); S={}
    for f,r,q in(('O',P['1'].r,I['m'].risk),('M',P['2'].r,I['m'].risk),('L',P['L'].r,I['l'].risk),('E',P['E'].r,I['e'].risk),('C',pd.Series(c.r,DAYS),c.risk)): S[f]=(r-ir,pd.Series(np.asarray(q),DAYS))
    sl=pd.DataFrame(dict(crash=.1*M.kd,res=M.res-M.ir,ins=M.cat-M.ir,sh=.0025*M.sh),DAYS)[A:Z]; sl=sl-sl.mean(); X={}
    for t,a in enumerate((LG,A)): X[t]=NS(e=np.array([S[f][0][a:Z].values for f in ST[:5]]),q=np.array([S[f][1][a:Z].values for f in ST[:5]]),ir=ir[a:Z].values)
    return NS(X=X,sl=sl.values.T,n20=len(sl))
def level(x,m,v,mode):
    """daily excess wanted from each form at full size, m = belief for the original full-size MINT (vector), v = swing factor (vector)"""
    s2=x.e.var(1)*365; mu=x.e.mean(1); q=x.q.mean(1); f=lambda i:(np.log1p(np.maximum(m,-50)/100)+s2[i]*v**2/2)/365-x.ir.mean(); aM=f(0)
    if mode=='dead': return np.zeros((5,len(m)))
    if mode=='size': return np.array([aM*q[i]/q[0] for i in range(5)])
    if mode=='same': return np.array([f(i) for i in range(5)])
    return np.array([mu[i]*v-(mu[0]*v-aM)*q[i]/q[0] if i in(0,2,3,4) else aM for i in range(5)])      # edge kept
def draw(S,rng,B,N,mid=12.,sd=4.7,mode='size',doubts=False,crash=.5,crash_sd=None,shl=.9,new=None,L=91,m=None,vol=1.):
    """streams [len(ST), B, N] float32, T-bills [B,N]"""
    nb=N//L+1; late=rng.random(B)<.5; a=rng.integers(0,10**9,(B,nb)); a2=rng.integers(0,10**9,(B,nb)); z=rng.standard_normal((3,B)); u=rng.random((3,B)); tri=np.maximum(.5+.36*rng.standard_normal(B),0); X=np.zeros((len(ST),B,N),'f4'); ir=np.empty((B,N),'f4'); m=mid+sd*z[0] if m is None else m; v=(np.exp(.12*z[1]) if doubts else np.ones(B))*vol; dt=rng.exponential(365/.03,B) if doubts else np.full(B,1e9); of=np.arange(L)
    for t in(0,1):
        j=np.flatnonzero(late==t); x=S.X[t]; n=len(x.ir); i=((a[j][...,None]+of)%n).reshape(len(j),-1)[:,:N]; ir[j]=x.ir[i]; lv=level(x,m[j],v[j],mode); i2=i if t else ((a2[j][...,None]+of)%S.n20).reshape(len(j),-1)[:,:N]; alive=(np.arange(N)[None]<dt[j][:,None])
        for f in range(5): qq=x.q[f]/x.q[f].mean(); X[f][j]=v[j][:,None]*(x.e[f][i]-x.e[f].mean()*qq[i])+(lv[f][:,None]*alive)*qq[i]
        for k,(nm,b) in enumerate((('crash',crash*2*u[0][j]),('res',u[1][j]),('ins',6*u[2][j]),('sh',np.full(len(j),shl)))): X[IX[nm]][j]=S.sl[k][i2]+b[:,None]/36500
    X[IX['cheap']]=tri[:,None]/36500; X[IX['one']]=1/36500
    if new: sr,sw=new; X[IX['new']]=rng.standard_normal((B,N))*sw/100/365**.5+sr*sw/36500        # invented unlinked income, swing sw points
    return X,ir
@njit(cache=True,fastmath=True)
def go(X,ir,W,FL,ed,EL,n5,part=False):
    """W[c,J] weights, FL[c] floor (0 none), ed[B,e] event days, EL[c,e] losses. Out: growth 5.5y, fall 5.5y, growth N, fall N, share of positive years, below start at end"""
    C,J=W.shape; B,N=ir.shape; O=np.empty((C,B,5)); 
    for c in range(C):
        nz=np.flatnonzero(W[c]); w=W[c][nz]; d=FL[c]
        for b in range(B):
            V=pk=1.; f=0.; k=min(1.,5.5*d) if d>0 else 1.; y0=1.; py=0; hit=False
            for i in range(N):
                r=0.; z=0.
                for s in range(len(nz)):
                    if part and nz[s]>5: z+=w[s]*X[nz[s],b,i]              # part: the floor steers the trend only, the rest stands
                    else: r+=w[s]*X[nz[s],b,i]
                g=ir[b,i]+k*r+z; V*=1+g
                for e in range(ed.shape[1]):
                    if ed[b,e]==i: V*=1-k*EL[c,e]
                if V>pk: pk=V
                u=1-V/pk
                if u>f: f=u
                if d>0: kd=k*(1+ir[b,i]+r)/(1+g); kn=max(0.,min(1.,5.5*(1-(1-d)*pk/V))); V*=1-.001*abs(kn-kd); k=kn
                if (i+1)%365==0: py+=V>y0; y0=V
                if i==n5-1: O[c,b,0]=V; O[c,b,1]=f
            O[c,b,2]=V; O[c,b,3]=f; O[c,b,4]=py/(N//365)
    O[:,:,0]=100*(O[:,:,0]**(365/n5)-1); O[:,:,2]=100*(O[:,:,2]**(365/N)-1); O[:,:,1]*=100; O[:,:,3]*=100; O[:,:,4]*=100
    return O
def run(S,W,FL=None,EL=None,B=6000,N=3650,n5=2008,seed=7,chunk=500,fail=False,doubts=False,part=False,**k):
    W=np.array([vec(w) for w in W]) if isinstance(W[0],dict) else np.asarray(W); C=len(W); FL=np.zeros(C) if FL is None else np.asarray(FL,float); EL=np.zeros((C,9)) if EL is None else EL; R=[]
    for c in range(0,B,chunk):
        rng=np.random.default_rng([seed,c]); X,ir=draw(S,rng,chunk,N,doubts=doubts,**k); g2=np.random.default_rng([seed,c,9]); ed=np.ceil(g2.exponential(1,(chunk,9))*365/RATE).astype(np.int64); on=np.r_[np.full(8,fail),doubts]; ed=np.where(on,ed,-1); R.append(go(X,ir,W,FL,ed,EL,n5,part))
    return np.concatenate(R,1)
def losses(P,a=A,z=Z):
    """average loss of each candidate at each event, nothing back; broker: a tenth missing"""
    O={}
    for n,p in P.items():
        q=p.z[a:z].mean(); x=.5*q.exch; one=n=='1'; O[n]=np.array([q.exch if one else x+q.K/3,0 if one else x+q.K/3,0 if one else q.K/3,q.keep/2,q.keep/2,q.gold if one else q.gold/2+q.res/2,0 if one else q.gold/2+q.res/2,.1*q.broker,.5*q.net])
    return O
summ=lambda o:dict(ret=np.median(o[:,0]),lo=np.quantile(o[:,0],.05),hi=np.quantile(o[:,0],.95),f5=np.median(o[:,1]),f5_1in5=np.quantile(o[:,1],.8),f5_1in20=np.quantile(o[:,1],.95),ret10=np.median(o[:,2]),lo10=np.quantile(o[:,2],.05),hi10=np.quantile(o[:,2],.95),f10=np.median(o[:,3]),f10_1in5=np.quantile(o[:,3],.8),f10_1in20=np.quantile(o[:,3],.95),pos_years=o[:,4].mean())
