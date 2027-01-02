"""shown: clues as their own long/short books, and parts of the sister pool"""
import sys; sys.path.insert(0,'/home/user/mint/research/doors/facts'); from worth import *; from pool import sister; print('=====')
def bk(u,c,cost=.0005,lag=1):
    r=np.log(c).diff(); v=r.rolling(60,min_periods=40).std()*252**.5; r1=(c.shift(-1)/c-1).fillna(0); w=(.10/v*u.clip(-1.5,1.5)).clip(-1.5,1.5).shift(lag).fillna(0); return r1*w-(w.diff().abs().fillna(0))*cost
def sr(x,n=1000):
    x=x.dropna(); k=x.index.year*4+x.index.quarter; q=np.unique(k); J=[x.values[k==z] for z in q]; R=np.random.default_rng(1); f=lambda a:a.mean()/a.std()*252**.5; return f(x.values),np.std([f(np.concatenate([J[i] for i in R.integers(0,len(q),len(q))])) for _ in range(n)])
e1=pd.Series(book(pos,.0005),g.index); m=pd.Series(.5*e1.values+.5*btc(g.index),g.index)['2015-10-01':]
def rep(n,f,a,b='2025-06-27'):
    x=f(.0005)[a:b]; y=f(.001)[a:b]; d=f(.0005,2)[a:b]; h=x.index[len(x)//2]; s=sr(x); q=pd.concat([m,x],axis=1).dropna(); q.columns=['m','x']; z=q.m+q.x*(q.m.std()/q.x.std())*.25; X,Y_=q.m.values,z.values; print(f'{n}: reward {s[0]:+.2f} ({s[1]:.2f}) double cost {sr(y,10)[0]:+.2f} a day later {sr(d,10)[0]:+.2f} halves {sr(x[:h],10)[0]:+.2f} {sr(x[h:],10)[0]:+.2f} | link with E1 {x.corr(e1.reindex(x.index)):+.2f} with MINT {q.m.corr(q.x):+.2f} | beside MINT from Oct 2015, a quarter of its swing, gain at equal swing {stat(X,Y_)[0]:+.2f} ({err(X,Y_,q.index,500):.2f}) | 20 Feb to 23 Mar 2020 {100*x["2020-02-20":"2020-03-23"].sum():+.1f}%',flush=True); return x
G=Y('GLD').close; A='2007-01-01'
S_={}
for f,mm in(('SLV','SI'),('PPLT','PL'),('PALL','PA')): q=sister(f,mm); S_[f]=(scale(q.mean(axis=1).where(q.notna().sum(axis=1)>=4)),Y(f).close); print(f,{k:round(rc(*frame(q[k],Y(f).close)[['u','y']].values.T),3) for k in q})
x=rep('F5 gold',lambda c,l=1:bk(scale(u5),G,c,l),A)
def sis(c,l=1): return pd.DataFrame({k:bk(u,p,c,l) for k,(u,p) in S_.items()})['2007':].mean(axis=1)
y=rep('F5 sister metals',sis,A); z4=rep('F4 local funds on gold',lambda c,l=1:bk(cen(C['LOCAL']),G,c,l),'2011-01-01','2025-03-14')
def jap(c,l=1): return pd.DataFrame({'g':bk(cen(C['loc 1540.T']),G,c,l),'s':bk(cen(C['locS 1542.T']),Y('SLV').close,c,l)})['2012':].mean(axis=1)
rep('Japan gold+silver trusts (picked after)',jap,'2012-01-01','2025-03-14')
pd.DataFrame(dict(f5_gold=x,f5_sister=y,f4=z4)).round(7).to_csv(ME+'books_daily.csv',index_label='t')
