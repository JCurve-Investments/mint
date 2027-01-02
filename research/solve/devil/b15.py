"""Reward needed: steady random walk, daily steps, 10 years. excess return a year mu (log-growth target), typical (median) worst fall"""
import numpy as np; rng=np.random.default_rng(4); N=3000; T=2520
Z=rng.standard_normal((N,T)).astype(np.float32); Z-=0
def fall(S,sig,tb=.04):
    w=np.cumsum((tb+S*sig-sig**2/2)/252+sig/252**.5*Z,1); return 1-np.exp(np.median((w-np.maximum(np.maximum.accumulate(w,1),0)).min(1)))
def need(ret,dd):
    g=np.log1p(ret); best=None
    lo,hi=.05,40.                       # for each S the swing that gives growth g
    f=lambda S:(lambda s:fall(S,s))(S-np.sqrt(max(S*S-2*(g-.04),0))) if S*S>2*(g-.04) else 1.
    lo=np.sqrt(2*(g-.04))*1.001
    for _ in range(30):
        m=(lo+hi)/2; lo,hi=(lo,m) if f(m)<dd else(m,hi)
    S=hi; return S,S-np.sqrt(S*S-2*(g-.04))
for r,d in((.30,.01),(.30,.10),(.14,.05),(.08,.05),(.05,.01),(.14,.10)):
    S,s=need(r,d); print(f'{r:.0%} with {d:.0%}: reward {S:.2f}, swing {s*100:.1f}%',end=' | ')
    for a in(.3,.5,.85): print(f'of reward {a}: {(S/a)**2:.0f} unlinked, or link under {(a/S)**2:.4f}',end='; ')
    sm=np.sqrt(max(S*S-.85**2,0)); print('beside MINT at .85 one unlinked income of %.2f'%sm)
print('best return at a given fall for reward:')
for S in(.85,1.,1.5,2.,3.):
    o=[]
    for d in(.01,.05,.10):
        lo,hi=.0005,S
        for _ in range(25): m=(lo+hi)/2; lo,hi=(m,hi) if fall(S,m)<d else(lo,m)
        o.append(round(100*(np.exp(.04+S*lo-lo*lo/2)-1),1))
    print(S,dict(zip(('1%','5%','10%'),o)))
