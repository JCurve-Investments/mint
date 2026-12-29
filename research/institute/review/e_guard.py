import pickle,numpy as np,pandas as pd
D=pickle.load(open('/tmp/review_long.pkl','rb')); Y=365; SD=.13225/Y**.5; B=30; K=(B/Y)**.5; rng=np.random.default_rng(7)
def size(z,sharp=.85):   # own guard, vectorised over paths: z n x T -> size used in month t
    n,T=z.shape; H=1/120; W=[np.ones(n)]; A=[np.full(n,1/(.35*K)**2)]; M=[np.full(n,.85*K)]; o=np.ones((n,T))
    for t in range(T-1):
        w=np.array(W);a=np.array(A);m=np.array(M); v=1+1/a; w=w*np.exp(-(z[:,t]-m)**2/(2*v))/v**.5; w/=w.sum(0); m=(a*m+z[:,t])/(a+1); a=a+1
        o[:,t+1]=np.clip(((1-H)*(w*m).sum(0)/K+H*.6)/.85,0,1); W=list(w*(1-H))+[np.full(n,H)];A=list(a)+[np.full(n,1/(.6*K)**2)];M=list(m)+[np.full(n,.6*K)]
    return o
def both(x,cost=True,sc=None):
    n,L=x.shape; T=L//B; z=x[:,:T*B].reshape(n,T,B).sum(2)/((SD if sc is None else sc)*B**.5); s=np.repeat(size(z),B,1); s=np.c_[s,np.repeat(s[:,-1:],L-T*B,1)]; y=s*x-(.0007*np.abs(np.diff(np.c_[np.ones(n),s],axis=1)) if cost else 0)
    a,b,u,v=[q*Y*100 for q in(y.mean(1),x.mean(1))]+[q for q in(y.std(1),x.std(1))]; pair=a-b*u/v; pool=a.mean()-b.mean()*u.mean()/v.mean(); ix=rng.integers(0,n,(1000,n)); bs=a[ix].mean(1)-b[ix].mean(1)*u[ix].mean(1)/v[ix].mean(1); return pair,pool,bs,s
w=np.array([d[0] for d in D]); x=np.array([d[2] for d in D]); k=np.array([d[4] for d in D]); print(x.shape)
P=pd.concat([pd.read_pickle(f'/tmp/in/long_{i}.pkl') for i in range(4)]).set_index(['world','h']); p,_,_,s=both(x); print('reproduces per-path figures: max gap', np.abs(np.array([P.loc[(d[0],d[1])].guard_x for d in D])*100-(s*x-.0007*np.abs(np.diff(np.c_[np.ones(len(x)),s],axis=1))).mean(1)*36500).max())
R={}
for q in sorted(set(w)):
    i=w==q; pr,pl,bs,s=both(x[i]); R[q]=bs; z=x[i]; dead=k[i]<.05; alive=k[i]>.95; r=lambda m: z[m].mean()/z[m].std()*Y**.5 if m.sum()>1000 else np.nan
    print(q,'per path %.2f (%.2f) pooled %.2f (%.2f)'%(pr.mean(),pr.std()/i.sum()**.5,pl,bs.std()),'ratio while strength 1: %.2f, while 0: %.2f'%(r(alive),r(dead)),'swing %.1f'%(100*z.std()*Y**.5))
m=np.mean([R[q] for q in R],0); print('all six pooled %.2f (%.2f)'%(m.mean(),m.std())); wt=dict(L1=.5,L2=.15,L3=.10,L4=.15,L5=.10); m=sum(R[q]*wt[q] for q in wt); print('builder mix pooled %.2f (%.2f)'%(m.mean(),m.std()))
for nm,sc in(('scale 13.2',None),('scale = own swing of the bank',x.std())): 
    z=[both(x[w==q],True,sc)[:2] for q in sorted(set(w))]; print(nm,[(round(a.mean(),2),round(b,2)) for a,b in z])
T=x[:,:3630].reshape(len(x),121,30).sum(2); u=T-T.mean(1,keepdims=True); print('month to month link of E1 result',(u[:,1:]*u[:,:-1]).sum()/(u*u).sum(),'without any link expected',-1/121)
sh=np.array([r[np.concatenate([np.arange(j*30,j*30+30) for j in rng.permutation(121)])] for r in x[:,:3630]]); print('months shuffled in each path (stable worlds L1): per path, pooled',*[round(float(np.mean(t)),2) for t in both(sh[w=='L1'])[:2]])
# placebo: normal days, premium constant / dies; no link
n=6000
for nm,S in(('constant .85',np.full((n,3640),.85)),('constant 1.06',np.full((n,3640),1.06)),('dies yr 2-5',.85*(np.arange(3640)[None]<rng.integers(730,1825,n)[:,None]))):
    q=SD*(rng.standard_normal((n,3640))+S/Y**.5); a,b,c,s=both(q,False); print('normal days',nm,'per path %.2f (%.2f) pooled %.2f (%.2f)'%(a.mean(),a.std()/n**.5,b,c.std()))
