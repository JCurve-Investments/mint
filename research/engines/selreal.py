"""Does the selector trained on made-up markets, or on OTHER real markets, work on real prices? 49 other futures and currencies, gold, Bitcoin."""
from spec import *; import real,runw,matrix,sys,pickle
from sklearn.ensemble import HistGradientBoostingRegressor as GB
from sklearn.linear_model import Ridge
a=sys.argv[1]; N=runw.SP(a); runw.SP=lambda _:N; K=len(N); yr=YR[a]; H=20 if a=='btc' else 14; STEP=5; iE=N.index('E1'); FEEM=.0012 if a=='btc' else .0005
y=real.panel(); ms=[m for m in y.m.unique() if ('=F' in m or '=X' in m) and m not in('CL=F','ZT=F','GC=F')]
def pk(W): R,w,V=allspecs(W); R.setdefault('funding',R['cash']); X=runw.feats(W,w,R); return np.array([R[n] if n in R else 0*R['cash'] for n in N],np.float32).T,X,W['days']
P={}
for m,g in y[y.m.isin(ms)].groupby('m'):
    c=g.sort_values('date').set_index('date').c.dropna(); c=c[c>0]; r=c.pct_change().abs(); c=c[(r<.5)|r.isna()]; W=real.daily(c)
    if a=='btc': W['fund']=np.zeros(len(c)-1); 
    P[m]=pk(W)
P['TARGET']=pk(real.btc() if a=='btc' else real.gold())
def fit(X,G,w=None): return [None if i==iE else GB(max_iter=120,learning_rate=.05,max_leaf_nodes=16,min_samples_leaf=400,l2_regularization=50.).fit(X,np.clip(G[:,i]-G[:,iE],-8,8),sample_weight=w) for i in range(K)]
def pred(M,X): return np.array([np.zeros(len(X)) if m is None else m.predict(X) for m in M]).T
def tg(Y,d): L=np.log1p(np.clip(Y,-.95,None)); C=np.r_[np.zeros((1,K)),np.cumsum(L,0)]; return (C[d+H]-C[d])*yr/H
def alloc(p,T,t=.1): z=np.exp(np.clip((p-p.max(1,keepdims=True))/t,-50,0)); z/=z.sum(1,keepdims=True); return z[np.minimum(np.arange(T)//STEP,len(z)-1)]
def score(Y,al,free=False):
    r=(al*Y).sum(1)-(0 if free else 1)*np.abs(np.diff(al,axis=0,prepend=al[:1])).sum(1)*.5*FEEM; c=Y[:,0]; e=Y[:,iE]; ex=r-c; ee=e-c; k=ex.std()/max(ee.std(),1e-9); d=ex-k*ee; q=len(d)//63*63; b=d[:q].reshape(-1,63).sum(1); return 100*d.mean()*yr/max(ex.std()*yr**.5,1e-9)*.1,100*b.std()/len(b)**.5*252/63*(yr/252),100*ex.mean()*yr,100*ee.mean()*yr,k    # first: gain per 10% swing
D=np.load; O=[]
S=matrix.load(a,1,('Y','X')); T=S['Y'].shape[1]; days=np.arange(5,T-H,11); Xs=S['X'][:,days].reshape(-1,S['X'].shape[2]); L=np.log1p(np.clip(S['Y'],-.95,None)); C=np.concatenate([np.zeros((len(L),1,K)),np.cumsum(L,1)],1); Gs=((C[:,days+H]-C[:,days])*yr/H).reshape(-1,K); w=np.repeat(np.load(f'/tmp/in/rw_{a}_1.npy'),len(days)); g=np.random.default_rng(1); ix=g.choice(len(Xs),130000,replace=False); 
M={'made-up, equal':fit(Xs[ix],Gs[ix]),'made-up, realistic':fit(Xs[ix],Gs[ix],w[ix]/w[ix].mean())}
# other real markets: learned before 2013 on half of the markets -> scored after 2013 on all; for the target: all other markets, before each of three dates
cut=np.datetime64('2013-01-01'); oth=[m for m in P if m!='TARGET']
def pool(ms_,end): 
    X=[];G=[]
    for m in ms_:
        Y,F,d=P[m]; j=np.arange(260,len(Y)-H,7); j=j[d.values[np.minimum(j+H,len(d)-1)]<end]; X.append(F[j]); G.append(tg(Y,j))
    return np.concatenate(X),np.concatenate(G)
M['other real markets before 2013']=fit(*pool(oth,cut))
for nm,mm in M.items():
    for m in oth+['TARGET']:
        Y,F,d=P[m]; s=max(260,np.searchsorted(d.values,cut)) if ('2013' in nm or m!='TARGET') else 260
        if len(Y)-s<500: continue
        p=pred(mm,F[s::STEP]); 
        for t in(.03,.1,.3): O.append((nm,m,t,*score(Y[s:],alloc(p,len(Y)-s,t)),score(Y[s:],alloc(p,len(Y)-s,t),True)[0],np.corrcoef((p[:-H]-p[:-H].mean(1,keepdims=True)).ravel(),(lambda z:(z-z.mean(1,keepdims=True)).ravel())(tg(Y,np.arange(s,len(Y),STEP)[:-H])))[0,1]))
O=pd.DataFrame(O,columns=['model','market','t','gain10','err','ret','e1','k','free','link']); O.to_csv(f'out_selreal_{a}.csv',index=False)
print(a); X=O[O.market!='TARGET'].groupby(['model','t']).gain10; print(pd.DataFrame(dict(gain_per_10_swing=X.mean(),err=X.std()/len(oth)**.5,plus=X.apply(lambda x:(x>0).mean()),before_moving_cost=O[O.market!='TARGET'].groupby(['model','t']).free.mean(),link=O[O.market!='TARGET'].groupby(['model','t']).link.mean())).round(2)); print(O[O.market=='TARGET'].round(2).to_string())
