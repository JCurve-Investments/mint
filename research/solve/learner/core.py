"""Markets, engine and scores shared by all designs. Nothing after June 2025."""
import sys,os,pickle,numpy as np,pandas as pd; from numba import njit
sys.dont_write_bytecode=True; P='/home/user/mint/research/doors/panel'; sys.path.append(P); ME='/home/user/mint/research/solve/learner'
END=pd.Timestamp('2025-07-01'); W='/tmp/solve_lrn/'
@njit(cache=True)
def ew(r,L):
    o=np.full(len(r),np.nan); v=np.nan
    for i in range(1,len(r)): v=r[i]**2 if v!=v else L*v+(1-L)*r[i]**2; o[i]=v**.5
    return o
def roll(x,n): return pd.Series(x).rolling(int(n)).mean().values
L5=(20,25,30,35,40)
def signals(p,ppy):
    """B: five wishes (gentler start) and 200-day halving; G: 50 over 200 days. Same as doors/panel"""
    k=ppy/365; r=np.r_[np.nan,p[1:]/p[:-1]-1]; v=ew(r,.5**(1/20)); S=[]
    for L in L5:
        L=max(2,int(round(L*k))); y=np.zeros(len(p)); y[L:]=(p[L:]/p[:-L]-1)/(np.fmax(v[L:],1e-5)*L**.5); y=np.nan_to_num(y); S.append(np.where(y>0,(1+np.clip(y,0,1))/2,0.))
    return r,v,np.array(S),roll(p,int(200*k)),np.where(roll(p,50)>roll(p,200),1.,0.)[None]
@njit(cache=True)
def books(p,F,w0,m,line,brake=.15):
    """mean holding of the books in F (rows = signals). w0: size by swing. line: no-trade band"""
    K,n=F.shape; A=np.zeros(n)
    for a in range(K):
        e=k=1.; h=0.; pb=pl=False
        for i in range(n):
            if i: e*=1+h*(p[i]/p[i-1]-1); k=max(k,e)
            b=e<(1-brake)*k; lo=bool(m[i]==m[i] and p[i]<m[i]); w=0.
            if F[a,i]>0 and w0[i]==w0[i]: w=min(w0[i]*F[a,i]*(.5 if b else 1.)*(.5 if lo else 1.),.85)
            if abs(w-h)>line or (w==0 and h>0) or (lo!=pl and w!=h) or (w>0 and (h==0 or b!=pb)): h=w
            pb=b; pl=lo; A[i]+=h/K
    return A
def target(v,ppy): return .7*pd.Series(np.fmax(v*ppy**.5,1e-4)).expanding(60).median().values   # a year
def clean(s,kind):
    """frame with c (close or adjusted close), h, l (as ratio to close); drops bad rows, zeroes absurd moves"""
    s=s[~s.index.duplicated()].sort_index(); s=s[s.c>0]; c=s.c.values.astype(float); r=np.r_[0.,c[1:]/c[:-1]-1]; lim=4. if kind=='coin' else .2 if kind=='fx' else .6; bad=np.abs(r)>lim; r=np.where(bad,0.,r); p=c[0]*np.cumprod(1+r)
    hh,ll=s.h.values.astype(float),s.l.values.astype(float); cc=s.cc.values.astype(float); ok=(hh>=cc*.9999)&(ll<=cc*1.0001)&(hh>ll)&(ll>0)&~bad; rg=np.where(ok,np.log(np.where(ok,hh,2)/np.where(ok,ll,1))**2/(4*np.log(2)),np.nan)
    still=pd.Series(np.abs(np.r_[0,np.diff(c)])<1e-12).rolling(250,min_periods=20).mean().fillna(0).values>.15
    return s.index,p,rg,still
def dev():
    f=W+'dev.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    import pan; O=pan.load(); y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','h','l','c']); y['date']=pd.to_datetime(y.date).values.astype('datetime64[ns]'); y=y[y.date<END]; Y={m:g.set_index('date') for m,g in y.groupby('m',observed=True)}; c=pd.read_parquet('/tmp/core/income/coins.parquet',columns=['s','date','h','l','c']); c=c[pd.to_datetime(c.date)<END]; C={m:g.set_index('date') for m,g in c.groupby('s')}; R={}
    for m,(kd,ppy,ix,p,ex,cost) in O.items():
        g=(C if kd=='coin' else Y)[m]; g=g[~g.index.duplicated()].reindex(ix); h,l,cc=[g[z].values.astype(float) for z in 'hlc']; ok=(h>=cc*.9999)&(l<=cc*1.0001)&(h>l)&(l>0); rg=np.where(ok,np.log(np.where(ok,h,2)/np.where(ok,l,1))**2/(4*np.log(2)),np.nan); R[m]=dict(kind=kd,ppy=ppy,ix=ix,p=p,ex=ex,cost=cost,rg=rg,still=np.zeros(len(p),bool))
    pickle.dump(R,open(f,'wb')); return R
FAM=('share','fund','futfx','coin')
def half(ix): return ((ix.year-1920)*2+(ix.month>6)).values.astype(np.int64)
NH=212
if __name__=='__main__': R=dev(); print(len(R),pd.Series([v['kind'] for v in R.values()]).value_counts().to_dict(),'range known',np.mean([np.isfinite(v['rg']).mean() for v in R.values()]).round(3))
