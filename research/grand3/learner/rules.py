"""Rules and score. Every rule returns the share held on day t (0..1) from days up to t-2. z = income in daily swings."""
import numpy as np,pandas as pd,pickle,json
from numba import njit
from scipy.optimize import minimize
G=np.arange(-4,8.01,.25)          # grid of yearly Sharpes
RUN='/home/user/w/run/r3/learner/'
def shift2(a,fill=0.): return np.r_[np.full(2,fill),a[:-2]]
# ---------- simple rules; a = admission day
def hold(x,**k): return np.ones(len(x['z']))
def cash(x,**k): return np.zeros(len(x['z']))
def ndays(x,L=.5,**k):   # L in years: last L years above zero
    z=x['z'];n=int(L*x['A']);c=np.r_[0,np.cumsum(z)];w=np.ones(len(z));w[n:]=(c[n+1:]-c[1:-n])>0;return shift2(w,1.)
@njit(cache=True)
def _fall(z,a,X,back,L):
    n=len(z);w=np.ones(n);on=True;c=0.;pk=0.;tr=0;cs=np.zeros(n+1)
    for t in range(n): cs[t+1]=cs[t]+z[t]
    pk=cs[max(a-1,0)]
    for t in range(max(a-1,0),n):
        c=cs[t+1]
        if on:
            pk=max(pk,c)
            if pk-c>X: on=False;tr=t
        elif back and t-tr>=L and c-cs[t+1-L]>0: on=True;pk=c
        w[t]=1. if on else 0.
    return w
def fall(x,X=1.,back=True,**k): A=x['A'];return shift2(_fall(x['z'],x['adm'],X*np.sqrt(A),back,A//4),1.)   # X in yearly swings; back after a good quarter
@njit(cache=True)
def _cus(z,a,m0,b,back):
    n=len(z);w=np.ones(n);s=0.;u=0.;on=True
    for t in range(max(a-1,0),n):
        q=m0*(m0/2-z[t]) if False else (m0/2-z[t])*m0
        if on:
            s=max(0.,s+q)
            if s>b: on=False;u=0.
        elif back:
            u=max(0.,u-q)
            if u>b: on=True;s=0.
        w[t]=1. if on else 0.
    return w
def cusum(x,b=2.,back=True,S0=None,**k):   # log-likelihood of dead (0) against alive (half the past average, or S0)
    a=x['adm'];A=x['A'];m0=(S0/np.sqrt(A)) if S0 else max(x['z'][:max(a-1,1)].mean()*.5,.25/np.sqrt(A));return shift2(_cus(x['z'],a,m0,b,back),1.)
@njit(cache=True)
def _bay(z,p,q,A):
    n=len(z);r=np.zeros(n);mu=0.;P=p*p;Q=q*q/A
    for t in range(n): P+=Q;K=P/(P+1);mu+=K*(z[t]-mu);P*=1-K;r[t]=mu/np.sqrt(P)
    return r
def bayes(x,bel=.95,p=.1,q=.1,**k):
    from scipy.stats import norm
    return shift2((_bay(x['z'],p,q,x['A'])>norm.ppf(bel)).astype(float))
# ---------- change-point filter on a grid (exact Bayesian online change-point detection with a discrete prior)
@njit(cache=True)
def _filt(z,g,pri,pri2,lam):   # lam per day (array); prior after a redraw pri (before `known` change) ; returns post mean, P(S<=.125), loglik per day
    n=len(z);k=len(g);p=pri.copy();m=np.zeros(n);d=np.zeros(n);ll=np.zeros(n);q=np.zeros(k)
    for t in range(n):
        v=min(4.,max(-4.,z[t]));tot=0.
        for i in range(k): q[i]=((1-lam[t])*p[i]+lam[t]*pri2[i])*np.exp(-.5*(v-g[i])**2);tot+=q[i]
        ll[t]=np.log(tot);a=0.;b=0.
        for i in range(k):
            p[i]=q[i]/tot;a+=p[i]*g[i]
            if g[i]<=0.: b+=p[i]
        m[t]=a;d[t]=b
    return m,d,ll
def prior(th):   # th = (log yearly death rate, logit share dead, mean alive, log sd alive, mean dead)
    p0=1/(1+np.exp(-th[1]));s=np.exp(th[3]);a=np.exp(-.5*((G-th[2])/s)**2);b=np.exp(-.5*((G-th[4])/.35)**2);return (1-p0)*a/a.sum()+p0*b/b.sum()
def filt(x,th,lamk=None,pri2=None):
    A=x['A'];lam=np.full(len(x['z']),1-np.exp(-np.exp(th[0])/A));p=prior(th)
    if lamk is not None: lam=np.minimum(lam*lamk,.2)
    m,d,l=_filt(x['z'],G/np.sqrt(A),p,p if pri2 is None else pri2,lam);return m*np.sqrt(A),d,l     # posterior mean as a yearly Sharpe
@njit(cache=True)
def _llb(zs,g,p0,lam):     # likelihood on 21-day blocks: sum of clipped z is enough for a constant mean
    p=p0.copy();q=np.zeros(len(g));L=0.
    for t in range(len(zs)):
        tot=0.
        for i in range(len(g)): q[i]=((1-lam)*p[i]+lam*p0[i])*np.exp(g[i]*zs[t]-.5*21*g[i]**2);tot+=q[i]
        L+=np.log(tot)
        for i in range(len(g)): p[i]=q[i]/tot
    return L
def fit(L,x0=(-2.3,0.,.8,-.7,-.2)):
    B=[(np.clip(x['z'][:len(x['z'])//21*21],-4,4).reshape(-1,21).sum(1),x['A']) for x in L]
    def f(th):
        if not(-6<th[0]<2 and -5<th[1]<5 and -1<th[2]<4 and -2.5<th[3]<1.2 and -2<th[4]<.3): return 1e9
        p=prior(th);return -sum(_llb(b,G/np.sqrt(A),p,1-np.exp(-np.exp(th[0])*21/A)) for b,A in B)/len(B)+.02*((np.array(th)-np.array(x0))**2).sum()
    return minimize(f,x0,method='Nelder-Mead',options=dict(xatol=.02,fatol=.0005,maxiter=600)).x
@njit(cache=True)
def _hyst(e,lo,hi):
    n=len(e);w=np.zeros(n);on=True
    for t in range(n):
        if on and e[t]<lo[t]: on=False
        elif not on and e[t]>hi[t]: on=True
        w[t]=1. if on else 0.
    return w
def band(x,e,h=0.): c=2*x['kz']/np.sqrt(x['A'])   ;return shift2(_hyst(e,h-c/2,h+c/2),1.)     # opening and closing cost, spread over a year, in Sharpe units
def meta(x,th=None,h=0.,**k): return band(x,filt(x,th)[0],h)
GEN=(-2.3,0.,.8,-.7,-.2)   # generic prior: one redraw in ten years, half dead
def bocpd(x,h=0.,**k): return band(x,filt(x,GEN)[0],h)
@njit(cache=True)
def _fs(z,eta,al):   # two experts: hold earns z, cash earns 0
    n=len(z);w=np.zeros(n);p=.5
    for t in range(n):
        v=min(4.,max(-4.,z[t]));a=p*np.exp(eta*v-.5*eta*eta*0);p=a/(a+1-p);p=(1-al)*p+al*(1-p);w[t]=p
    return w
def fixshare(x,eta=.05,al=.3,**k): return shift2(_fs(x['z'],eta,al/x['A']),.5)
# ---------- score
def series(x,w):
    """monthly points (percent at a 10% swing) from admission on, after switching"""
    a=x['adm'];s=10/np.sqrt(x['A']);y=s*(w*x['z']-np.abs(np.diff(w,prepend=w[:1]))*x['kz']);y[a]-=0;return pd.Series(y[a:],x['day'][a:]).resample('MS').sum()
def panel(L,W): return pd.DataFrame({x['name']:series(x,w) for x,w in zip(L,W)})
def pool(P,fam):
    f=pd.Series(fam);return pd.DataFrame({k:P[f.index[f==k]].mean(axis=1) for k in f.unique()})
def book(P,fam): return pool(P,fam).mean(axis=1).dropna()
def boot(d,B=2000,L=12,seed=1):
    v=d.values;n=len(v);R=np.random.default_rng(seed);k=int(np.ceil(n/L));i=(R.integers(0,n,(B,k))[:,:,None]+np.arange(L))%n;m=v[i.reshape(B,-1)[:,:n]].mean(1)*12;return dict(pts=round(float(v.mean()*12),2),se=round(float(m.std()),2),p=round(float((m-v.mean()*12>=v.mean()*12).mean()),4))
def load(w): return [x for x in pickle.load(open(RUN+w+'.pkl','rb')) if x['adm']>=0]
# ---------- cycle 2: slow deaths, evidence discounted for serial links, family, cause, probe, sharing
@njit(cache=True)
def _filt2(z,g,pri,lam,te,pri2,ev):
    """te = weight of the evidence per day (1/variance ratio); ev[t]>0: known event that day, chance ev[t] of a redraw from pri2; after it pri2 stays the prior"""
    n=len(z);k=len(g);p=pri.copy();P0=pri.copy();m=np.zeros(n);d=np.zeros(n);q=np.zeros(k)
    for t in range(n):
        if ev[t]>0:
            P0=pri2.copy()
            for i in range(k): p[i]=(1-ev[t])*p[i]+ev[t]*P0[i]
        v=min(4.,max(-4.,z[t]));tot=0.
        for i in range(k): q[i]=((1-lam)*p[i]+lam*P0[i])*np.exp(-.5*te[t]*(v-g[i])**2);tot+=q[i]
        a=0.;b=0.
        for i in range(k):
            p[i]=q[i]/tot;a+=p[i]*g[i]
            if g[i]<=0.: b+=p[i]
        m[t]=a;d[t]=b
    return m,d
def vratio(x,L=63):
    """past variance of quarterly sums over 63 times daily variance, known at t; held between 1 and 4"""
    c=np.r_[0,np.cumsum(np.clip(x['z'],-4,4))];n=len(x['z']);s=np.full(n,np.nan);s[L-1:]=c[L:]-c[:-L];d=pd.Series(s);z=pd.Series(np.clip(x['z'],-4,4));k=np.arange(1,n+1)
    v=(d.expanding(500).var()/(L*z.expanding(500).var()));return np.clip(v.fillna(1.5).values,1,4)
def post(x,rate=.1,p0=.5,ma=.8,sa=.5,md=-.2,te=None,pub=0.,drop=.5):
    A=x['A'];n=len(x['z']);p=prior((0,np.log(p0/(1-p0)),ma,np.log(sa),md));p1=1-.5*(1-p0) if pub else p0;p2=prior((0,np.log(p1/(1-p1)),ma*drop,np.log(sa),md)) if pub else p
    ev=np.zeros(n)
    if pub and 'published' in x['known']:
        i=int((x['day'].year<=x['known']['published']).sum())
        if 0<i<n: ev[i]=pub
    m,d=_filt2(x['z'],G/np.sqrt(A),p,1-np.exp(-rate/A),np.ones(n) if te is None else te,p2,ev);return m*np.sqrt(A),d
def brothers(L,E):
    """posterior mean of the average of the other admitted incomes of the family, in units of one member; NaN when none"""
    out=[]
    fams={}
    for x in L: fams.setdefault(x['fam'],[]).append(x)
    Z={f:pd.DataFrame({x['name']:pd.Series(np.clip(x['z'],-4,4)[x['adm']:],x['day'][x['adm']:]) for x in v}) for f,v in fams.items()}
    for x in L:
        z=Z[x['fam']].drop(columns=x['name']);m=z.mean(axis=1).dropna();r=np.full(len(x['z']),np.nan)
        if len(m)>300:
            s=m.rolling(250,min_periods=100).std().shift(1);q=(m/s).dropna();y=dict(z=q.values,A=x['A'],known={},day=q.index);e=E(y);r=pd.Series(e*s[q.index].values,q.index).reindex(x['day'],method='ffill',limit=10).values
        out.append(r)
    return out
def mixb(e,f,beta): return np.where(np.isnan(f),e,(1-beta)*e+beta*np.nan_to_num(f))
# ---------- cycle 3: sharing and after-the-fact labels
def share(L,E,cap=3.,k=21,floor=0.,across=False):
    """E = list of decision-time beliefs (already 2 days old). Money goes in proportion to positive belief, renewed every k days, family total unchanged unless all are negative or a cap binds. across=True: families share too."""
    e=pd.DataFrame({x['name']:pd.Series(np.maximum(q,0)[x['adm']:],x['day'][x['adm']:]) for x,q in zip(L,E)});fam=pd.Series({x['name']:x['fam'] for x in L});M={f:e[fam.index[fam==f]].mean(axis=1) for f in fam.unique()};W=[]
    if across: FM=pd.DataFrame({f:m.resample('MS').last() for f,m in M.items()}).ffill(limit=2).shift(1);FW=FM.div(FM.mean(axis=1),axis=0).clip(upper=cap)
    for x in L:
        m=M[x['fam']].reindex(x['day']).values;w=np.nan_to_num(np.minimum(e[x['name']].reindex(x['day']).values/np.maximum(m,1e-9),cap))
        if across: w=w*FW[x['fam']].reindex(x['day'],method='ffill').fillna(1).values
        a=x['adm'];i=np.arange(len(w));j=np.where(i>=a,a+(i-a)//k*k,i);w=w[np.minimum(j,len(w)-1)];W.append(np.maximum(w,floor))
    return W
def srmean(x,L=None):    # yearly Sharpe of the last L years (all years if None), known two days later
    z=x['z'];c=np.r_[0,np.cumsum(z)];n=np.arange(1,len(z)+1)
    if L is None: m=c[1:]/n
    else: k=int(L*x['A']);m=np.where(n>=k,(c[1:]-c[np.maximum(n-k,0)])/np.minimum(n,k),c[1:]/n)
    return shift2(m*np.sqrt(x['A']),.5)
def label(x,trim=.1,crit=8.85):
    """after the fact, whole record from the start: one break down in the mean, Newey-like variance; dead when the later part earns under .1 Sharpe and the break is clear (sup-F 5%)"""
    z=np.clip(x['z'],-4,4);n=len(z);c=np.cumsum(z);T=c[-1];i=np.arange(int(trim*n),int((1-trim)*n));vr=vratio(x)[-1];d=c[i]/i-(T-c[i])/(n-i);F=np.where(d>0,d*d*i*(n-i)/n/(z.var()*vr),0);j=int(F.argmax());tau=int(i[j]);after=(T-c[tau])/(n-tau)*np.sqrt(x['A']);live=z[x['adm']:].mean()*np.sqrt(x['A'])
    kind='dead' if F[j]>crit and after<.1 else ('living' if live>=.3 else 'unclear');return dict(kind=kind,tau=max(tau,x['adm']),after=float(after),before=float(c[tau]/tau*np.sqrt(x['A'])),live=float(live),F=float(F[j]))
def deaths(L,W,full=False):
    """share of a living income's money kept; share of a dead income's loss still carried; months from death to the first stop"""
    K=[];Lo=[];Dl=[];stp=[]
    for x,w in zip(L,W):
        l=x.setdefault('label',label(x));a=x['adm'];s=10/np.sqrt(x['A']);y=s*(w*x['z']-np.abs(np.diff(w,prepend=w[:1]))*x['kz']);h=s*x['z']
        if l['kind']=='living': K.append((y[a:].sum(),h[a:].sum(),(len(y)-a)/x['A'],np.minimum(w[a:],1).mean()))
        if l['kind']=='dead':
            t=l['tau'];Lo.append((y[t:].sum(),h[t:].sum(),(len(y)-t)/x['A'],np.minimum(w[t:],1).mean()));off=np.flatnonzero(w[t:]<.5);Dl.append(off[0]/x['A']*12 if len(off) else 12*(len(y)-t)/x['A'])
    K=np.array(K);Lo=np.array(Lo);Dl=np.array(Dl)
    return dict(living=len(K),kept=round(float(K[:,0].sum()/K[:,1].sum()),2),cost_on_living=round(float((K[:,0]-K[:,1]).sum()/K[:,2].sum()),2),dead=len(Lo),dead_rule=round(float(Lo[:,0].sum()/Lo[:,2].sum()),2),dead_hold=round(float(Lo[:,1].sum()/Lo[:,2].sum()),2),dead_on=round(float(np.average(Lo[:,3],weights=Lo[:,2])),2),delay_months_median=round(float(np.median(Dl)),0),delay_quartiles=[round(float(q),0) for q in np.quantile(Dl,[.25,.75])]) if len(Lo) and len(K) else {}
def report(k,L,W,hb,hf,fam,O,start=None):
    P=panel(L,W);b=book(P,fam);d=boot(b-hb);d2=boot((b-hb)['2003':]);on=np.mean([np.minimum(w[x['adm']:],1).mean() for x,w in zip(L,W)]);money=np.mean([w[x['adm']:].mean() for x,w in zip(L,W)]);c=b.cumsum();r=dict(itself=round(b.mean()*12,2),less_hold=d,since2003=d2,on=round(on,2),money=round(money,2),fall=round(float((c.cummax()-c).max()),1),sharpe=round(float(b.mean()/max(b.std(),1e-9)*12**.5),2),deaths=deaths(L,W),fam=((pool(P,fam)-hf).mean()*12).round(1).to_dict());O[k]=r;q=r['deaths']
    print(f"{k:40s} {d['pts']:5.2f} ({d['se']:.2f}) 2003- {d2['pts']:5.2f} ({d2['se']:.2f}) money {money:.2f} fall {r['fall']:4.1f} SR {r['sharpe']:.2f} | live kept {q.get('kept')} cost {q.get('cost_on_living')} | dead {q.get('dead_rule')} vs {q.get('dead_hold')} on {q.get('dead_on')} delay {q.get('delay_months_median')} {q.get('delay_quartiles')} |",' '.join(f'{v:4.1f}' for v in r['fam'].values()),flush=True);return b
