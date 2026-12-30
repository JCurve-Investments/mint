"""funding leak: (1) act one day later; (2) relearn with yesterday's funding / without funding; (3) development bank by funding class; (4) fixed mixes searched for both weightings; (5) overlap of crash orders"""
import re,time
src=open('c3.py').read(); exec(src.split('# --- future-perturbation')[0]); import matrix,exam6 as E
from sklearn.ensemble import HistGradientBoostingRegressor as GB
def F(W): R,w,V=allspecs(W); return runw.feats(W,w,R),w,R,V
A=matrix.load('btc',1,('Y','X','M')); yr=365; H=20; T=A['Y'].shape[1]; d=np.arange(5,T-H,11); L=np.log1p(np.clip(A['Y'],-.95,None)); C=np.concatenate([np.zeros((len(L),1,K)),np.cumsum(L,1)],1); G=((C[:,d+H]-C[:,d])*yr/H).reshape(-1,K); ifu=FN.index('fund'); X0=A['X'][:,d].reshape(-1,A['X'].shape[2]); XY=X0.copy(); XY[:,ifu]=A['X'][:,d-1,ifu].reshape(-1); XC=X0.copy(); XC[:,ifu]=.03; ix=np.random.default_rng(0).choice(len(X0),130000,replace=False)
fit=lambda X:[None if i==iE else GB(max_iter=150,learning_rate=.05,max_leaf_nodes=16,min_samples_leaf=400,l2_regularization=50.).fit(X[ix],np.clip(G[ix,i]-G[ix,iE],-8,8)) for i in range(K)]
t0=time.time(); frozen=Ms; clean=fit(XC); print('relearned without funding in',round(time.time()-t0),'s'); 
def al_(M,X,T): global Ms; Ms=M; return alloc(X,T,.1)
O=[]; KS=(0,.1,.25,.4,.55,.7,.85,1,1.2,1.5,2.); ce=[]
for wd in[x for x in E.WORLDS if x[0]=='b']:
    for h in range(300,320):
        W=E.make(wd,h); X,w,R,V=F(W); S0=W['S0']; Y=np.array([R[s][S0:] for s in N]).T; X=X[S0:]; T=len(Y); a=al_(frozen,X,T); XL=X.copy(); XL[1:,ifu]=X[:-1,ifu]; Xh=X.copy(); Xh[:,ifu]=.03
        q=W['p'][::4]; r=(q[1:]/q[:-1]-1)[S0:]; ce.append((wd,np.corrcoef(X[:,ifu],r)[0,1] if X[:,ifu].std()>0 else 0,np.corrcoef(X[1:,ifu],r[:-1])[0,1],np.corrcoef(X[:-1,ifu],r[1:])[0,1]))
        late=np.r_[a[:1],a[:-1]]; f={'S2 as exam':simple(a,Y),'S2 one day later':simple(late,Y),'S2 sees yesterday funding':simple(al_(frozen,XL,T),Y),'S2 relearned without funding':simple(al_(clean,Xh,T),Y)}
        for k,r in f.items(): O.append((wd,h,k,lg(r),fl(r),r.std()))
        for k in KS: r=Y[:,0]+k*(Y[:,iE]-Y[:,0]); O.append((wd,h,k,lg(r),fl(r),r.std()))
O=pd.DataFrame(O,columns='w h f ret fall sw'.split()); g0=O.groupby(['w','f'],sort=False).agg(ret=('ret','mean'),fall=('fall','median'),sw=('sw','mean')).reset_index(); res=[]
for wd,g in g0.groupby('w'):
    g=g.set_index('f')
    for f in g.index:
        if isinstance(f,str): res.append(dict(w=wd,f=f,**{m:g.ret[f]-np.interp(g[m][f],[g[m][k] for k in KS],[g.ret[k] for k in KS]) for m in('fall','sw')}))
res=pd.DataFrame(res); res['kind']=np.where(res.w.str[2]=='o','ordinary','hard'); a=res.groupby(['kind','f'])[['fall','sw']]; print(pd.concat([a.mean(),a.sem().add_suffix('_e')],axis=1).round(2).to_string())
p=res.pivot(index='w',columns='f',values='fall'); z=(p['S2 as exam']-p['S2 sees yesterday funding'])[[i for i in p.index if i[2]!='o']]; print('paired loss from yesterday funding, hard: %.1f (%.1f)'%(z.mean(),z.sem()))
c=pd.DataFrame(ce,columns=['w','same','before','after']).groupby('w').mean().mean(); print('exam: link of a day funding with the price move of the same day %.2f, the day before %.2f, the day after %.2f'%tuple(c))
# real Bitcoin, relearned
W=real.btc(); X,w,R,V=F(W); Y=np.array([R[s] for s in N]).T; X[:,ifu]=.03; r=simple(al_(clean,X,len(Y)),Y); dd=W['days']
for s in('2015-10-01','2020-01-01'):
    i=np.asarray((dd>=s)&(dd<='2025-06-26')); x,z=r[i]-Y[i,0],Y[i,iE]-Y[i,0]; f=lambda x,z:36500*(x.mean()-x.std()/z.std()*z.mean()); n=len(x); rg=np.random.default_rng(1); b=[f(x[j],z[j]) for j in(((rg.integers(0,n,n//91+1)[:,None]+np.arange(91))%n).ravel()[:n] for _ in range(400))]; print('real, relearned without funding',s,'%.1f (%.1f)'%(f(x,z),np.std(b)))
# development bank by funding class
B=matrix.load('btc',2,('Y','M')); RC=Wd.recipes('btc',extra=220); jf=list(Wd.dims('btc')).index('funding'); fc=np.array([RC[i][jf] for i in B['M'][:,0]]); P=np.load('/tmp/in/pred_btc_equal.npy'); T=B['Y'].shape[1]; z=np.exp(np.clip((P-P.max(2,keepdims=True))/.1,-50,0)); al=(z/z.sum(2,keepdims=True))[:,np.arange(T)//5]; r=(al*B['Y']).sum(2)-np.abs(np.diff(al,axis=1,prepend=al[:,:1])).sum(2)*.5*.0012; c=B['Y'][:,:,0]; e=B['Y'][:,:,iE]; lm=lambda r:36500*np.log1p(np.clip(r,-.95,None)).mean(1); fm=lambda r:np.array([fl(x) for x in r])
for v,nm in enumerate(Wd.DIMS['funding']):
    i=fc==v; ks=np.array([0,.3,.6,.8,1,1.3,1.7]); rr=[lm(c[i]+k*(e[i]-c[i])).mean() for k in ks]; ff=[np.median(fm(c[i]+k*(e[i]-c[i]))) for k in ks]; g=lm(r[i])-np.interp(np.median(fm(r[i])),ff,rr); kk=np.interp(np.median(fm(r[i])),ff,ks); q=lm(r[i])-lm(c[i]+kk*(e[i]-c[i])); m=pd.Series(q).groupby(B['M'][i,0]).mean(); print('development, funding',nm,'S2 gain at equal typical fall %.1f (%.1f)'%(m.mean(),m.sem()),i.sum())
# fixed mixes aimed at both weightings
from scipy.optimize import minimize
wr={1:np.load('/tmp/in/rw_btc_1.npy'),2:np.load('/tmp/in/rw_btc_2.npy')}
def mom(D,w):
    X=D['Y']-D['Y'][:,:,:1]; mu=(w[:,None]*X.mean(1)).sum(0)*365; S=np.zeros((K,K))
    for j in range(0,len(X),50): q=X[j:j+50]; S+=np.einsum('i,itk,itl->kl',w[j:j+50],q,q)/X.shape[1]*365
    return mu,S
m1={k:mom(A,w) for k,w in dict(eq=np.full(len(A['Y']),1/len(A['Y'])),re=wr[1]).items()}; m2={k:mom(B,w) for k,w in dict(eq=np.full(len(B['Y']),1/len(B['Y'])),re=wr[2]).items()}
def gain(v,m): mu,S=m; return 100*(v@mu-(v@S@v/S[iE,iE])**.5*mu[iE])*(S[iE,iE]/(v@S@v))**.5      # points a year at E1's swing
for lam in(0,.25,.5,.75,1):
    f=lambda v:-((1-lam)*gain(v,m1['eq'])+lam*gain(v,m1['re'])); best=min((minimize(f,x0,bounds=[(0,1)]*K,constraints=dict(type='eq',fun=lambda v:v.sum()-1),method='SLSQP') for x0 in(np.full(K,1/K),np.eye(K)[iE]*.7+.3/K,np.eye(K)[4]*.7+.3/K)),key=lambda s:s.fun).x; print('mix learned on bank 1, weight on realistic',lam,{N[i]:round(float(best[i]),2) for i in range(K) if best[i]>.02},'bank 2 gain at equal swing: equal %.1f, realistic %.1f'%(gain(best,m2['eq']),gain(best,m2['re'])))
W=real.btc(); f=1-W['lo']; i=np.flatnonzero(f>.08); print('real crash orders filled',len(i),'of which another filled within the day before',int((np.diff(i)<4).sum())); print(round(time.time()-t0),'s')
