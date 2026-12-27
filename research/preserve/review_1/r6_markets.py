"""Own markets in which only the pay of strong against weak 30-day rises differs. Next day's mean move = swing x m(z), z the 30-day strength as the rule sees it. Bitcoin half alone (50% of the account x holding), T-bills 0, costs as in the study. Rival: the same book made smaller, same typical fall."""
from own import *; sys.path.insert(0,'/home/user/mint/research/preserve')
from table2 import at
LINK={'absent':(.11,.11,.11),'real size':(.045,.125,.17),'half real':(.08,.115,.14),'reversed':(.17,.12,.075),'absent, weak trend':(.05,.05,.05),'strong only':(0.,.05,.20)}
@njit(cache=False)
def path(z0,vz,n,m,a,b,lev):
    """prices with a swing that wanders (b) and mean m by strength; day swing ema as in the rule"""
    p=np.ones(n+1); lv=0.; v=.036**2; L=.5**(1/20)
    for i in range(n):
        if i>=30: z=(p[i]/p[i-30]-1)/(v**.5*30**.5); mu=0. if z<=0 else m[0] if z<=.5 else m[1] if z<=1 else m[2]
        else: mu=0.
        s=.034*np.exp(lv); r=s*(mu+z0[i]); r=min(max(r,-.45),.35); p[i+1]=p[i]*(1+r); lv=b*lv+(1-b*b)**.5*a*vz[i]-lev*.05*z0[i]*(1. if lev>0 else 0.); v=L*v+(1-L)*r*r
    return p
def book(p,name,ev):
    v=eng.evol(p); mode,t=MODE[name]; w=hold(p,roll(p,200),v,mode,t,1.,ev,np.ones(len(p),np.bool_)); return w,v
def run_(mk,link,N,ev,seed):
    K=(1.,.9,.8,.65,.5); D={k:[] for k in list(K)+['A2','A3','A4','F1']}
    for h in range(N):
        g=np.random.default_rng([seed,h]); n=1400
        if mk=='smooth swing': z=g.standard_t(5,n)*(3/5)**.5; p=path(z,g.standard_normal(n),n,np.array(LINK[link]),.35,.985,0.)
        else: z=np.where(g.random(n)<.05,2.8,.72)*g.standard_normal(n); z/=(.05*2.8**2+.95*.72**2)**.5; p=path(z,g.standard_normal(n),n,np.array(LINK[link]),.55,.90,1.)
        mv=p[1:]/p[:-1]-1
        for k in D:
            w,v=book(p,'base' if not isinstance(k,str) else k,ev); q=1. if isinstance(k,str) else k; r=.5*q*(w[:-1]*mv-np.abs(np.diff(np.r_[0,w[:-1]]))*(.0008+.02*np.nan_to_num(v[:-1],nan=.04))-w[:-1]*.0025/365); r=r[308:]; D[k].append((cagr(r),fall(r),r.std()))
    D={k:np.array(x,float) for k,x in D.items()}; o={}
    for k in('A2','A3','A4','F1'):
        def f(i): return D[k][i,0].mean()-at(np.median(D[k][i,1]),[np.median(D[j][i,1]) for j in K],[D[j][i,0].mean() for j in K])
        a=np.arange(N); g=np.random.default_rng(1); o[k]=(f(a),np.std([f(g.integers(0,N,N)) for _ in range(150)]))
    return D[1.][:,0].mean(),np.median(D[1.][:,1]),o
if __name__=='__main__':
    for mk in('smooth swing','jumps'):
        for link in LINK:
            for ev in(True,False):
                r,f,o=run_(mk,link,500,ev,77); print(f'{mk:13s} {link:18s} entry orders {ev!s:5s} base {r:.1f}/{f:.1f}',' '.join(f'{k} {a:+.2f} ({e:.2f})' for k,(a,e) in o.items()),flush=True)
