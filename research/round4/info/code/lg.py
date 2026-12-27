"""Chance of a big loss: logistic lines refitted every quarter on the past only, and the value of adding clues."""
from com import *
def fit(X,y,lam=5.):
    X=np.c_[np.ones(len(X)),X];w=np.zeros(X.shape[1]);p0=np.clip(y.mean(),1e-4,.99);w[0]=np.log(p0/(1-p0));R=lam*np.eye(len(w));R[0,0]=1e-6
    for _ in range(12):
        p=1/(1+np.exp(-X@w));H=(X*(p*(1-p))[:,None]).T@X+R;d=np.linalg.solve(H,X.T@(y-p)-R@w);w+=d
        if abs(d).max()<1e-6: break
    return w
def walk(x,cols,y,first,gap):
    """x sorted by day index 'd'; quarterly refit; rows whose outcome is not yet known are left out (gap days)"""
    q=(x.d//91).values;Y=x[y].values.astype(float);V=x[cols].values.astype(float);P=np.full(len(x),np.nan);W={}
    for k in np.unique(q[x.d.values>=first]):
        te=q==k;tr=x.d.values<k*91-gap
        if Y[tr].sum()<30: continue
        m,s=V[tr].mean(0),V[tr].std(0)+1e-12;w=fit(np.clip((V[tr]-m)/s,-4,4),Y[tr]);P[te]=1/(1+np.exp(-np.c_[np.ones(te.sum()),np.clip((V[te]-m)/s,-4,4)]@w));W[int(k)]=w[1:]
    return P,W
def ll(p,y): p=np.clip(p,1e-6,1-1e-6);return -(y*np.log(p)+(1-y)*np.log(1-p))
def auc(p,y): r=pd.Series(p).rank().values;n=y.sum();return (r[y>0].sum()-n*(n+1)/2)/(n*(len(y)-n))
def compare(x,b,c,y,first,gap,blk=7):
    P0,_=walk(x,b,y,first,gap);P1,W=walk(x,b+c,y,first,gap);ok=np.isfinite(P0)&np.isfinite(P1);Y=x[y].values.astype(float);d=(ll(P0,Y)-ll(P1,Y))[ok];g=x.d.values[ok]//blk
    X=np.zeros((ok.sum(),0));m,s,t,n,k=cl(X,d,g);R0=float(ll(np.full(ok.sum(),Y[ok].mean()),Y[ok]).mean());
    return dict(gain_pct=100*float(m[0])/ll(P0,Y)[ok].mean(),err_pct=100*float(s[0])/ll(P0,Y)[ok].mean(),t=float(t[0]),rows=int(n),blocks=int(k),losses=int(Y[ok].sum()),loss_days=int(pd.Series(x.d.values[ok][Y[ok]>0]).nunique()),base_rate=float(Y[ok].mean()),auc_base=float(auc(P0[ok],Y[ok])),auc_with=float(auc(P1[ok],Y[ok])),last_weights={a:round(float(v),3) for a,v in zip(b+c,W[max(W)])}),P0,P1
def book(x,P,ret,cut=.8,cost=.001):
    """x rows are open trends; half size when P is over the 80% point of the last year's own chances. Daily pay of equal-risk positions."""
    lim=pd.Series(P,x.index).groupby(x.d).quantile(cut).rolling(365,min_periods=60).median().shift(1);s=np.where(P>lim.reindex(x.d).values,.5,1.);s=np.where(np.isfinite(P),s,np.nan);q=x.assign(sz=s,w=s*x[ret]/x.sdu);q=q[np.isfinite(q.w)].sort_values(['s','d']);q['ds']=q.groupby('s').sz.diff().abs().fillna(0);q['w']-=q.ds*cost/q.sdu
    return q.groupby('d').w.mean(),float(q.sz.mean())
def money(x,P0,P1,ret,cost=.001):
    a,sa=book(x,P1,ret,cost=cost);b,sb=book(x,P0,ret,cost=cost);c=(x[ret]/x.sdu)[np.isfinite(P0)].groupby(x.d[np.isfinite(P0)]).mean();q=pd.concat([a,b,c],axis=1,keys=list('abc')).dropna();q=q/q.std()*.1/365**.5;yr=len(q)/365.25 if len(q)/(q.index.max()-q.index.min()+1)>.9 else (q.index.max()-q.index.min())/365.25;n=len(q)/yr;q=q*(365/n)**.5
    def pt(u,v): d=(u-v).values;B=np.add.reduceat(d,np.arange(0,len(d),63));return [float(d.sum()/yr*100),float(B.std()*len(B)**.5/yr*100)]
    return dict(with_clue_less_baseline=pt(q.a,q.b),with_clue_less_constant=pt(q.a,q.c),baseline_less_constant=pt(q.b,q.c),average_size=[sa,sb],years=yr)
