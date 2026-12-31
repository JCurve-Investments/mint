"""Division 4: size fixed at the start of a year from the plan's uncertainty, against constant size, at the same planned return. T-bill rate varies: drawn once a year as a slow walk (4% start, step 1 point, 0 to 8) so that the rule has something to use."""
from sim import *
from scipy.stats import norm
N=6000; X=load(); W=World(X,N=N); c=W.c; r=np.random.default_rng(5); Tn=10
tb=np.zeros((N,Tn)); tb[:,0]=.04
for y in range(1,Tn): tb[:,y]=np.clip(tb[:,y-1]+.01*r.standard_normal(N),0,.08)
m=.5*(W.level('btc')+W.level('gold')); d=.5*(W.shape('btc')+W.shape('gold')); idle=.5*(X.idle_btc+X.idle_gold).values
g=d[W.idx].astype(np.float32)+(m/365).astype(np.float32)[:,None]; ig=idle.mean()       # engine without interest
Td=np.repeat(tb,365,1).astype(np.float32)/365
# known swing at each day: 60 earlier days, year-scaled by 1.3 (years swing more than days, d1.py)
v=np.zeros_like(g); cs=np.cumsum(g.astype(np.float64)**2,1); v[:,60:]=np.sqrt((cs[:,60:]-cs[:,:-60])/60*365); v[:,:60]=.127; v=np.clip(1.3*v,.05,.6)
mu=.5*(c['mb']+c['mg']); dv=.5*np.hypot(c['eb'],c['eg'])
def acct(S): return S*(g+ig*Td)+(1-S)*Td                                                # S: size each day
def budget(t,p=.15):
    """largest size with plan chance of a losing year <= p, from rate and swing on day t"""
    T=Td[:,t]*365; z=-norm.ppf(p); best=np.zeros(N)
    for s in np.linspace(.02,1.5,75):
        gr=T+s*(mu-(1-ig)*T)-(s*v[:,t])**2/2; ok=gr>=z*s*np.hypot(v[:,t],dv); best=np.where(ok,s,best)
    return best
def hold(times,parts=1):
    S=np.zeros((N,3650),np.float32)
    for k in times: S[:,k:]=budget(k)[:,None]
    return S
Y1=hold(range(0,3650,365)); M1=hold(range(0,3650,30))
S1=np.mean([hold([0]+list(range(30*j,3650,365))) for j in range(12)],0)
ramp=np.tile(np.repeat((np.arange(12)+1)/6.5,31)[:365],10)[None,:].astype(np.float32)
def rows():
    yield 'constant',lambda k:np.full((1,1),k,np.float32),None
    yield 'Y1 yearly budget',lambda k:np.minimum(k*Y1,1.5),None
    yield 'Y1 rate only (swing fixed)',lambda k:np.minimum(k*YR1,1.5),None
    yield 'M1 monthly budget',lambda k:np.minimum(k*M1,1.5),None
    yield 'S1 twelve parts',lambda k:np.minimum(k*S1,1.5),None
    yield 'R1 ramp in the year',lambda k:k*ramp,None
v0=v.copy(); v[:]=.165; YR1=hold(range(0,3650,365)); v[:]=v0
def close_year(k,gain):
    a=acct(np.float32(k)); o=a.copy()
    for y in range(10):
        s=slice(365*y,365*y+365); w=np.cumprod(1+a[:,s],1); hit=np.cumsum(w>1+gain,1)>0; hit=np.c_[np.zeros(N,bool),hit[:,:-1]]; o[:,s]=np.where(hit,Td[:,s],a[:,s])
    return o
target=None; R=[]
def solve(f):
    lo,hi=.05,3.
    for _ in range(9):
        k=(lo+hi)/2; q=np.median(np.prod(1+f(k),1,dtype=np.float64)**.1-1); lo,hi=(k,hi) if q<target else (lo,k)
    return (lo+hi)/2
target=np.median(np.prod(1+acct(np.float32(.52)),1,dtype=np.float64)**.1-1)
base=None
for n,f,_ in rows():
    k=solve(lambda k:acct(f(k))); s=stats(acct(f(k))); L=(s['y']<0).mean(1); base=L if base is None else base; R.append(dict(form=n,k=round(k,2),size=np.mean(f(k)),**show(s),chg=100*(L-base).mean(),err=100*(L-base).std()/N**.5)); print(R[-1]['form'],flush=True)
for q in(.05,.10,.20):          # return is not monotonic in size here, so scan
    for k in(.52,.7,.85,1.,1.3,1.6,2.):
        s=stats(close_year(k,q)); L=(s['y']<0).mean(1); R.append(dict(form=f'K1 close year at +{100*q:.0f}%',k=k,size=k,**show(s),chg=100*(L-base).mean(),err=100*(L-base).std()/N**.5,worst=100*s['y'].min()))
D=pd.DataFrame(R).round(2);D.to_csv('out_tail.csv',index=False);print(D.to_string())
