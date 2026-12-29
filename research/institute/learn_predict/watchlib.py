"""functions of f_watch.py, for reuse"""
from lib import *; import pickle; IR=.03/365; Y=365; SD=.13225/365**.5
def draw(Z,N,L,g,mean=60): return np.stack([Z[blockix(len(Z),L,g,mean)] for _ in range(N)])
def falls(R):
    """R sims x days total returns -> running fall and days since high"""
    W=np.cumsum(np.log1p(R),1); pk=np.maximum.accumulate(np.c_[np.zeros(len(W)),W],1)[:,1:]; F=1-np.exp(W-pk); i=np.arange(1,W.shape[1]+1); la=np.maximum.accumulate(np.where(F<=1e-12,i,0),1); return F,i-la,W
B=30; m=B/Y; T_=120; days=T_*B; a1=.85; K=m**.5
def path(kind,N,g,a=a1):
    S=np.full((N,days),a); t=g.integers(2*Y,5*Y,N); i=np.arange(days)[None]; u=(i-t[:,None])/Y
    if kind=='halves': S=np.where(u>=0,a/2,a)
    if kind=='dies': S=np.where(u>=0,0,a)
    if kind=='fades': S=a*(1-np.clip(u/3,0,1))
    if kind=='returns': S=np.where((u>=0)&(u<3),0,a)
    return S,t/B
def stats(z,F,x12,a=a1):
    """monthly statistics known at the end of each month: larger is worse"""
    n=len(z); mu=a*K; inc=mu*(mu/2-z); C=np.zeros((n,T_)); L=np.zeros((n,T_)); c=np.zeros(n); l=np.zeros(n)
    for t in range(T_): c=np.maximum(0,c+inc[:,t]); C[:,t]=c; l=l+inc[:,t]; l=np.where(l<-1.5,0,l); L[:,t]=l
    # change point: normal mean of each spell. first spell N(.85,.35), later spells N(.6,.6); a change every ten years on average
    p0,m0,p1,m1=1/(.35*K)**2,a*K,1/(.6*K)**2,.6*K; H=1/120; ES=np.zeros((n,T_)); w=np.ones((n,1)); pr=np.full((n,1),p0); me=np.full((n,1),m0); sm=me.copy(); sp=p0; SH=np.zeros((n,T_))
    for t in range(T_):
        y=z[:,[t]]; lk=np.exp(-.5*(y-me)**2/(1+1/pr))/np.sqrt(1+1/pr); w=w*lk; w/=w.sum(1,keepdims=True); me=(me*pr+y)/(pr+1); pr=pr+1; e=(w*me).sum(1); ES[:,t]=((1-H)*e+H*m1)/K
        w=np.c_[w*(1-H),np.full(n,H)]; me=np.c_[me,np.full(n,m1)]; pr=np.c_[pr,np.full(n,p1)]
        sm=(sm*sp+y)/(sp+1); sp+=1; SH[:,t]=sm[:,0]/K
    return dict(year=-x12,fall=F,cusum=C,slr=L,bocp=-ES),ES,SH
def play(Z,S):
    x=SD*(Z[:,:days]+S/Y**.5); Fd,_,W=falls(x+IR); Fm=Fd[:,B-1::B]; xm=x.reshape(len(x),T_,B).sum(2); z=xm/(SD*B**.5); x12=np.full(z.shape,np.nan); c=np.c_[np.zeros(len(z)),np.cumsum(xm,1)]; x12[:,11:]=c[:,12:]-c[:,:-12]; x12=np.where(np.isnan(x12),1.,x12); return x,z,*stats(z,Fm,x12)
def first(st,thr): h=st>thr; return np.where(h.any(1),h.argmax(1)+1,9999)
def pos(st,thr,back):
    o=np.ones(st.shape); on=np.ones(len(st),bool)
    for t in range(st.shape[1]-1):
        on=np.where(on,st[:,t]<=thr,st[:,t]<back); o[:,t+1]=on
    return o
def money(x,p):
    P=np.repeat(p,B,1); r=P*x; s=r.mean(1).mean()/r.std(1).mean()*Y**.5; F=falls(r+IR)[0].max(1); return r,s,np.median(F)*100,np.quantile(F,.9)*100
