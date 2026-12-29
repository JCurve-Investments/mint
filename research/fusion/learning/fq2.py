from rows import *; import time; T0=time.time()
from fq1 import cmp
def each(M):
    W=[btcx(M,looks=(L,),NS=1.) for L in L5]; v=W[0][1]; W=[w for w,_ in W]; return W,v,np.array([(lambda b:b[0]-b[1]*.03/365)(book(M.p[::6],w,v)) for w in W])
@njit(cache=True)
def tilt(R,hl,every,first):
    """weights by day; day i uses days up to i-2"""
    K,n=R.shape; g=.5**(1/hl); s=np.zeros(K); q=np.zeros(K); N=0.; w=np.full(K,1/K); O=np.full((K,n),1/K)
    for i in range(n):
        if i>=2: j=i-2; N=g*N+1; s=g*s+R[:,j]; q=g*q+R[:,j]**2
        if i>=first and (i-first)%every==0:
            z=np.zeros(K)
            for k in range(K): mu=s[k]/N; sd=max(q[k]/N-mu*mu,1e-12)**.5; z[k]=np.exp(mu/sd*365**.5)
            w=.8/K+.2*z/z.sum()
        O[:,i]=w
    return O
def mix(W,O): return sum(w*np.repeat(o,4) for w,o in zip(W,O))
W,v,R=each(Mr); assert np.abs(np.mean(W,0)-w0).max()<1e-12
O=tilt(R,365.,28,365); r1,_,e1=plug(Mr,C0,wb=mix(W,O)); pd.set_option('display.width',250,'display.max_columns',40); out=[]
def const(k,share): o=np.full((5,n0),(1-share)/5); o[k]+=share; return plug(Mr,C0,wb=mix(W,o))[0]
AL=[const(k,1.) for k in range(5)]; TI=[const(k,.2) for k in range(5)]; H6=[]
for s in range(6): M=world(s); c={}; w_,v_,R_=each(M); H6.append((plug(M,c,wb=mix(w_,tilt(R_,365.,28,365)))[0],plug(M,c)[0]))
for a in('2015-10-01','2020-01-01'):
    on=win(a); one=[cmp(x,r0,on,False)['gain_sw'] for x in AL]; ti=[cmp(x,r0,on,False)['gain_sw'] for x in TI]; hs=[cmp(x,y,on,False)['gain_sw'] for x,y in H6]
    out.append(dict(start=a[:4])|cmp(r1,r0,on)|dict(hours_min=min(hs),hours_mean=np.mean(hs),hours_max=max(hs),best=L5[int(np.argmax(one))],best_alone=max(one),**{f'L{L}':x for L,x in zip(L5,one)},best_tilt=max(ti),cost=e1['cost'],cost0=e0['cost']))
D=pd.DataFrame(out); print(D.round(3).T.to_string()); D.round(3).to_csv(ME+'out/q2_past.csv',index=False); print('weights min max',O.min(),O.max(),'mean',O.mean(1).round(3)); print('links between books',np.corrcoef(R).round(2)[0])
# yearly hindsight: the best length of each calendar year inside the free 20%
on=win('2015-10-01'); yy=RD.year.values; oo=np.full((5,n0),.16)
for y in range(2015,2026): j=yy==y; oo[np.argmax(R[:,j].sum(1)/R[:,j].std(1)),j]+=.2
print('best length of every year known ahead, 20% free',cmp(plug(Mr,C0,wb=mix(W,oo))[0],r0,on))
# perfect observer, points of the account
S=R[:,on]; S=S/S.std(1,keepdims=True)*S.std(1).mean(); nd=S.shape[1]; ix=eng.cb(nd,2000,seed=9); mu=36500*S.mean(1); B=36500*S[:,ix].mean(-1); B=B-B.mean(0); C=np.cov(B); obs=(mu-mu.mean()); no=np.trace(C)/4; ob=(obs**2).sum()/4; print('books, points a year',mu.round(1),'spread seen',ob**.5,'by noise alone',no**.5)
g=np.random.default_rng(3); L_=np.linalg.cholesky(C+1e-9*np.eye(5)); sim=lambda tau,m:(lambda x:x-x.mean(1,keepdims=True))(tau*g.standard_normal((m,5))+g.standard_normal((m,5))@L_.T)
ts=np.arange(0,12.1,.25); up=[t for t in ts if (( sim(t,20000)**2).sum(1)/4<=ob).mean()>.05]; tau=max(ob-no,0)**.5; hi=max(up) if up else 0.; print('true spread: most likely',tau,'95% limit',hi)
yrs=nd/365; rows=[]
for nm,t in(('most likely',tau),('1 point',1.),('2 points',2.),('95% limit',hi)):
    G=[];K_=[]
    if t>0:
        for _ in range(4000):
            m=t*g.standard_normal(5); m-=m.mean(); know=.5*.2*m.max(); K_.append(know); ssum=np.zeros(5); tot=0.; Q=t*t*(np.eye(5)-.2)
            for y in range(1,int(yrs)+1):
                Cy=C*yrs; ssum+=m+L_*yrs**.5@g.standard_normal(5); xb=ssum/y; post=Q@np.linalg.pinv(Q+Cy/y,rcond=1e-6)@(xb-xb.mean())
                if y<int(yrs): tot+=.5*.2*m[np.argmax(post)]
            G.append(tot/int(yrs))
    rows.append(dict(spread=nm,points=t,knows_truth=np.mean(K_) if K_ else 0.,perfect_observer=np.mean(G) if G else 0.))
E_=pd.DataFrame(rows); print(E_.round(3).to_string()); E_.round(3).to_csv(ME+'out/q2_observer.csv',index=False)
# worlds B (prices), no planted lesson
Z=[]
for s in range(150):
    rng=np.random.default_rng([61000+s,3]); m=n+701; r=aw.swi(rng.random(m),np.clip(rng.standard_t(4,m)/2**.5,-7,7),rng.standard_normal(m),rng.random(m)); sg=KC.volatility(1000*np.exp(np.cumsum(r))); sg=np.where(sg==sg,sg,.03)[1:]; z=rng.standard_normal((m-1,4)); z-=z.mean(1,keepdims=True); p6=1000*np.exp(np.r_[0,np.cumsum((r[1:,None]/4+sg[:,None]/2*z).ravel())]); M=NS(p=np.repeat(p6,6)[:6*(len(p6)-1)+1]); W_,v_,R_=each(M); a=mix(W_,tilt(R_,365.,28,700+365)); f=lambda w:(lambda b:.5*(b[0]-b[1]*.03/365)[700:])(book(p6,w,v_)); y=f(np.mean(W_,0)); Z.append((eqs(f(a),y),max(eqs(f(.8*np.mean(W_,0)+.2*w),y) for w in W_)))
Z=np.array(Z); print('worlds B: gain',Z[:,0].mean(),'err',Z[:,0].std()/150**.5,'best tilt in hindsight',Z[:,1].mean(),time.time()-T0); np.savetxt(ME+'out/q2_worlds.csv',Z,fmt='%.4f',delimiter=',',header='rule,best_tilt')
