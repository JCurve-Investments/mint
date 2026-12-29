"""rows of the learner beside D2's Bitcoin book, on the past and in worlds"""
from lbase import *; import aw,lab
from numba import njit
Mr=world(); C0={}; r0,l0,e0=plug(Mr,C0); n0=len(r0); ir=Mr.ir; P=Mr.p[::24]
A0=[z for z in jl0.reals()['btc'] if z['date']<='2025-06-30']; Q0=jl0.arr(A0); dd=pd.DatetimeIndex([z['date'] for z in A0]); IX=RD.get_indexer(dd-pd.Timedelta(days=1)); assert (IX>=0).all()      # row of day d is engine day d-1
def book(p6,wb,v):
    """net daily rows of a quarter-day holding: gain, mean weight, day cost rate. w[4d..] earns engine day d"""
    n=len(wb)//4; c=np.abs(np.diff(np.r_[0.,wb]))*(.0008+.02*v); g=(wb*(p6[1:len(wb)+1]/p6[:len(wb)]-1)-c).reshape(n,4).sum(1); return g,wb.reshape(n,4).mean(1),.0008+.02*v.reshape(n,4)[:,0]
w0,v0=inp0(Mr,C0); GD,WD,UD=book(Mr.p[::6],w0,v0); REST=r0-ir-.5*(GD-WD*.03/365)
def unprot(M): return btcx(M,looks=L5,G=0.,brake=9.,ma=0.)[0].reshape(-1,4).mean(1)
HD_=WD/np.maximum(unprot(Mr),1e-9)
RA=[*Q0,GD[IX],WD[IX],UD[IX],HD_[IX],REST[IX]]; Y=365; n=20*Y
def fromrows(a): return a
def raw(b,rng):
    """g1 w1 f u c pc | gD wD uD | halved | rest"""
    if b=='A': k=n//60+1; i=(rng.integers(1,len(GD[IX])-60,k)[:,None]+np.arange(60)).ravel()[:n]; return [x[i].copy() for x in RA]
    m=n+701; r=aw.swi(rng.random(m),np.clip(rng.standard_t(4,m)/2**.5,-7,7),rng.standard_normal(m),rng.random(m)); lp=np.cumsum(r); p=1000*np.exp(lp); on,_=KC.trend('btc',[None]*m,p); v=KC.volatility(p); q=KC.conditions('btc',[None]*m,p); c=np.array([q[k] for k in LN.CONDS]).T; H,ct=aw.bookf(p,on,v,560)
    s=np.abs(v); s=np.where(s==s,s,.03)[1:]; z=rng.standard_normal((m-1,4)); z-=z.mean(1,keepdims=True); x=(r[1:,None]/4+s[:,None]/2*z).ravel(); p6=1000*np.exp(np.r_[r[0],r[0]+np.cumsum(x)]); M=NS(p=np.repeat(p6,6)[:6*(len(p6)-1)+1]); wb,vb=btcx(M,looks=L5,NS=1.); g,w,u=book(p6,wb,vb); hh=w/np.maximum(unprot(M),1e-9)
    j=np.arange(701,m); k=len(REST)//60; i=(rng.integers(0,len(REST)-60,n//60+1)[:,None]+np.arange(60)).ravel()[:n]
    return [H[j-1]*(p[j]/p[j-1]-1)-ct[j-1],H[j-1],np.full(n,.03/365),.0008+.02*v[j-1],c[j-2],c[j-3],g[j-1],w[j-1],u[j-1],hh[j-1],REST[i]]
def cells(c,h): return np.concatenate([c[:,:4]&(h>.75)[:,None],c[:,:4]&(h<=.75)[:,None]],1).astype(float)
BT={}
def fit(b,k=150):
    rs=[raw(b,np.random.default_rng([41000+i,7])) for i in range(k)]; g,w,f,c,h=[np.concatenate([r[i] for r in rs]) for i in(6,7,2,4,9)]; X=cells(c,h); mu=np.average(X,axis=0,weights=w); g0=g-w*f; be=np.zeros(8)
    for _ in range(5): gg=g0+w*((X-mu)@be); A=gg.sum()/(gg**2).sum(); ev=((gg*(1-A*gg))[:,None]*X).sum(0); q=(w*(1-2*A*gg))[:,None]*X; be=be-np.linalg.lstsq(q.T@(X-mu)+1e-9*np.eye(8),ev,rcond=1e-8)[0]
    BT[b]=(mu,be)
KI=('none','weak','strong','reversing')
def world_(b,k,seed):
    rng=np.random.default_rng([seed,KI.index(k),dict(A=51,B=52)[b]]); g1,w1,f,u,c,pc,g,w,ud,h,rest=raw(b,rng); mu,be=BT[b]; a=(cells(c,h)-mu)@be; g1+=w1*a; g+=w*a; yr=np.arange(n)/Y
    s=dict(none=0*yr,weak=0*yr+5,strong=0*yr+20,reversing=np.where(yr<10,20.,-20.))[k]; ok=[i for i in range(4) if .08*w.sum()<(w*c[:,i]).sum()<.92*w.sum()] or [0]; ci=int(rng.choice(ok)); Xc=c[:,ci]; inn=w*Xc; per=-2/100/365/inn.mean(); back=inn.sum()/(w-inn).sum(); d=np.where(Xc,per,-per*back)*s; g1+=w1*d; g+=w*d
    return [g1,w1,f,u,c,pc],[g,w,f,ud],rest,ci,s
def eqs(x,y): return 36500*(x.mean()*y.std()/x.std()-y.mean())       # points a year, x made as wild as y (both less T-bills)
