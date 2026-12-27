"""Where the 33% goes, own book; on the academy's 80 histories (prices only) and on my regular, irregular and leg-less markets."""
import sys; sys.path.insert(0,'/home/user/mint/research/playground'); sys.path.insert(0,'/home/user/mint/research/playground/review_b')
from rules import *; import worlds2; from itertools import permutations
from v import *; from clock import market,run,rep,WU as WU_,N,TB
def one_trades(ps):
    T=[]; on=off=0.; tot=[]
    for p in ps:
        for j in range(4):
            q=p[j::4]; H,V=book(q,30,False,False,.15,True,True); l=np.diff(np.log(q)); r=np.diff(q)/q[:-1]; s=np.r_[np.zeros(30,bool),q[30:]>q[:-30]][:-1]; a=WU_; on+=l[a:][s[a:]].sum(); off+=l[a:][~s[a:]].sum(); h=H[:-1]; d=np.diff(np.r_[0,(h>0).astype(int),0])
            for u,w in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)):
                if u<a: continue
                pl=np.cumsum(50*h[u:w]*r[u:w]); c=50*np.abs(np.diff(np.r_[0,h[u:w],0]))@(.0008+.02*V[u:w+1]) if w<len(V) else 0; T.append((pl[-1],max(pl.max(),0),c,q[u:w+1].max()/q[u]-1,w-u))
    Y=len(ps)*4*N/365; T=np.array(T); g,b,c,up,dy=T.T; lo=up<.01; mid=(~lo)&(g<=0); win=g>0
    return dict(trades=round(len(T)/Y,1),gross=g.sum()/Y,never_up_1pct=g[lo].sum()/Y,rose_then_lost=g[mid].sum()/Y,winners=g[win].sum()/Y,best_open=b.sum()/Y,given_back_by_winners=(b-g)[win].sum()/Y,given_back_all=(b-g).sum()/Y,cost=c.sum()/Y,on=100*on/Y,off=100*off/Y,share_never=100*lo.mean())
ac=[worlds2.make('false_breakouts',g,h)[0].p[::6] for g in(1,2) for h in range(40)]
mk=lambda k,**z:[market(np.random.default_rng([77,h,18]),18,13,k,**z) for h in range(60)]
def rw():
    o=[]
    for h in range(60): g=np.random.default_rng([78,h]); X=g.standard_t(4,(420+1092)*4)*.5**.5*.033/2; X[1680:]-=X[1680:].mean(); o.append(20000*np.exp(np.r_[0,np.cumsum(X)]))
    return o
S={'academy':ac,'my regular':mk('regular'),'my irregular':mk('irregular'),'no legs at all':rw()}
print(pd.DataFrame({k:one_trades(p) for k,p in S.items()}).round(1).to_string())
sw={'brake':dict(brake=9.),'200-day':dict(usema=False),'size':dict(usesize=False)}
for k,p in S.items():
    val={}
    def f(on):
        on=frozenset(on)
        if on not in val: val[on]=cagr(run(p,**{a:b for n,d in sw.items() if n not in on for a,b in d.items()})).mean()
        return val[on]
    sh={n:np.mean([f(o[:o.index(n)+1])-f(o[:o.index(n)]) for o in permutations(sw)]) for n in sw}
    print(k,'base',rep(run(p)),'| no costs',rep(run(p,cost=0.)),'| no funding',rep(run(p,fund=0.)),'| none',round(f([]),1),'Shapley',{a:round(b,1) for a,b in sh.items()},'one at a time',{n:rep(run(p,**d)) for n,d in sw.items()},'| F1',rep(run(p,f1=True)),flush=True)
    b=run(p); F=np.full_like(b,TB); x=run(p,f1=True); s=(x-F).std()/(b-F).std(); y=TB+s*(b-TB); d=cagr(x)-cagr(y); qq=np.linspace(.3,1,71); fx=np.median(fall(x)); q=qq[np.argmin([abs(np.median(fall(TB+a*(b-TB)))-fx) for a in qq])]
    print(f'   F1 ratio of swing {s:.2f}; gain over smaller MINT same swing {d.mean():.2f} ({d.std()/len(d)**.5:.2f}), same fall (size {q:.2f}) {(cagr(x)-cagr(TB+q*(b-TB))).mean():.2f}; per year')
