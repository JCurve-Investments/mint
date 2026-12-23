"""Devil's advocate, inv1 numbers rebuilt with own code. Run from /tmp/work/devil1."""
import json, numpy as np, pandas as pd
R='/tmp/e8/raw/'; I=R+'e1/inv2/'; END=pd.Timestamp('2025-07-01'); rng=np.random.default_rng(77)
CC='btc_mvrv own_mvrv addresses hashrate easing liquidity'.split(); FC='oi_growth traders_growth top4 carry easing liquidity'.split()
def ridge(tr,cols,pen=300.):
    X=tr[cols].astype(float).values; mu=np.nanmean(X,0); sd=np.nanstd(X,0,ddof=1)+1e-9
    Z=lambda q:np.nan_to_num(np.clip((q[cols].astype(float).values-mu)/sd,-3,3))
    y=tr.y.values; lo,hi=np.quantile(y,[.1,.9]); t=(y>=hi)*1.-(y<=lo)*1.; z=Z(tr); zc=z-z.mean(0); b=np.linalg.solve(zc.T@zc+pen*np.eye(len(cols)),zc.T@(t-t.mean())); p=z@b; a,s=p.mean(),p.std()
    raw=lambda q:(q[cols].astype(float).values-mu)/sd
    return (lambda q:(Z(q)@b-a)/s),b,raw
def boot(cols,f,L=91,B=4000):
    X=np.asarray(cols); n=X.shape[1]; k=n//L; st=rng.integers(0,n,(B,k)); out=[]          # circular blocks (theirs: not circular)
    C=np.c_[np.zeros(len(X)),np.cumsum(np.c_[X,X[:,:L]],1)]; S=(C[:,st+L]-C[:,st]).sum(2)/(k*L); return f(*S)
def eq(base,new,ppy=365):
    x,y=np.asarray(base,float),np.asarray(new,float); f=lambda a,aa,b,bb:100*ppy*(b*np.sqrt((aa-a*a)/(bb-b*b))-a)
    v=f(x.mean(),(x*x).mean(),y.mean(),(y*y).mean()); s=boot([x,x*x,y,y*y],f); return [round(float(v),2),round(float(s.std()),2)]
sh=lambda x:round(float(np.mean(x)/np.std(x)*365**.5),2)
T=pd.read_parquet(I+'trades.parquet'); assert T.t1.max()<END
best=pd.read_parquet(R+'t3/best.parquet').fillna(0)
O={}
if __name__=='__main__':
    # 1. scores refitted by own ridge
    S={}
    for m,k,cols in (('btc','coin',CC),('gold','other',FC)):
        X=pd.read_parquet(I+f'own_{m}.parquet'); X=X.rename(columns={'s':'theirs'}); s=[]
        for r in range(len(X)):
            q=X.iloc[[r]]; tr=T[(T.kind==k)&(T.t1<pd.Timestamp(f'{q.t0.iloc[0].year}-01-01'))]; s.append(ridge(tr,cols)[0](q)[0])
        X['s']=s; S[m]=X; O['max score difference '+m]=float(np.abs(X.s-X.theirs).max())
    b=best['2019-01-01':]; ix=b.index; w=np.linalg.lstsq(b[['btc','carry','gold']].values,b.best.values,rcond=None)[0]; O['weights']=w.round(3).tolist()
    def mult(X,fn):
        m=pd.Series(1.,ix)
        for r in X.itertuples(): m[(ix>r.t0)&(ix<=r.t1)]=fn(r.s)
        return m
    def account(mb,mg,cost=1.):
        r=b.best.copy()
        for m,c,j,cst in ((mb,b.btc,0,.001),(mg,b.gold,2,.0005)):
            r+=w[j]*c*(m-1)
            r-=cost*cst*w[j]*.5*(m.diff().abs().fillna(0))*(c!=0)         # turnover of the multiplier at average exposure half
        return r
    f=lambda s:np.clip(1+.5*s,0,2); core=lambda s:np.clip(1+.5*max(s,0),1,2)
    mb,mg=mult(S['btc'],f),mult(S['gold'],f); ab,ag=(b.btc!=0),(b.gold!=0); tb,tg=mb[ab].mean(),mg[ag].mean(); O['mean size']=[float(tb),float(tg)]
    cand=account(mb,mg); one=pd.Series(1.,ix); tw=account(one*tb,one*tg); O['twin with constant applied']={}
    O['candidate vs mint 2019']=eq(b.best,cand); O['candidate vs twin']=eq(tw,cand); O['sharpes mint cand twin']=[sh(b.best),sh(cand),sh(tw)]
    cb,cg=mult(S['btc'],core),mult(S['gold'],core); c=account(cb,cg); t2=account(one*cb[ab].mean(),one*cg[ag].mean()); O['core vs mint, vs twin']=[eq(b.best,c),eq(t2,c)]
    z=slice('2021-01-01','2025-05-31'); M=lambda x:(1+x).resample('MS').prod()-1
    pm,cm=M(b.best[z]),M(cand[z]); O['published monthly']=round(float(1200*(cm*pm.std()/cm.std()-pm).mean()),2); O['published window daily']=eq(b.best[z],cand[z]); O['daily vs twin 2021']=eq(tw[z],cand[z])
    # overlap of days: is btc active outside the trade list?
    inn=pd.Series(False,ix)
    for r in S['btc'].itertuples(): inn[(ix>r.t0)&(ix<=r.t1)]=True
    O['btc active days outside listed trades, inside but flat']=[int((ab&~inn).sum()),int((inn&~ab).sum()),int(ab.sum())]
    # part returns include funding/cost? sizes on btc part only
    O['btc only vs twin']=eq(account(one*tb,one),account(mb,one)); O['gold only vs twin']=eq(account(one,one*tg),account(one,mg))
    print(json.dumps(O,indent=0))
