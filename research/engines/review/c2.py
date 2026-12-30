"""own build of E1 (no import of spec.py); prices only from real.py"""
import sys; sys.path.insert(0,'..')
import numpy as np,pandas as pd,real
def vol(q):
    v=np.full(len(q),np.nan); s=None
    for i in range(1,len(q)): r=q[i]/q[i-1]-1; s=r*r if s is None else s+(1-.5**(1/20))*(r*r-s); v[i]=s**.5
    return v
def sleeve(q,f,size,low):
    H=np.zeros(len(q)); eq=pk=1.; h=0.; oldb=oldl=False
    for i in range(len(q)):
        if i: eq*=1+h*(q[i]/q[i-1]-1); pk=max(pk,eq)
        b=eq<.85*pk; w=0. if f[i]==0 or np.isnan(size[i]) else min(size[i]*f[i]*(.5 if b else 1)*(.5 if low[i] else 1),.85)
        if abs(w-h)>.2 or (w==0)!=(h==0) or (w>0 and (b!=oldb or low[i]!=oldl)): h=w
        oldb,oldl=b,low[i]; H[i]=h
    return H
def acct(p,w,v,ir,per,a,b,lo=None,delay=0,costx=1.):
    if delay: w=np.r_[np.zeros(delay),w[:-delay]]
    n=len(w); eq=np.ones(n+1); low=np.ones(n); units=0.; cash=1.; E=1.
    for i in range(n):
        h=units*p[i]/E
        if abs(w[i]-h)>.02 or (w[i]==0 and units>0): t=(w[i]-h)*E; c=abs(t)*(a+b*v[i])*costx; units=w[i]*E/p[i]; cash=E-w[i]*E-c
        if lo is not None: low[i]=units*p[i]*lo[i]+cash
        cash*=1+ir[i]/per; E=units*p[i+1]+cash; eq[i+1]=E
    return eq,low
def st(e,yr): r=len(e)-1; return 100*((e[-1]/e[0])**(yr/r)-1),100*(1-e/np.maximum.accumulate(e)).max()
if True:
    W=real.btc(); P=W['p'][:-1]; n=len(P); w=np.zeros(n); V=np.full(n,.03)
    for h in range(4):
        q=P[h::4]; v=vol(q); sz=np.minimum(.4/(np.maximum(v,1e-5)*365**.5),1); m=pd.Series(q).rolling(200).mean().values; low=q<m; ww=0
        for L in(20,25,30,35,40): y=np.zeros(len(q)); y[L:]=(q[L:]/q[:-L]-1)/(v[L:]*L**.5); f=np.where(y>0,(1+np.minimum(y,1))/2,0.); ww=ww+sleeve(q,f,sz,low)/5
        x=np.zeros(n); idx=np.arange(h,n); x[idx]=ww[(idx-h)//4]; w+=x/4; V[idx]=np.nan_to_num(v[(idx-h)//4],nan=.03) if h==0 else V[idx]
        if h==0: VV=[V.copy()]
        else: t=np.full(n,np.nan); t[h::4]=v; VV.append(t)
    V=np.full(n,np.nan)
    for h in range(4): V[h::4]=vol(P[h::4])
    V=np.nan_to_num(V,nan=.03); ir=np.repeat(W['ir'],4)[:n]; D=W['days']; B={}
    G=real.gld(); q=G['p'][:-1]; a=pd.Series(q).rolling(35).mean().values; b=pd.Series(q).rolling(138).mean().values; vg=vol(q); wg=sleeve(q,np.where(a>b,1.,0.),np.minimum(.12/(np.maximum(vg,1e-5)*252**.5),1),np.zeros(len(q),bool)); 
    # book keeps the 15% brake as for Bitcoin
    vg=np.nan_to_num(vg,nan=.01); DG=G['days']; R={}
    for nm,k in(('as built',{}),('Bitcoin 6 hours later, gold a session later',dict(delay=1)),('costs doubled',dict(costx=2.)),('costs x4',dict(costx=4.))):
        e,l=acct(W['p'],w,V,ir,365*4,.0008,.02,W['lo'],**k); g,_=acct(G['p'],wg,vg,G['ir'],252,.0005,0.,**k); ed=e[::4]; o=[nm]
        for s in('2015-10-01','2020-01-01'): i=np.searchsorted(D,pd.Timestamp(s)); j=np.searchsorted(D,pd.Timestamp('2025-06-27')); x=e[4*i:4*j+1]; lo=l[4*i:4*j]; o.append('btc %.1f/%.1f, at 6h points %.1f, at lows %.1f'%(*st(ed[i:j+1],365),st(x,365*4)[1],100*(1-np.minimum(1,lo/np.maximum.accumulate(x[:-1]))).max())); i=np.searchsorted(DG,pd.Timestamp(s)); o.append('gold %.1f/%.1f'%st(g[i:],252))
        print(o); R[nm]=(ed[1:]/ed[:-1]-1,g[1:]/g[:-1]-1)
    rb,rg=R['as built']; sb=pd.Series(rb,D[:len(rb)]); sg=pd.Series(rg,DG)
    # their dating: gold's move from close d to close d+1 is put on day d. Right dating: the move ends on the next session's date
    nx=pd.Series(rg,list(DG[1:])+[DG[-1]+pd.Timedelta(days=3)])
    for nm,g in(('gold dated as theirs',sg),('gold dated on the day the move ends',nx)):
        for s in('2015-10-01','2020-01-01'):
            b=sb[s:'2025-06-26']; z=g.reindex(b.index).fillna(0.); m=(b+z)/2; ses=g.reindex(b.index).notna(); Q=lambda x:x.resample('QE').apply(lambda u:np.prod(1+u)-1); qb,qg=Q(b),Q(z); wk=lambda x:x.resample('W').sum()
            print(nm,s,'half/half %.1f/%.1f'%st(np.r_[1,np.cumprod(1+m)],365),'daily link all days %.3f, sessions only %.3f, weekly %.3f, 3-month %.2f'%(b.corr(z),b[ses].corr(z[ses]),wk(b).corr(wk(z)),qb.corr(qg)),'quarters',len(qb),'both lose',int(((qb<0)&(qg<0)).sum()),(qb<0).sum(),(qg<0).sum(),'halves left alone %.1f'%(st(np.r_[1,(np.cumprod(1+b.values)+np.cumprod(1+z.values))/2],365)[0]))
    b=sb['2015-10-01':'2025-06-26'].values; z=nx.reindex(sb['2015-10-01':'2025-06-26'].index).fillna(0.).values; rng=np.random.default_rng(0); n=len(b); O=[]
    for _ in range(2000): i=((rng.integers(0,n,n//91+1)[:,None]+np.arange(91))%n).ravel()[:n]; O.append([v for x in(b,z,(b+z)/2) for v in st(np.r_[1,np.cumprod(1+x[i])],365)]+[np.corrcoef(b[i],z[i])[0,1]])
    O=np.array(O); print('91-day block draws, 5/50/95%: btc ret, fall, gold ret, fall, half ret, fall, link\n',np.quantile(O,[.05,.5,.95],0).round(2)); print('chance of a worse fall than the past in another 9.75 years: btc %.0f%%, gold %.0f%%, half %.0f%%'%tuple(100*(O[:,c]>f).mean() for c,f in((1,18.6),(3,14.3),(5,9.5))))
    hb=[(x>0) for x in w]; print('average Bitcoin size',w[4*72:].mean().round(3))

O=[]
for x in(25,30,35,40,45,50):
    for y in(110,124,138,152,166,180,200):
        A=pd.Series(q).rolling(x).mean().values; B_=pd.Series(q).rolling(y).mean().values; ww=sleeve(q,np.where(A>B_,1.,0.),np.minimum(.12/(np.maximum(vol(q),1e-5)*252**.5),1),np.zeros(len(q),bool)); g,_=acct(G['p'],ww,vg,G['ir'],252,.0005,0.); O.append((x,y,*[v for s in('2006-01-01','2015-10-01','2020-01-01') for v in st(g[np.searchsorted(DG,pd.Timestamp(s)):],252)]))
O=pd.DataFrame(O,columns='fast slow r06 f06 r15 f15 r20 f20'.split()); print('gold: neighbours of 35/138 sessions'); print(O.pivot(index='fast',columns='slow',values='r15').round(1).to_string()); print(O.iloc[:,2:].describe().round(1).loc[['mean','min','50%','max']].to_string()); print('rank of 35/138 among 42 since 2015',int((O.r15>O[(O.fast==35)&(O.slow==138)].r15.iloc[0]).sum())+1)
