"""how often a generated world resembles a real three-year stretch: weights from a classifier (generated against 421 real markets) on scale-free summaries"""
from spec import *; import cond,real,matrix,os
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler,PolynomialFeatures
from sklearn.pipeline import make_pipeline
def summ(p,n):
    """p daily prices, n days a quarter; whole stretch"""
    r=np.diff(np.log(p)); T=len(r)//n*n; x=r[:T].reshape(-1,n); s=np.maximum(x.std(1),1e-9); z=x.sum(1)/(s*n**.5); S=r.std(); m=x-x.mean(1,keepdims=True); k=5; c=np.cumsum(np.c_[np.zeros(len(x)),m],1); vr=((c[:,k:]-c[:,:-k])**2).mean(1)/(k*m.var(1)+1e-18); a=np.corrcoef(z[1:],z[:-1])[0,1] if z.std()>0 else 0; q=np.abs(r); vc=np.corrcoef(q[20:],pd.Series(q).rolling(20).mean().values[19:-1])[0,1]
    return [np.abs(z).mean(),z.mean(),abs(z.mean()),np.log(vr.mean()),vr.std(),np.log(np.abs(r).max()/S),((r/S)**4).mean()**.25,np.log(s.max()/s.min()),np.nan_to_num(a),vc,r.sum()/(S*len(r)**.5)]
def pool(n=63,L=756):      # futures and currencies only: shares and funds that still exist all rose, which would favour holding
    f='/tmp/in/pool_summ.npy'
    if os.path.exists(f): return np.load(f)
    O=[]
    y=real.panel(); y=y[y.m.str.contains('=F|=X')&~y.m.isin(['ZT=F'])]
    for m,g in y.groupby('m'):
        c=g.sort_values('date').c.dropna().values; c=c[c>0]
        for a in range(0,len(c)-L-1,L//4):
            q=c[a:a+L+1]; r=np.abs(np.diff(np.log(q)))
            if (r==0).mean()<.1 and r.max()<.7: O.append(summ(q,n))
    np.save(f,O); return np.array(O)
def weights_(a,Q):
    n=91 if a=='btc' else 63; X=np.array([summ(q,n) for q in Q]); P=pool(); A=np.r_[X,P]; ok=np.isfinite(A).all(1); y=np.r_[np.zeros(len(X)),np.ones(len(P))]; A=np.nan_to_num(np.clip(A,-20,20)); M=make_pipeline(StandardScaler(),PolynomialFeatures(2),StandardScaler(),LogisticRegression(C=.05,max_iter=2000)).fit(A,y); p=M.predict_proba(A[:len(X)])[:,1]; w=p/(1-p); w=np.minimum(w,np.quantile(w,.985)); return w/w.sum(),X,P
if __name__=='__main__':
    import runw
    for a in('btc','gold'):
        for b in(1,2):
            D=matrix.load(a,b); w,X,P=weights_(a,D['Q']); np.save(f'/tmp/in/rw_{a}_{b}.npy',w); print(a,b,'worlds',len(w),'effective',round(1/(w**2).sum())); 
            if b==1:
                print(' summary mean generated / weighted / real',np.c_[X.mean(0),w@X,P.mean(0)].round(2).tolist()); N=runw.SP(a); Y=np.log1p(np.clip(D['Y'],-.95,None)).mean(1)*YR[a]*100; print(pd.DataFrame(dict(equal=Y.mean(0),realistic=w@Y),N).round(1).T.to_string())
                R=np.array(D['M'][:,0]); import worlds as Wd; rc=Wd.recipes(a,extra=220); dm=Wd.dims(a)
                for j,(d,l) in enumerate(dm.items()): lv=np.array([rc[i][j] for i in R]); print('  ',d,{nm:round(float(w[lv==x].sum()),2) for x,nm in enumerate(l)})
