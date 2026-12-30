"""Generated market combinations for one asset at a time. A recipe = one level for each dimension; recipes(asset) covers every pair of levels. make(asset,recipe,h,bank) -> World (spec.py) + 'phase': hidden state per day for the oracle."""
import numpy as np, zlib, real
from numba import njit
from spec import PPD,YR
DIMS=dict(direction=('rising','falling','sideways','mixed'),speed=('slow','medium','fast'),duration=('days','weeks','months','years'),swing=('calm','normal','wild'),pace=('steady','speeding up','slowing'),path=('smooth','irregular','oscillating','jumps'),quality=('genuine','weakening','false','reversing'),liquidity=('deep','thin','vanishing'),funding=('positive','neutral','negative','switching'),transition=('sudden','gradual','swing jumps','unordered'),shock=('none','one','cluster'),operation=('normal','delays','outage','failure'))
def dims(a): return {k:v for k,v in DIMS.items() if a=='btc' or k!='funding'}
def recipes(a,strength=2,seed=5,extra=0):
    """greedy covering design: every pair of levels occurs; extra random recipes on top"""
    D=dims(a); L=[len(v) for v in D.values()]; g=np.random.default_rng(seed); m=len(L); todo={(i,x,j,y) for i in range(m) for j in range(i+1,m) for x in range(L[i]) for y in range(L[j])}; R=[]
    while todo:
        best=None; b=-1
        for _ in range(60):
            r=[int(g.integers(l)) for l in L]; c=sum((i,r[i],j,r[j]) in todo for i in range(m) for j in range(i+1,m))
            if c>b: best,b=r,c
        if b==0: i,x,j,y=next(iter(todo)); best=[int(g.integers(l)) for l in L]; best[i]=x; best[j]=y
        R.append(tuple(best)); todo-={(i,best[i],j,best[j]) for i in range(m) for j in range(i+1,m)}
    for _ in range(extra): R.append(tuple(int(g.integers(l)) for l in L))
    return R
def coverage(a,R,t=3):
    from itertools import combinations
    L=[len(v) for v in dims(a).values()]; hit=tot=0
    for c in combinations(range(len(L)),t): tot+=int(np.prod([L[i] for i in c])); hit+=len({tuple(r[i] for i in c) for r in R})
    return hit/tot
_B={}
def bank(a):
    """real moves divided by their own running swing, for the block source"""
    if a not in _B:
        from spec import evol
        W=real.btc() if a=='btc' else real.gold(); k=PPD[a]; p=W['p']; r=np.diff(np.log(p)); d=evol(p[::k]); s=np.repeat(d,k)[:len(r)]/k**.5; z=r/np.fmax(s,1e-4); z=z[60*k:]; z-=z.mean(); low=np.minimum(np.log(W['lo'])[60*k:]/np.fmax(s,1e-4)[60*k:],0); low=np.maximum(low,-8); _B[a]=(z/z.std(),low/z.std())
    return _B[a]
ln=np.log
def logu(g,a,b): return float(np.exp(g.uniform(ln(a),ln(b))))
def make(a,r,h,bankno):
    D=dims(a); q=dict(zip(D,[D[k][i] for k,i in zip(D,r)])); g=np.random.default_rng([bankno,h,zlib.crc32(repr((a,r)).encode())]); k=PPD[a]; yr=YR[a]; ppm=yr/12
    warm=400 if a=='btc' else 300; days=int(3*yr)+(0 if a=='btc' else 0); T=warm+days; B=T*k; base=(.62 if a=='btc' else .155)*logu(g,.8,1.25)/yr**.5      # swing of a day
    # phases
    lo,hi=dict(days=(4,20),weeks=(12,60),months=(45,300),years=(250,900))[q['duration']]; f=1. if a=='btc' else .75; drift=np.zeros(T); lev=np.ones(T); ph=np.zeros(T,int); t=0; last=1; osc=np.zeros(T)
    ord_=[1.,1.]
    while t<T:
        inw=t<warm; n=int(max(3,logu(g,lo,hi)*f)); 
        if inw: n=int(logu(g,20,120)*f); n=min(n,warm-t) if warm-t>5 else n
        d=q['direction'] if not inw else 'mixed'; qu=q['quality'] if not inw else 'genuine'
        s=dict(rising=g.choice([1,1,1,0]),falling=g.choice([-1,-1,-1,0]),sideways=g.choice([0,0,0,1,-1]),mixed=g.choice([1,-1,0,1]))[d]
        if q['transition']=='unordered' and not inw: s=int(g.choice([1,-1,0]))
        sp=dict(slow=(.25,.7),medium=(.6,1.5),fast=(1.2,2.4))[q['speed'] if not inw else 'medium']; z=logu(g,*sp); size=z*base*n**.5 if n<=60*f else z*base*(60*f)**.5*(n/(60*f))**.65  # total move of the phase
        size=min(size,(1.6 if a=='btc' else .55)); e=min(t+n,T); m=e-t; u=(np.arange(m)+.5)/n; w=dict(steady=np.ones(m),**{'speeding up':2*u},slowing=2*(1-u))[q['pace'] if not inw else 'steady']; x=s*size/n*w; st=s
        if s!=0 and qu=='weakening': x=x*np.where(u<.4,1.6,np.maximum(1.6*(1-(u-.4)/.6),0))
        if s!=0 and qu=='false' and g.random()<.65: c=g.uniform(.1,.45); x=np.where(u<c,s*size*.45/(c*n),-s*size*.45*g.uniform(.8,1.3)/((1-c)*n)); st=2*s
        if s!=0 and qu=='reversing' and g.random()<.6: c=g.uniform(.5,.85); x=np.where(u<c,x*1.2,-s*size*g.uniform(.5,1.)/((1-c)*n))
        drift[t:e]=x; ph[t:e]=np.sign(np.round(x,12)).astype(int); 
        if q['transition']=='swing jumps' and not inw: lev[t:e]=logu(g,.5,2.)
        t=e
    if q['transition']=='gradual': 
        w=max(3,int(min(lo,30))); K=np.ones(w)/w; drift=np.convolve(drift,K)[:T]
    # swing path: clustering on several scales
    v=np.zeros(T)
    for hl,sd in((3,.22),(20,.25),(120,.2)):
        al=.5**(1/hl); e=g.standard_normal(T)*(1-al*al)**.5; y=np.zeros(T); c=g.standard_normal()
        for i in range(T): c=al*c+e[i]; y[i]=c
        v+=sd*y
    sw=dict(calm=.5,normal=1.,wild=1.7)[q['swing']]; amp=np.r_[np.full(warm,(1+sw)/2),np.full(days,sw)]; vol=base*np.exp(v-.5*(.22**2+.25**2+.2**2))*lev*amp
    drift=drift*np.r_[np.ones(warm),np.full(days,sw**.7)]
    # noise
    if h%2==0:
        z,lw=bank(a); L=int(logu(g,4,40)*k); ix=((g.integers(0,len(z),B//L+1)[:,None]+np.arange(L))%len(z)).ravel()[:B]; e=z[ix]; low=lw[ix]
        if g.random()<.5 : e=np.where(np.repeat(g.random(B//L+1)<.5,L)[:B],-e,e); low=np.minimum(low,np.minimum(e,0))
    else:
        nu=g.uniform(3.2,7.); e=g.standard_t(nu,B)/(nu/(nu-2))**.5; e=np.clip(e,-12,12); low=np.minimum(e,0)-np.abs(g.standard_normal(B))*.55
    if q['path']=='smooth': e[1:]=.99*e[1:]+.12*e[:-1]
    bar=e*np.repeat(vol,k)/k**.5; lowb=low*np.repeat(vol,k)/k**.5
    if q['path']=='oscillating':
        hl=logu(g,3,25)*k; al=1-.5**(1/hl); y=0.; o=np.zeros(B)
        for i in range(B): o[i]=-al*y; y+=bar[i]+o[i]
        bar[warm*k:]+=o[warm*k:]
    if q['path']=='jumps':
        nj=g.poisson(days/logu(g,15,90)); 
        for i in g.integers(warm*k,B,nj): d=i//k; z=np.sign(drift[d] if g.random()<.6 and drift[d]!=0 else g.standard_normal())*vol[d]*g.uniform(2.5,7); bar[i]+=z; lowb[i]=min(lowb[i],z)
        drift[warm:]*=.6
    bar+=np.repeat(drift,k)/k; bar-=.0
    hurt=np.ones(B); stop=np.zeros(B,bool); F=None; crashes=[]
    if q['shock']!='none':
        n=1 if q['shock']=='one' else int(g.integers(3,7)); c=int(g.integers(warm+20,T-40)); 
        for j in range(n):
            d=c if n==1 else int(min(T-5,max(warm+5,c+g.normal(0,90)))); mag=ln(1-min(.75,logu(g,.12,.5) if a=='btc' else logu(g,.04,.16)))*(1 if g.random()<.85 else -.7); m=max(1,int(logu(g,1,12) if k>1 else logu(g,1,6))); i=d*k+int(g.integers(k)); wt=g.dirichlet(np.full(m,.7)); m=min(m,B-i); bar[i:i+m]+=mag*wt[:m]; lowb[i:i+m]=np.minimum(lowb[i:i+m],np.minimum(mag*wt[:m]*1.15,0)); crashes.append(i)
            if g.random()<.5: n2=int(logu(g,2,60)*k); s2=slice(i+m,min(B,i+m+n2)); bar[s2]-=mag*g.uniform(.2,1.1)/n2
    if q['liquidity']=='thin': hurt[warm*k:]=logu(g,2,5)
    if q['liquidity']=='vanishing': s=np.repeat(vol/np.median(vol),k); hurt=np.maximum(1,s**2*2); [hurt.__setitem__(slice(i,i+5*k),np.maximum(hurt[i:i+5*k],8)) for i in crashes]
    if q['operation']=='delays': stop[warm*k:]=g.random(B-warm*k)<g.uniform(.2,.6)
    if q['operation']=='outage':
        for i in (crashes or list(g.integers(warm*k,B-40,3))): stop[i:i+int(logu(g,1,6)*k)]=True
        for i in g.integers(warm*k,B-40,int(g.integers(1,5))): stop[i:i+int(logu(g,1,10)*k)]=True
    if q['operation']=='failure': i=crashes[0]+1 if crashes and g.random()<.6 else int(g.integers(warm*k+20,B-20)); F=(min(i,B-2),float(g.choice([.5,.9]))); hurt[i:i+7*k]=np.maximum(hurt[i:i+7*k],4)
    bar=np.clip(bar,-1.5,1.5); p=100*np.exp(np.r_[0.,np.cumsum(bar)]); lo_=np.exp(np.minimum(np.minimum(lowb,bar),0)); lo_=np.minimum(lo_,np.minimum(p[1:]/p[:-1],1))
    ir=np.full(T,g.choice([0.,.02,.05]))
    x=np.zeros(T); c=0.
    for i in range(T): c=.97*c+.24*g.standard_normal(); x[i]=c
    if a=='btc':
        fu=dict(positive=lambda:.08+.06*x+.25*np.sign(drift)*(np.abs(drift)>0),neutral=lambda:.03+.03*x,negative=lambda:-logu(g,.03,.2)+.05*x,switching=lambda:np.where(np.sin(np.arange(T)/logu(g,5,40)+g.uniform(0,6))>0,.2,-.2)+.05*x)[q['funding']](); fu=np.r_[np.full(warm,.03),fu[warm:]]
    else: fu=np.zeros(T)
    return dict(asset=a,p=p,lo=lo_,ir=ir,fund=np.clip(fu,-1.5,1.5),hurt=hurt,stop=stop,fail=F,S0=warm,phase=ph,q=q)
if __name__=='__main__':
    import time
    for a in('btc','gold'):
        L=[len(v) for v in dims(a).values()]; R=recipes(a,extra=220); print(a,'possible combinations',int(np.prod(L)),'recipes',len(R),'pairs %.3f triples %.3f fours %.3f'%tuple(coverage(a,R,t) for t in(2,3,4))); t=time.time(); X=[make(a,r,h,1) for h,r in enumerate(R)]; print('s a world',round((time.time()-t)/len(R),4)); z=[np.diff(np.log(w['p'][w['S0']*PPD[a]:])) for w in X]; print('yearly swing',np.percentile([x.std()*(PPD[a]*YR[a])**.5 for x in z],[5,50,95]).round(2),'total move',np.percentile([np.exp(x.sum()) for x in z],[5,25,50,75,95]).round(2))
