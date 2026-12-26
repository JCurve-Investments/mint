"""Lock-out in made-up worlds: 80 worlds of 40 years, daily, one book. Volatility: log AR(1), middle 60% a year, spread .45, half-life 60 days (Bitcoin's 20-day swing since 2015: middle and spread printed)."""
from l1_lock import *
v=evol(btc6().values[:-1:4])[200:]*365**.5; print('Bitcoin measured volatility: middle %.2f, spread of log %.2f, share at 100%% or more %.3f'%(np.median(v),np.log(v).std(),(v>=1).mean()))
def world(rng,kind,n=14600):
    a=.5**(1/60); lv=np.empty(n); lv[0]=0; z=rng.standard_normal(n); s=.45*(1-a*a)**.5
    b=.5**(1/40); d=np.empty(n); d[0]=0; y=rng.standard_normal(n); u=2.*(1-b*b)**.5
    for i in range(1,n): lv[i]=a*lv[i-1]+s*z[i]; d[i]=b*d[i-1]+u*y[i]
    vol=.6*np.exp(lv); sh=(0. if kind=='no trend' else .5)+(0 if kind=='no trend' else 1)*d
    st=vol>=1.
    if kind=='bad storms': sh=np.where(st,-1.5,sh)
    if kind=='good storms': sh=np.where(st,sh+1.5,sh)
    e=rng.standard_t(4,n)/2**.5; r=np.clip(sh/365*vol+e*vol/365**.5,-.6,1.); return np.cumprod(1+r)
@njit
def _w(lv,d,z,y,a,s,b,u):
    for i in range(1,len(z)): lv[i]=a*lv[i-1]+s*z[i]; d[i]=b*d[i-1]+u*y[i]
O=[]
for kind in('no trend','wandering drift','bad storms','good storms'):
    for ma in(False,True):
        Q={k:[] for k in VAR}; rng=np.random.default_rng(77)
        for w in range(80):
            p=world(rng,kind); X={k:one(p,ma,**kw) for k,kw in VAR.items()}; b=X['R0']['x'][400:]
            for k,o in X.items():
                x=o['x'][400:]; f=lambda q:np.mean([fall(z) for z in np.array_split(q/q.std()*.10/365**.5,3)]); Q[k].append(((x.mean()/x.std()-b.mean()/b.std())*365**.5,f(x)-f(b),100*o['lock'],x.mean()/x.std()*365**.5,x.std()/b.std()))
        for k,q in Q.items(): q=np.array(q); O.append(dict(world=kind,version='200-day' if ma else 'MINT',rule=k,sharpe=q[:,3].mean(),gain=q[:,0].mean(),se=q[:,0].std()/80**.5,fall_change=q[:,1].mean(),fall_se=q[:,1].std()/80**.5,locked=q[:,2].mean(),swing=q[:,4].mean()))
O=pd.DataFrame(O).round(3); O.to_csv(OUT+'lock_worlds.csv',index=False); print(O.to_string())
