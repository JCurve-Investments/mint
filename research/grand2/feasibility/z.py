"""Round II, part Z. Made-up histories; no price after June 2025 is read."""
import json, numpy as np, pandas as pd
from scipy.optimize import brentq
from math import log, exp, sqrt
R=np.random.default_rng(20261224); RF=.026; D=252; out={}
def mdd(x):                       # x: paths x days of simple returns
    w=np.cumprod(1+x,1); w=np.concatenate([np.ones((len(w),1)),w],1)
    return (1-w/np.maximum.accumulate(w,1)).max(1), w[:,-1]
def shocks(kind,n,T):
    z=R.standard_normal((n,T))
    if kind.startswith('ar'):
        r=float(kind[2:]); y=z.copy()
        for t in range(1,T): y[:,t]=r*y[:,t-1]+sqrt(1-r*r)*z[:,t]
        return y/sqrt((1+r)/(1-r))          # same yearly swing
    if kind=='volcluster':
        h=np.zeros((n,T)); e=R.standard_normal((n,T))*.2
        for t in range(1,T): h[:,t]=.98*h[:,t-1]+e[:,t]
        y=z*np.exp(h/2); return y/y.std()
    if kind=='bigwins':                     # rare wins, skew about +
        j=(R.random((n,T))<.01).astype(float); y=(j-.01)/sqrt(.01*.99); return (.4*z+sqrt(1-.16)*y)
    if kind=='biglosses':
        j=(R.random((n,T))<.01).astype(float); y=-(j-.01)/sqrt(.01*.99); return (.4*z+sqrt(1-.16)*y)
    return z
def need(g,d,yrs,q,kind='normal',peryear=False,n=3000):
    T=int(D*yrs); s=shocks(kind,n,T); mu=log(1+g)/D
    def f(S):
        v=(log(1+g)-log(1+RF))/S/sqrt(D); x=mu+.5*v*v+v*s   # Sharpe as usual: daily average above cash, yearly
        if peryear:
            m=np.max([mdd(x[:,i:i+D])[0] for i in range(0,T-D//2,D)],0)
        else: m,_=mdd(x)
        return np.quantile(m,q)-d
    try: return round(brentq(f,.3,60,xtol=.03),2)
    except ValueError: return None
tab=[]
for g,d in [(.30,.01),(.30,.03),(.30,.05),(.25,.05),(.25,.10),(.20,.05),(.10,.01),(.05,.01)]:
    r=dict(goal=f"{g:.0%}/{d:.0%}")
    for y in (1,5.5,10):
        for q in (.5,.9): r[f"{y}y p{int(q*100)}"]=need(g,d,y,q)
    tab.append(r)
out['need']=tab
k={}
for kind in ['normal','ar0.1','ar-0.1','ar-0.2','volcluster','bigwins','biglosses']:
    k[kind]={"30/1":need(.3,.01,5.5,.5,kind),"30/5":need(.3,.05,5.5,.5,kind)}
k['fall counted per calendar year']={"30/1":need(.3,.01,5.5,.5,peryear=True),"30/5":need(.3,.05,5.5,.5,peryear=True)}
out['shapes']=k
# 4. fair game bound, one attempt
out['fair']={"30% before -1%, smooth":exp(-log(1.3)/-log(.99)),"30% before -1%, one jump":.01/.31,
             "each year for 5 years, jumps":(.01/.31)**5}
# 3. ratchet: budget = 1% below peak + interest; each bet stakes fraction f of the room, pays b:1 with chance p
def ratchet(p,b,f,per,n=4000,yrs=5):
    w=np.ones(n);pk=np.ones(n);m=np.zeros(n)
    for t in range(int(per*yrs)):
        w*=1+RF/per; pk=np.maximum(pk,w)
        room=np.maximum(w-.99*pk*1.0,0); st=f*room
        win=R.random(n)<p; w=w-st+st*(b+1)*win if False else w+np.where(win,b*st,-st)
        pk=np.maximum(pk,w); m=np.maximum(m,1-w/pk)
    return float(np.median(w)**(1/yrs)-1),float(np.quantile(m,.99))
rr=[]
for per in (12,52,250,1000):
    for b in (1,3,10,30):
        def med(e,f): return ratchet((1+e)/(b+1),b,f,per,1500)[0]
        best=None
        for e in (0,.05,.1,.2,.4,.8,1.6,3):
            if (1+e)/(b+1)>=.98: break
            m=max(med(e,f) for f in (.05,.1,.2,.4,.7,1.))
            if m>=.30: best=e;break
            last=m
        rr.append(dict(bets=per,payoff=b,edge_per_unit_staked_for_30=best,best_return_seen=round(m if best is not None else last,3)))
out['ratchet_1pct']=rr
# option budget: T-bills + calls: return with fair and with +20%, +50% option edge if whole budget (1% + interest) is spent evenly
out['option_budget']={f"options return {x:+.0%} on money spent":round(RF+(.01+RF)*x,4) for x in (-.2,0,.2,.5,1,5,7.6)}
# 5. breadth
br=[]
for S in (2,3,4.5,8):
    for n in (50,250,1000,5000,20000,100000):
        e=S/sqrt(n); br.append(dict(sharpe=S,bets=n,edge_in_sd=round(e,4),win_share_even_odds=round(.5+e/2,4) if e<1 else None))
out['breadth']=br
out['streams']=[dict(link=r,ceiling_for_stream_sharpe_1=round(1/sqrt(r),1) if r else None,
   streams_for_8={f"s={s}":(round((1-r)*64/(s*s-r*64),0) if s*s>r*64 else 'impossible') for s in (.5,1,1.5,2)},
   streams_for_3={f"s={s}":(round((1-r)*9/(s*s-r*9),0) if s*s>r*9 else 'impossible') for s in (.3,.5,1,1.5)}) for r in (0,.02,.05,.1,.2)]
# 6. feedback control on MINT blocks
x=pd.read_csv('/home/user/w/run/review2/first.csv',index_col=0,parse_dates=True)['mint'].dropna().values
rf=RF/365; B=91; n=3000; T=int(365*5.5); nb=T//B+1
ix=(R.integers(0,len(x),(n,nb))[:,:,None]+np.arange(B)).reshape(n,-1)[:,:T]%len(x); P=x[ix]-rf
ctl={}
def run(fn):
    w=np.ones(n);pk=np.ones(n);m=np.zeros(n);sz=np.zeros(n)
    for t in range(T):
        s=fn(1-w/pk); sz+=s; w*=1+rf+s*P[:,t]; pk=np.maximum(pk,w); m=np.maximum(m,1-w/pk)
    a=w**(1/5.5)-1
    return dict(ret_mid=round(float(np.median(a)),4),ret_mean=round(float(a.mean()),4),fall_mid=round(float(np.median(m)),4),fall_90=round(float(np.quantile(m,.9)),4),size=round(float((sz/T).mean()),3))
for L in (.01,.03,.05,.10):
    c={}
    for K in (2,4,8):
        c[f"size = {K/(L):.0f} x room, cap 1, limit {L:.0%}"]=run(lambda dd,K=K,L=L:np.clip(K*(L-dd)/L/ (K if K<1 else 1)*L/.126,0,1))
    # constant size with same median 90% fall
    ref=min(c.values(),key=lambda v:-v['ret_mid'])
    f=brentq(lambda s:run(lambda dd:s)['fall_90']-ref['fall_90'],.005,1.5,xtol=.01) if run(lambda dd:1.5)['fall_90']>ref['fall_90'] else 1.5
    c[f'constant {f:.2f} with the same 90% fall']=run(lambda dd:f); ctl[f"{L:.0%}"]=c
out['control']=ctl
json.dump(out,open('feasibility/out/z.json','w'),indent=1); print(json.dumps(out,indent=0)[:9000])
