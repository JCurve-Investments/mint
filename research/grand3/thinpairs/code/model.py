"""Where is a sweep likely, and what is it worth? Two small regressions on the design months: chance of a fill in the next minute (logit) and profit of a fill (ridge).
Score = chance x profit. Judged leaving one month out."""
from dyn import *
FT="r15 r60 r1d dev15 dev60 dev1d shock under vol1d ntr ratio".split()
def mat(X,i,j):
    L=lambda a:np.log(np.clip(a,1e-4,3)); g=lambda k:X[k][i,j]
    return np.column_stack([L(g("r15")),L(g("r60")),L(g("r1d")),L(g("dev15")),L(g("dev60")),L(g("dev1d")),L(g("shock")),np.clip(g("under"),-.05,.05)*20,g("vol1d"),np.log1p(np.maximum(g("ntr"),0)),np.log(np.clip(g("ratio"),1e-4,1))])
def logit(X,y,w,l2=5.,it=60):
    A=np.column_stack([np.ones(len(X)),X]); b=np.zeros(A.shape[1]); b[0]=np.log((w*y).sum()/w.sum()); P=np.eye(len(b))*l2; P[0,0]=0
    for _ in range(it):
        p=1/(1+np.exp(-np.clip(A@b,-30,30))); g=A.T@(w*(y-p))-P@b; H=(A*(w*p*(1-p))[:,None]).T@A+P; s=np.clip(np.linalg.solve(H+1e-6*np.eye(len(b)),g),-1,1); b+=s
        if np.abs(s).max()<1e-6: break
    return b
def ridge(X,y,l2=30.): A=np.column_stack([np.ones(len(X)),X]); P=np.eye(A.shape[1])*l2; P[0,0]=0; return np.linalg.solve(A.T@A+P,A.T@y)
def sample(m,d,seed=1,neg=.01,delay=2):
    nm,X,live,br=feats(m); R=pd.read_parquet(f"{D}ts_{m}.parquet").assign(m=m); z=fills(R,d=d,D=delay); i,j=at(z,nm,m); k=(i>=0)&(j>1440); k[k]=live[i[k],j[k]]; z=z[k]; i,j=i[k],j[k]
    rg=np.random.default_rng(seed); n=int(live.size*neg); a=rg.integers(0,live.shape[0],n); b=rg.integers(1440,live.shape[1],n); q=live[a,b]; a,b=a[q],b[q]
    return dict(m=m,pos=mat(X,i,j),net=np.clip(z.net.values,-15,30),neg=mat(X,a,b),w=1/neg)
def fit(L):
    P=np.concatenate([s["pos"] for s in L]); N=np.concatenate([s["neg"] for s in L]); A=np.concatenate([P,N]); mu,sd=N.mean(0),N.std(0)+1e-9; A=(A-mu)/sd; y=np.r_[np.ones(len(P)),np.zeros(len(N))]; w=np.r_[np.ones(len(P)),np.full(len(N),L[0]["w"])]
    b=logit(A,y,w); c=ridge((P-mu)/sd,np.concatenate([s["net"] for s in L])); return dict(mu=mu.tolist(),sd=sd.tolist(),b=b.tolist(),c=c.tolist())
def scorem(M,X,live):
    """score matrix pairs x minutes"""
    mu,sd,b,c=[np.array(M[k]) for k in("mu","sd","b","c")]; s=np.full(live.shape,-np.inf,np.float32); n=live.shape[1]
    for i in range(live.shape[0]):
        A=(mat(X,i,slice(None))-mu)/sd; h=np.exp(np.minimum(b[0]+A@b[1:],0)); e=np.clip(c[0]+A@c[1:],-5,15); s[i]=np.where(live[i],h*e*1e4,-np.inf)
    return s
def income(m,z,S,nm,live,N,u):
    i,j=at(z,nm,m); k=(i>=0)&(j>1440); z=z[k]; i,j=i[k],j[k]; cut=np.partition(S,-N,axis=0)[-N]; cut=np.maximum(cut,0); ok=S[i,j]>=np.maximum(cut[j],1e-12); v=np.minimum(u,.5*z.under.values)*z.net.values/100*ok; days=S.shape[1]/1440-1
    return pd.DataFrame(dict(day=z.day.values,v=v,ok=ok,net=z.net.values)),days
