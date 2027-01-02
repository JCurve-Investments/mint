"""usage: p4.py check | run. 'check' uses no price."""
import sys,os,glob;sys.path.insert(0,'/home/user/mint/research/solve/who2')
from lib import *
def orders(f):
    z=np.load(f);t,v,s_=z['t'],z['v'],z['s']
    if len(t)==0: return None
    new=np.r_[True,(np.diff(t)>.002)|(np.diff(s_)!=0)];g=np.cumsum(new)-1;return np.bincount(g,v),s_[new]
def table(U='BTC-USD'):
    c=f'/tmp/who2/{U}.pkl'
    F=sorted(glob.glob(f'/tmp/who2/cb_{U}/c*.npz'),key=lambda f:int(os.path.basename(f)[1:-4]));D={}
    for f in F:
        k=int(os.path.basename(f)[1:-4]);o=orders(f)
        if o is not None: D.setdefault(k//6,[]).append((k,)+o)
    days=sorted(D);rows=[];hist=[]
    for d in days:
        past=[x for e,x in hist if e>=d-30]
        r=dict(d=d,pages=len(D[d]))
        if len(past)>=15:
            q95,q75=np.quantile(np.concatenate(past),[.95,.75]);r.update(q95=q95,q75=q75)
            for h in(0,1):
                P=[o for i,o in enumerate(D[d]) if (o[0]//1)%2==h]
                for nm,fn in(('L',lambda v:v>=q95),('S',lambda v:v<q75),('A',lambda v:v>=0)):
                    b=sum(((o[2]>0)&fn(o[1])).sum() for o in P);a=sum(fn(o[1]).sum() for o in P);r[f'{nm}n{h}']=b*2-a;r[f'{nm}d{h}']=a
        hist.append((d,np.concatenate([o[1] for o in D[d]])));hist=[x for x in hist if x[0]>=d-30];rows.append(r)
    T=pd.DataFrame(rows);T.index=pd.to_datetime(T.d,unit='D');return T.reindex(pd.date_range(T.index[0],'2025-06-29'))
zz=lambda q:(q-q.rolling(365,min_periods=300).mean())/q.rolling(365,min_periods=300).std()
def I(T,n,hs=(0,1),k=7): a=sum(T[f'{n}n{h}'] for h in hs).rolling(k,min_periods=max(1,k-2)).sum();b=sum(T[f'{n}d{h}'] for h in hs).rolling(k,min_periods=max(1,k-2)).sum();return a/b.where(b>0)
def L(T,hs=(0,1),k=7): return (zz(I(T,'L',hs,k))-zz(I(T,'S',hs,k))).clip(-3,3)
def check(T):
    print('days',T.pages.notna().sum(),'pages',T.pages.sum(),'orders a day',(T.Ad0+T.Ad1).median(),'large',(T.Ld0+T.Ld1).median())
    print(T.groupby(T.index.year)[['pages','q95','q75']].median().round(3).T.to_string())
    for nm,f in(('clue L',lambda h:L(T,h)),('large',lambda h:zz(I(T,'L',h))),('small',lambda h:zz(I(T,'S',h))),('all',lambda h:zz(I(T,'A',h)))):
        a=pd.concat([f((0,)),f((1,))],axis=1).dropna();r=a.corr('spearman').iloc[0,1];print(nm,'agreement of two half samples',round(r,2),'true link is seen times',round(np.sqrt(max(2*r/(1+r),0)),2),{y:round(a.loc[str(y)].corr('spearman').iloc[0,1],2) for y in range(2016,2026)})
def run(T,U='btc'):
    p=cm(U).PriceUSD;W=world(p);y=fwd(p);x=L(T).shift(1)
    for n,a,b in(('T1 all years','2016','2025-06-30'),('to 2020','2016','2020'),('2021 on','2021','2025-06-30')): print(n,s(link(x,y,W,a,b)))
    print('-- shown');z='2016'
    for n,q in(('large alone',zz(I(T,'L')).shift(1)),('small alone',zz(I(T,'S')).shift(1)),('all orders',zz(I(T,'A')).shift(1)),('a day later',x.shift(1)),('sum of 20 days',L(T,k=20).shift(1))): print(n,s(link(q,y,W,z)))
    for h in(1,20): print('next',h,'days',s(link(x,fwd(p,h),W,z)))
    print('raw',s(link(x,y,None,z)));d=pd.concat([x,W],axis=1).loc['2016':].dropna();print('fact with what price shows',d.corr('spearman').iloc[0,1:].round(2).to_dict())
    return x
if __name__=='__main__':
    T=table();check(T)
    if sys.argv[1]=='run': run(T).to_csv('/home/user/mint/research/solve/who2/tape_daily.csv')
