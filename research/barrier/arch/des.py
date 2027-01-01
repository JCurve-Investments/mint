"""The six learners. Every design returns a holding path (share of full size) for a market, or a multiplier on E1. No future data: fit(t) uses rows before t."""
import sys; sys.dont_write_bytecode=True
import warnings; warnings.filterwarnings("ignore")
import pickle,numpy as np,pandas as pd; from numba import njit; from scipy.optimize import minimize
T=pd.Timestamp; NX=8
def X_(D):
    """facts for the policy: E1's holding; then room x (1, six facts)"""
    return np.c_[D.h0.values,D.w0.values[:,None]*np.c_[np.ones(len(D)),D[[f'x{i}' for i in range(6)]].values]]
# ---------- direct policy / state filter: gradient of money after cost
@njit(cache=True)
def grad(th,X,u,c,base,mode,lam_r):
    """h=clip(base*(mode)+..): mode 0: h=clip(X.th,0,1); mode 1: h=base*clip(X.th,0,2). value = sum h*u - c*|dh| - lam/2*(h*u)^2"""
    n,k=X.shape; f=0.; g=np.zeros(k); hp=0.; dp=np.zeros(k); eps=.02
    for t in range(n):
        s=0.
        for j in range(k): s+=X[t,j]*th[j]
        top=1. if mode==0 else 2.; q=min(max(s,0.),top); ins=1. if 0<s<top else 0.; b=1. if mode==0 else base[t]; h=b*q
        x=h*u[t]; dd=h-hp; r=(dd*dd+eps*eps)**.5; f+=x-lam_r/2*x*x-c[t]*(r-eps); a=u[t]-lam_r*x*u[t]; z=c[t]*dd/r
        for j in range(k): d=b*ins*X[t,j]; g[j]+=a*d-z*(d-dp[j]); dp[j]=d
        hp=h
    return f,g
def fitpol(L,pull,mode,lam_r,prior,own=None,k=None):
    """L list of (X,u,c,base,weight). common t"""
    N=sum(len(a[1])*a[4] for a in L); sc=1/np.array([max(np.sqrt(np.mean([np.mean(a[0][:,j]**2) for a in L])),1e-6) for j in range(len(prior))])
    def o(z):
        th=prior+z*sc; f=0.; g=np.zeros(len(z))
        for X,u,c,b,w in L: a,d=grad(th,X,u,c,b,mode,lam_r); f+=w*a; g+=w*d
        return -(f/N-pull*(z@z)*1e-6)*1e4,-(g/N*sc-2e-6*pull*z)*1e4
    best=None
    for z0 in(np.zeros(len(prior)),np.full(len(prior),.05)):
        r=minimize(o,z0,jac=True,method='L-BFGS-B',options=dict(maxiter=60)); best=r if best is None or r.fun<best.fun else best
    return prior+best.x*sc,sc
def fitown(a,th,sc,pull,mode,lam_r):
    """one market's own departure from the common t, pulled back with strength pull (in days of evidence)"""
    X,u,c,b,w=a
    def o(z): f,g=grad(th+z*sc,X,u,c,b,mode,lam_r); return -(f-pull*1e-4*(z@z))*1e2,-(g*sc-2e-4*pull*z)*1e2
    r=minimize(o,np.zeros(len(th)),jac=True,method='L-BFGS-B',options=dict(maxiter=30)); return th+r.x*sc
def act(th,X,mode): return np.clip(X@th,0,1 if mode==0 else 2)
def rprice(L):
    """risk price: the one at which E1's own size is right on TRAIN"""
    m=sum(w*D.xE.sum() for D,w in L); v=sum(w*(D.xE**2).sum() for D,w in L); return max(m/v,.5)
# ---------- b Bayes
def monthly(D):
    x=D.xE.values; sd=pd.Series(x).expanding(120).std().shift(1).values; on=np.abs(D.h0.values)>.01; m=D.index.to_period('M'); z=np.where(on&(sd>0),x/sd,np.nan)
    g=pd.Series(z).groupby(np.asarray(m.astype(str))); s=g.sum(min_count=5)/g.count()**.5; s.index=pd.PeriodIndex(s.index,freq='M'); return s.clip(-6,6)
TAU=(.1,.2,.4,.8); HL=(1,3,10,60)           # lasting spread of the yearly reward; half-life in years
@njit(cache=True)
def kal(y,tau,ph,rv,m0):
    """monthly score y = m/sqrt(12)+noise; m returns to m0 with speed ph, lasting spread tau. beliefs BEFORE each month"""
    n=len(y); m=m0; v=tau*tau; ll=0.; M=np.empty(n+1); V=np.empty(n+1); M[0]=m; V[0]=v; r12=12**.5
    for t in range(n):
        if y[t]==y[t]: e=y[t]-m/r12; q=v/12+rv; ll+=-.5*(np.log(q)+e*e/q); k=v/r12/q; m+=k*e; v-=k*v/r12
        m=m0+ph*(m-m0); v=ph*ph*v+(1-ph*ph)*tau*tau; M[t+1]=m; V[t+1]=v
    return M,V,ll
def phi(h): return .5**(1/(12*h))
class Bayes:
    def fit(s,Z,end):
        """Z months x TRAIN markets"""
        Z=Z[:end]; s.n=Z.notna().sum(axis=1); s.c=Z.mean(axis=1).where(s.n>=5); W=Z.sub(s.c,axis=0); s.rv=float(np.nanvar(W.values)); rc=float(np.nanvar(s.c)); s.rc=rc
        gm=[(mu,a,h) for mu in(0,.15,.3,.5,.7) for a in TAU for h in HL]; l=np.array([kal(s.c.values,a,phi(h),max(rc-a*a/12,.3*rc),mu)[2]-.5*((mu-.3)/.3)**2 for mu,a,h in gm]); s.g=[(x,w) for x,w in zip(gm,np.exp(l-l.max())/np.exp(l-l.max()).sum()) if w>1e-3]
        hm=[(a,h) for a in TAU for h in HL]; q=max(1.,len(W.columns)/8.)                 # 130 markets count as about 8: likelihood tempered
        L=np.array([sum(kal(W[m].values,a,phi(h),s.rv,0.)[2] for m in W)/q for a,h in hm]); s.h=[(x,w) for x,w in zip(hm,np.exp(L-L.max())/np.exp(L-L.max()).sum()) if w>1e-3]; return s
    def post(s,z,common,stop=None):
        """beliefs for each month (made before the month). common: mean z of TRAIN markets by month; stop: no learning after"""
        ix=common.index; c=common.copy(); w=z.reindex(ix)-c; w=w.where(c.notna())
        if stop is not None: c[ix>stop]=np.nan; w[ix>stop]=np.nan
        mg=np.zeros(len(ix)+1); vg=mg.copy(); mm=mg.copy(); vm=mg.copy()
        for (mu,a,h),k in s.g: m,v,_=kal(c.values,a,phi(h),max(s.rc-a*a/12,.3*s.rc),mu); mg+=k*m; vg+=k*(v+m*m)
        for (a,h),k in s.h: m,v,_=kal(w.values,a,phi(h),s.rv,0.); mm+=k*m; vm+=k*(v+m*m)
        M=mg+mm; V=vg-mg**2+vm-mm**2
        if stop is not None: i=int((ix<=stop).sum()); M[i:]=M[i]; V[i:]=V[i]
        return pd.Series(M[:-1],ix),pd.Series(V[:-1],ix)
def bsize(M,V): return (M/.3/(1+V)).clip(0,2)
# ---------- c cells
def cells(D):
    a=np.digitize(D.x1,(0,.75)); b=np.digitize(D.x3,(0,1.)); v=np.digitize(D.x4,(-.15,.15)); on=(D.h0>.01).values.astype(int); return (a*18+b*6+v*2+on)
def cellstreams(D):
    """gain of OUT, 1.5x, HOLD against E1, per day, costs of moving spread over an assumed 10-day stay"""
    h=D.E1.values; u=D.u.values; c=D.c.values; w=D.w0.values; return np.c_[-h*u-c*h*.1,.5*h*u-c*.5*h*.1,(w-h)*u-c*np.abs(w-h)*.1]
def celltab(L,Z):
    """L list (D,weight) -> action of each cell by lower bound"""
    R=[]
    for D,wt in L:
        if len(D)<50: continue
        G=pd.DataFrame(cellstreams(D)*wt,columns=[0,1,2]); G['n']=wt; G['c']=cells(D); G['q']=D.index.year*2+(D.index.month>6); R.append(G.groupby(['c','q']).sum())
    A=pd.concat(R).groupby(level=[0,1]).sum(); O={}
    for c,g in A.groupby(level=0):
        if len(g)<8: continue
        m=g[[0,1,2]].sum()/g.n.sum(); e=g[[0,1,2]].sub(pd.DataFrame(np.outer(g.n,m),g.index,[0,1,2])); se=(e**2).sum()**.5/g.n.sum()*(len(g)/(len(g)-1))**.5; lb=m-Z*se
        if lb.max()>0: O[c]=int(lb.idxmax())
    return O
def cellact(D,O):
    c=cells(D); h=D.E1.values; r=h.copy()
    for k,a in O.items(): i=c==k; r[i]=(0*h,1.5*h,D.w0.values)[a][i]
    return np.clip(r,0,1)
# ---------- d specialists
EX=['fast','slow','brk','hold']
def specs(D,scale=True):
    """daily excess of E1, four specialists at E1's past swing, and zero (T-bills); and their holdings"""
    c=D.c.values; u=D.u.values; H=[D.E1.values]; x=[D.xE.values]; s0=pd.Series(D.xE.values).ewm(halflife=250,min_periods=60).std().shift(1).values
    for e in EX:
        h=D[e].values; z=h*u-c*np.abs(np.diff(h,prepend=0)); k=np.nan_to_num(np.clip(s0/pd.Series(z).ewm(halflife=250,min_periods=60).std().shift(1).values,.2,2.),nan=1.,posinf=1.); k=pd.Series(k).iloc[::21].reindex(range(len(k))).ffill().values; H.append(h*k); x.append(z*k)
    H.append(0*u); x.append(0*u); return np.array(x).T,np.array(H).T
@njit(cache=True)
def dprod(X,eta,p0,stop,ext):
    """D-Prod: X[:,0] is the fixed benchmark. returns weights held each day. ext: extra specialist (crowd) already in X"""
    n,m=X.shape; w=np.full(m,(1-p0)/(m-1)); w[0]=p0; W=np.empty((n,m))
    for t in range(n):
        s=w.sum(); W[t]=w/s
        if t<stop:
            for i in range(1,m): w[i]*=max(1+eta*(X[t,i]-X[t,0]),.05)
    return W
# ---------- f speed of adaptation
@njit(cache=True)
def online(X,sg,th0,a,b,stop,lam):
    """mix of specialists moved by the gradient of (profit - risk) each day; X daily excess in swings of E1"""
    n,m=X.shape; th=th0.copy(); W=np.empty((n,m)); 
    for t in range(n):
        W[t]=th
        if t<stop:
            y=0.
            for i in range(m): y+=th[i]*X[t,i]
            for i in range(m): th[i]=max(0.,min(1.5,th[i]+a*(X[t,i]-lam*y*X[t,i])+b*(th0[i]-th[i])))
    return W
