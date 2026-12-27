"""Rank of every filled order among all live orders at that minute, by several measures known two minutes earlier. Ties are broken against us (last place among equals). usage: capital.py b|o|a [depth]"""
from base import *
import evt2,warnings;warnings.filterwarnings('ignore')
def roll(x,n): c=np.cumsum(np.r_[0,x]);i=np.arange(len(x));return (c[i+1]-c[np.maximum(i+1-n,0)])/np.minimum(i+1,n)
def shift(x,n): return np.r_[np.full(n,x[0]),x[:-n]]
def keys(z,br,depth=.08):
    P,_,_=order(z,br,1,depth=depth);cf=ff(z[:,3]);lr=np.r_[0,np.diff(np.log(cf))];q=shift(cf,2);d=P/q-1        # d: how far the order lies below the price two minutes ago (negative)
    s60=np.sqrt(shift(roll(lr**2,60),2))+1e-5;s1d=np.sqrt(shift(roll(lr**2,1440),2))+1e-5;f15=q/shift(cf,17)-1;f60=q/shift(cf,62)-1
    L=np.isfinite(P);return {n:np.where(L,v,np.nan).astype('f4') for n,v in dict(near=d-1e-3*f15,nears=d/s60,neard=d/s1d,fall15=-f15,fall60=-f60,vol60=s60).items()}
def rank_events(e,Z,S,t0,br,depth=.08):
    ix={s:i for i,s in enumerate(S)};t=((e.ts.values-t0)//60000).astype(int);i=np.array([ix[s] for s in e.sym]);M=None
    for a in range(len(S)):
        if np.isfinite(Z[a,:,3]).sum()<30: continue
        k_=keys(Z[a],br,depth)
        if M is None: M={n:np.full((len(S),len(t)),np.nan,'f4') for n in k_}
        for n,v in k_.items(): M[n][a]=v[t]
    e=e.copy();e['live']=np.isfinite(M['near']).sum(0);j=np.arange(len(t))
    for n,v in M.items(): e[n]=(v>=v[i,j]).sum(0)       # rank 1 = best; equals count against us
    return e
if __name__=='__main__':
    k=sys.argv[1];dep=float(sys.argv[2]) if len(sys.argv)>2 else .08;X=[];E=pd.read_parquet(R3+f'ev2/{k}_{dep:.2f}.parquet',columns=['sym','ts','raw','g','nset','m','tx','rank','ref','e'])
    for m in sorted(E.m.unique()):
        S,Z,t0,a,b=evt2.load3(k,m);br,bc=evt2.gate_full(k,m,t0,Z.shape[1]);X.append(rank_events(E[E.m==m],Z,S,t0,br,dep))
    r=pd.concat(X);r.to_parquet(R3+f'cap_{k}_{dep:.2f}.parquet');print(k,len(r),{n:r[n].quantile([.25,.5,.75]).tolist() for n in('near','nears','neard','fall15','fall60','vol60')})
