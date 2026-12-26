"""Part 2: six targets, one money rule. Functions plus the confirmatory run."""
import sys,json,numpy as np,pandas as pd; sys.path.insert(0,'/home/user/w/r/research/grand/learn'); import lib
R='/home/user/w/run/learn/'; TG=['T1 direction','T2 scaled return','T3 net return','T4 trade pays','T5 up minus down','T6 continuation']; PY=252/21
def load(n='main'): z=pd.read_pickle(R+f'panel_{n}.pkl'); assert z['end'].max()<pd.Timestamp('2025-07-01'); z['y']=z['ret']/z['v']; return z
def view(z,ver,X=None):
    """clues, outcome in volatility units, trend sign. Version B: factor out of the outcome, clues relative to the period average."""
    X=z['X'] if X is None else X; y=z['y']; ok=np.isfinite(y)&np.isfinite(X).all(2)
    if ver=='B': y=y-z['B']*z['fac'][:,None]; X=X-np.nanmean(np.where(ok[...,None],X,np.nan),1,keepdims=True)
    return np.where(ok[...,None],X,0.),np.where(ok,y,np.nan),ok
def ridge(X,y,pen,q=None):
    n,k=X.shape; D=np.eye(k); D[-1,-1]=0; b=np.linalg.solve(X.T@X+pen*n*D,X.T@y)
    if q:
        for _ in range(25):
            e=y-X@b; w=np.where(e<0,1-q,q)/np.maximum(abs(e),.05); b=np.linalg.solve((X*w[:,None]).T@X+pen*w.sum()*D,X.T@(w*y))
    return lambda Z:Z@b
def tree(X,y,pen,q=None):
    from sklearn.ensemble import HistGradientBoostingRegressor as G
    m=G(loss='quantile' if q else 'squared_error',quantile=q,max_depth=3,max_iter=100,learning_rate=.05,min_samples_leaf=500,early_stopping=False,random_state=0).fit(X[:,:-1],y); return lambda Z:m.predict(Z[:,:-1])
def forecasts(z,ver='B',learner='ridge',swap=False,pen=.05,X=None,which=range(6),y=None):
    """standardised forecasts [T,N] of every target on judged markets and years."""
    X,yy,ok=view(z,ver,X); y=yy if y is None else np.where(ok,y,np.nan); T,N,K=X.shape; tr=z['train']^swap; te=~tr
    s=np.sign(X[...,1]); s[s==0]=1; one=np.ones((T,N,1)); turn=np.r_[[1]*6,np.zeros(K-6)].astype(bool); XT=np.where(turn,X*s[...,None],X); XX,XT=np.concatenate([X,one],2),np.concatenate([XT,one],2)
    r=y*z['v']; c2=2*z['cost']; lab={0:np.sign(y),1:np.clip(y,-3,3),2:np.sign(r)*np.maximum(abs(r)-c2,0),3:(s*r-c2>0)-.5,4:np.clip(y,-3,3),5:np.clip(s*y,-3,3)}
    yrs=z['date'].year.values; fits=[t for t in range(1,T) if yrs[t]>=2005 and yrs[t]!=yrs[t-1]]
    if learner=='tree': fits=fits[::3]
    fn=ridge if learner=='ridge' else tree; F=np.full((6,T,N),np.nan)
    for i,t in enumerate(fits):
        e=fits[i+1] if i+1<len(fits) else T; a=ok[:t-1]&tr; b=ok[t:e]&te          # period t-1 ends one session after day t: left out
        for j in which:
            Q=XT if j in (3,5) else XX; A,l,Z=Q[:t-1][a],lab[j][:t-1][a],Q[t:e][b]
            if j==4: f1,f2=fn(A,l,pen,.9),fn(A,l,pen,.1); f=lambda q:f1(q)+f2(q)
            else: f=fn(A,l,pen)
            g=f(Z)/np.sqrt(np.mean(f(A)**2)); G=np.full((e-t,N),np.nan); G[b]=g*(s[t:e][b] if j in (3,5) else 1); F[j,t:e]=G
    return F,y,ok&te&(yrs>=2005)[:,None],s,fits[0]
def rule(F,ab=.5): return np.where(np.abs(np.nan_to_num(F))<ab,0,np.clip(np.nan_to_num(F),-2,2))
def pay(z,p,y,live,ver,cm=1.):
    """mean pay per market in volatility units, net; version B also pays for the hedge basket."""
    p=np.where(live,p,0.); w=p/np.where(np.isfinite(z['v']),z['v'],1.); n=np.maximum(live.sum(1),1); x=(p*np.where(live,y,0)).sum(1)-cm*(np.abs(np.diff(w,axis=0,prepend=0))*z['cost']).sum(1)
    if ver=='B': u=np.nansum(1/z['v'],1)/np.maximum(np.nansum(z['B'],1),1e-9)*np.nansum(p*np.nan_to_num(z['B']),1); x=x-cm*.0005*np.abs(np.diff(u,prepend=0))
    return x/n
g0=lambda n,B=4000,L=3:(np.random.default_rng(5).integers(0,n-L+1,(B,n//L))[...,None]+np.arange(L)).reshape(B,-1)
sr=lambda x,ax=-1:x.mean(ax)/np.maximum(x.std(ax),1e-12)*PY**.5
def stats(x):
    b=sr(x[g0(len(x))]); from scipy.stats import norm; v=sr(x); return dict(sharpe=round(float(v),3),se=round(float(b.std()),3),p=round(float(norm.sf(v/b.std())),4))
def diff(x,y):
    from scipy.stats import norm; i=g0(len(x)); v=sr(x)-sr(y); d=sr(x[i])-sr(y[i]); s=d.std(); return dict(gap=round(float(v),3),se=round(float(s),3),p=round(float(norm.sf(v/s)),4),lo=round(float(v-1.645*s),3),hi=round(float(v+1.645*s),3)),d-v,v
def link(F,y,live):
    a,b=np.where(live,F,0),np.where(live,np.clip(y,-3,3),0); a,b=np.nan_to_num(a),np.nan_to_num(b); i=g0(len(a)); S=[(a*b).sum(1),(a*a).sum(1),(b*b).sum(1)]; f=lambda q:q[0]/np.sqrt(q[1]*q[2]); return round(float(f([s.sum() for s in S])),4),round(float(f([s[i].sum(1) for s in S]).std()),4)
def books(z,ver='B',ab=.5,cm=1.,**k):
    F,y,live,s,t0=forecasts(z,ver,**k); P=[rule(f,ab) for f in F]; o={n:pay(z,p,y,live,ver,cm)[t0:] for n,p in zip(TG,P)}
    o['average']=pay(z,np.mean(P,0),y,live,ver,cm)[t0:]; o['always long']=pay(z,live*1.,y,live,ver,cm)[t0:]; o['21-session trend']=pay(z,s,y,live,ver,cm)[t0:]; o['perfect']=pay(z,np.sign(np.nan_to_num(y)),y,live,ver,cm)[t0:]
    return o,{n:link(f[t0:],y[t0:],live[t0:]) for n,f in zip(TG,F)}
def L1(o):
    from scipy.stats import norm; r={}; Z=[]; D=[]
    for n in TG:
        if n==TG[3]: continue
        d,b,v=diff(o[n],o[TG[3]]); r[n]=d; Z.append(v/b.std()); D.append((b-b.mean())/b.std())
    r['best_t']=round(float(max(Z)),2); r['p_family']=round(float((np.max(D,0)>=max(Z)).mean()),4); return r
def summary(o,l): return dict(books={k:stats(v) for k,v in o.items()},links=l,L1=L1(o),vs_long=diff(o['average'],o['always long'])[0],vs_trend=diff(o['average'],o['21-session trend'])[0])
def show(n,r): print(n,'|',' '.join(f"{k[:5]}{v['sharpe']:+.2f}({v['se']:.2f})" for k,v in r['books'].items()),'| links',[v[0] for v in r['links'].values()],'| L1 best t',r['L1']['best_t'],'p',r['L1']['p_family'],'| L2 p',r['books']['average']['p'],flush=True)
if __name__=='__main__':
    z=load(); out={}
    if sys.argv[1]=='fake':                                # real clues, made-up outcomes: none, then a planted clue in the 63-session move
        for ver in 'B':
            for d in (0,0,0,.05):
                g=np.random.default_rng(int(1e3*d)+len(out)); y=(g.standard_t(5,z['y'].shape)*.775); X,_,ok=view(z,ver); y=y+d*X[...,2]
                r=summary(*books(z,ver,y=y)); out[len(out)]=r; show(f'fake {ver} {d}',r)
    if sys.argv[1]=='main':
        r=summary(*books(z)); show('B ridge',r); print(json.dumps(r['L1'])); json.dump(r,open(R+'main.json','w'),indent=1)
