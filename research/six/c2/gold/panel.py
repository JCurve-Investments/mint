import sys; from lib import *; from lib import _s3
import glob
MK=sorted(os.path.basename(f)[:-8] for f in glob.glob('/tmp/g7/h/*.parquet')); MK=[m for m in MK if m not in('xauusd','xagusd','auxaud')]
COST={**{m:1. for m in MK},**dict(wtiusd=2.,bcousd=2.),**{m:4. for m in('usdsek','usdnok','usdmxn','usdzar','usdsgd','usdpln','usdhuf','usdtry')},'xauusd':2.,'xagusd':4.}
def near(w,k): h=w.have; return h[k:k+5].any()
def run(s,a='2009-01-01',b='2016-12-31'):
    w=world(s,a,b); x=w.P[:,M(16)]; sd=pd.Series(np.r_[np.nan,lg(x[:-1],x[1:])]).rolling(20).std().shift(1).values; R=[]
    for i,d,g,q in _s3(w):
        if i+5>=w.n or not near(w,i*N+q) or not near(w,i*N+q-121) or not sd[i]>0: continue
        e=w.P[i,q]; R.append((s,w.d[i],d,g,lg(e,w.P[i+1,M(16)])*d/sd[i],lg(e,w.P[i+5,M(16)])*d/sd[i],COST[s]/sd[i]))
    return pd.DataFrame(R,columns=['s','t','dir','gen','r1','r5','c'])
def e2(r,t):
    r=np.asarray(r); n=len(r); o=[]
    for f in('D','M'): g=pd.Series(r-r.mean()).groupby(pd.DatetimeIndex(t).to_period(f).__array__()).sum(); o.append(np.sqrt((g**2).sum()*len(g)/(len(g)-1))/n)
    return max(o)
def show(X,nm,smp,log=True):
    sg=np.where(X.gen,1,-1)
    for h in('r1','r5'):
        b=X[h]*sg; m,e=b.mean(),e2(b,X.t); H=X[h][X.gen]; F=X[h][~X.gen]; u=np.where(X.gen,1/X.gen.mean(),-1/(1-X.gen.mean())); dv=X[h]-np.where(X.gen,H.mean(),F.mean()); de=e2(dv*u,X.t)
        s=f'{m:+.4f} ({e:.4f}) net {m-X.c.mean():+.4f} x2 {m-2*X.c.mean():+.4f} | held {H.mean():+.4f} ({e2(H,X.t[X.gen]):.4f}) n{len(H)} failed {F.mean():+.4f} ({e2(F,X.t[~X.gen]):.4f}) n{len(F)} diff {H.mean()-F.mean():+.4f} ({de:.4f})'; print(nm,smp,h,'n',len(b),s)
        if log: open('/home/user/mint/research/six/c2/gold/LEDGER.csv','a').write(f'F13 {h},{smp},{nm},{len(b)},{m:+.4f},{e:.4f},{m-X.c.mean():+.4f},swing units; held less failed {H.mean()-F.mean():+.4f} ({de:.4f})\n')
if __name__=='__main__':
    L=[]
    for s in MK: 
        x=run(s); L.append(x); f=f'/tmp/gi/{s}.npz'; print(s,len(x),round((x.r1*np.where(x.gen,1,-1)).mean(),3),end=' ; ')
    X=pd.concat(L); X.to_parquet('/tmp/gi/panel_dev.parquet'); print(); show(X,'28 markets','dev')
    for s in('xauusd','xagusd'): show(run(s),s,'dev')
