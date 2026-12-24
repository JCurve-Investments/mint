from strat import *
def xy(ms,h):
    XX=[];XY=[];n=0;P=len(FN);A=np.zeros((P,P));b=np.zeros(P);
    for m in ms:
        d=get(m);r=np.nan_to_num(d['ret']).astype(float);K,N=r.shape;c=np.vstack([np.zeros(N),np.cumsum(r,0)]);
        k=np.arange(0,K-h,2);y=(c[k+h]-c[k])/d['sig']/h**.5;ok=d['ok'][k]
        yy=np.where(ok,y,np.nan);be=d['beta']/d['sig'];yy-=np.nanmean(yy,1,keepdims=True);bb=np.where(ok,be,np.nan);bb=bb-np.nanmean(bb,1,keepdims=True)
        yy-=bb*(np.nansum(yy*bb,1)/np.nansum(bb*bb,1))[:,None];yy=np.clip(yy,-20,20)
        X=np.nan_to_num(d['X'][k][ok]).astype(float);Y=np.nan_to_num(yy[ok]);A+=X.T@X/len(k);b+=X.T@Y/len(k);n+=1
    return A/n,b/n
def fit(ms,h,lam=.3,use=None):
    A,b=xy(ms,h);P=len(FN);u=np.arange(P) if use is None else np.array([FN.index(q) for q in use]);A=A[np.ix_(u,u)];w=np.zeros(P);w[u]=np.linalg.solve(A+lam*np.trace(A)/len(u)*np.eye(len(u)),b[u]);return w
def alpha(w): return lambda m,d: (np.nan_to_num(d['X'])@w)
def tgt(w,mode='rankiv'): return lambda m,d: weights(d,np.where(d['ok'],np.nan_to_num(d['X'])@w,np.nan),mode)
