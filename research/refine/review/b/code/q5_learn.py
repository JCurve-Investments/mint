"""Q5: pulled learner and time to notice, written from scratch."""
from q1_exits import *
@njit(cache=True)
def arm(r,coin,mult,half,cost,fund,warm):
    """repaired rule with another trend length (x mult) and volatility memory"""
    T=len(r); p=np.empty(T); q=1.; c=np.zeros(T+1)
    for t in range(T): q*=1+r[t]; p[t]=q; c[t+1]=c[t]+q
    a=max(2,int(round((30 if coin else 35)*mult))); b=int(round(140*mult)); l=.5**(1/half); v=np.nan; o=np.zeros(T); W=np.zeros(T+2); lag=0 if coin else 1; tg=(.4/365**.5) if coin else (.12/252**.5); h=0.; eq=pk=1.
    for t in range(T):
        x=r[t]*r[t]; v=x if v!=v else l*v+(1-l)*x; eq*=1+W[t]*r[t]; pk=max(pk,eq); o[t]+=W[t]*(r[t]-fund)
        if t<warm or t+1+lag>=T: continue
        on=p[t]>p[t-a] if coin else (c[t+1]-c[t+1-a])/a>(c[t+1]-c[t+1-b])/b
        w=min(min(tg/max(v**.5,1e-6),1.)*(.5 if eq<.85*pk else 1.),.85) if on else 0.
        if abs(w-h)>.2 or (w==0 and h>0) or (h==0 and w>0): o[t+1+lag]-=abs(w-h)*cost; h=w
        W[t+1+lag]=h
    return o
ARMS=[(m,h) for m in(1/3,2/3,1,2,3) for h in(10,20,40)]; F0=ARMS.index((1,20))
def panel(MK):
    out=[]
    for k,(s,g,_) in MK.items():
        c=g=='coin'; warm=95 if c else 430
        if len(s)<(900 if c else 1500): continue
        r=s.values.astype(float); X=np.stack([arm(r,c,m,h,.0015 if c else .0005,.03/365 if c else 0.,warm) for m,h in ARMS],1)[warm+2:]
        if X[:,F0].std()<1e-9: continue
        out.append((X/X[:,F0].std(),s.index[warm+2:],g))
    return out
def learn(X,g,tau,plant=None,mode='pulled'):
    """yearly choice, 63-day blocks for the error; returns the daily difference to frozen at equal swing. Mixture of the ARMS' profits (no saving of cross trades)."""
    y=365 if g=='coin' else 252; X=X if plant is None else X+plant; T=len(X); D_=X-X[:,[F0]]; out=X[:,F0].copy(); n=y; bl=63; m=T//bl; S=D_[:m*bl].reshape(m,bl,-1).sum(1); SB=X[:m*bl].reshape(m,bl,-1)[:,:,F0].sum(1)
    for t0 in range(n,T,n):
        if X[:t0,F0].std()<1e-9: continue                           # frozen rule has not held anything yet: nothing to learn from
        if mode=='pulled':
            k=t0//bl; q=S[:k]; sd=X[:t0,F0].std()*y**.5/y; d=q.mean(0)/bl/sd/1.; e=q.std(0,ddof=1)/k**.5/bl/sd
        else:                                                     # all other years, future ones too: more than any learner can know
            z=np.r_[0:t0,min(t0+n,T):T]; b2=len(z)//bl; q=D_[z[:b2*bl]].reshape(b2,bl,-1).sum(1); sd=X[z,F0].std()*y**.5/y; d=q.mean(0)/bl/sd; e=q.std(0,ddof=1)/b2**.5/bl/sd
        j=int(d.argmax()); a=tau**2/max(tau**2+e[j]**2,1e-12) if tau else 1.; a=0. if j==F0 else a; out[t0:t0+n]=(1-a)*X[t0:t0+n,F0]+a*X[t0:t0+n,j]
    out=out[n:]; b=X[n:,F0]; return out/max(out.std(),1e-9)-b/max(b.std(),1e-9)
O={}; M=markets(); SETS={'old':M['old'],'new':{**M['unused'],**{'f:'+k:x for k,x in M['fresh'].items()}}}; PN={k:panel(v) for k,v in SETS.items()}; print({k:len(v) for k,v in PN.items()})
for nm,P in PN.items():
    for lab,tau,mode in(('pulled (.2), past only','.2','pulled'),('best of the past, past only','0','pulled'),('pulled (.2), knows all other years','.2','both'),('best of all other years','0','both')):
        O[f'{nm} | {lab}']=q=boot2([(pd.Series(learn(X,g,float(tau),mode=mode),ix[365 if g=='coin' else 252:]),g) for X,ix,g in P]); print(nm,lab,clean(q),flush=True)
# planted lasting differences on top of the real profits (first version removed each setting's own average first, which forces winners to turn into losers; mended). New markets: one random other setting is better by D Sharpe, market by market
g0=np.random.default_rng(4)
for d in(.1,.2,.3,.5,1.):
    R=[]
    for X,ix,g in PN['new']:
        y=365 if g=='coin' else 252; j=int(g0.integers(0,15)); j=j if j!=F0 else 0; pl=np.zeros(15); X0=X; pl[j]=d/y**.5; R.append((pd.Series(learn(X0,g,.2,pl),ix[y:]),g))
    O[f'planted {d}: gain of the pulled learner']=q=boot2(R); print('planted',d,clean(q),flush=True)
# ---- time to notice
A=D.account(D.real(),D.mint(D.real())); M_=D.real(); x=(A-D.rf(M_)).values; z=(x-x.mean())/x.std(); n=len(z)
def paths(N,T,seed,own): g=np.random.default_rng(seed); return z[((g.integers(0,n,(N,T//91+1))[...,None]+np.arange(91))%n).reshape(N,-1)[:,:T]] if own else g.standard_normal((N,T))
@njit
def cus(Z,a,b,y):
    k=(b-a)/y**.5; o=np.zeros_like(Z)
    for i in range(Z.shape[0]):
        g=0.
        for t in range(Z.shape[1]): g=max(0.,g+k*(Z[i,t]-(a+b)/2/y**.5)); o[i,t]=g
    return o
def notice(s0,s1,own,fa=10,N=1200):
    y=365; T=y*fa; G=cus(paths(N,T,1,own)+s0/y**.5,s0,s1,y); mark=np.quantile(G.max(1),1-(1-np.exp(-1))); Z=paths(N,y*20,2,own); Z[:,:y*5]+=s0/y**.5; Z[:,y*5:]+=s1/y**.5; H=cus(Z,s0,s1,y); ok=~(H[:,:y*5]>mark).any(1); Q=H[ok,y*5:]>mark; d=np.where(Q.any(1),Q.argmax(1),10**6)/y*12; return [round(float(np.quantile(d,a)),1) for a in(.5,.25,.75)]+[float((d<=12).mean())]
for s0,s1 in((.77,0.),(.77,-.5),(1.1,0.),(1.3,0.),(1.8,0.)):
    for own in(1,0): O[f'months to notice, Sharpe {s0} to {s1}, {"own days" if own else "normal days"}']=notice(s0,s1,own)
for fa in(2,5,20): O[f'months to notice .77 to 0, one false alarm in {fa} years']=notice(.77,0.,1,fa)
for k,v in O.items():
    if 'months' in k: print(k,v)
save('q5_learner',O)
