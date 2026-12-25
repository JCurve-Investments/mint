"""C7: does the true inflation surprise drift for five sessions? My own drift; their table of surprises (nowcast) is only read in."""
import sys;sys.path[:0]=['/tmp/work/news','/home/user/mint/research/resolve153'];import numpy as np,pandas as pd
from n4 import nowcast
n=nowcast();n=n[n.rel<'2025-06-20'];z=pd.Series(n.z.values,pd.DatetimeIndex(n.rel)).clip(-3,3);z=z[~z.index.duplicated()].dropna();Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet');Y['date']=pd.to_datetime(Y.date)
def go(ms,h=5,learn=True):
    O=[]
    for m in ms:
        p=Y[Y.m==m].set_index('date').adj['2012':];p=p[p>0];r=np.log(p).diff().clip(-.2,.2);s=r.rolling(60).std();x=pd.DataFrame(dict(z=z.reindex(r.index),same=(r/s.shift(1)),y=(r.rolling(h).sum().shift(-h)/(s*h**.5)))).dropna()
        d=np.sign((x.z*x.same).cumsum()) if learn else 1.;x['c']=x.z*d;x['cont']=np.sign(x.same)*x.z.abs();O.append(x.assign(m=m))
    x=pd.concat(O)
    def lk(a):
        u=a/a.std();v=x.y/x.y.std();q=(u*v).groupby(level=0).agg(['sum','size']);e=q['sum'].sum()/q['size'].sum();se=((q['sum']-e*q['size'])**2).sum()**.5/q['size'].sum();return f'{e:+.3f} ({se:.3f})'
    return f'{len(x)} market-days, {x.index.nunique()} dates: surprise in its learned direction {lk(x.c)}; following the day move {lk(x.cont)}'
A="GC=F SI=F PL=F 6E=F 6J=F 6B=F 6A=F ZN=F ZB=F TLT SPY HG=F".split();print('their 12:',go(A));print('3 days:',go(A,3));print('10 days:',go(A,10));print('gold:',go(['GC=F']))
B="ZF=F ZT=F 6C=F 6S=F 6N=F DIA MDY IJR VNQ XLU XLF XLK KRE XHB PA=F CL=F USDCAD=X EURJPY=X".split();print('18 other markets:',go(B))

# why it differs from theirs (-.101): their first 24 dates per market are dropped, ranks are used, volatility from a fast average
def th(ms,burn,rank,start='2013'):
    O=[]
    for m in ms:
        p=Y[Y.m==m].set_index('date').adj[start:];r=p.pct_change(fill_method=None).clip(-.2,.2);v=(r**2).ewm(halflife=20,min_periods=20).mean()**.5;x=pd.DataFrame(dict(z=z.reindex(r.index),same=r/v.shift(1),y=r.rolling(5).sum().shift(-5)/(v*5**.5))).dropna();x['c']=x.z*np.sign((x.z*x.same).cumsum());O.append(x.iloc[burn:])
    x=pd.concat(O);f=(lambda a:a.rank()) if rank else (lambda a:a);u,v=f(x.c),f(x.y);u,v=(u-u.mean())/u.std(),(v-v.mean())/v.std();q=(u*v).groupby(level=0).sum();e=q.sum()/len(x);return f'{e:+.3f} ({((q-e*len(ms))**2).sum()**.5/len(x):.3f}) n {len(x)} dates {x.index.nunique()}'
for burn in (0,12,24,36):
    for rank in (0,1):print('burn',burn,'rank',rank,th(A,burn,rank),'| 18 others',th(B,burn,rank))
from n4 import nowcast as _;print('surprise dates',z.index[0],z.index[-1],len(z))
# theirs starts one session later (days 2 to 6 after the release). Both starts, their 12 and 18 others:
def th2(ms,skip,h=5):
    O=[]
    for m in ms:
        p=Y[Y.m==m].set_index('date').adj['2013':];r=p.pct_change(fill_method=None).clip(-.2,.2);v=(r**2).ewm(halflife=20,min_periods=20).mean()**.5;x=pd.DataFrame(dict(z=z.reindex(r.index),same=r/v.shift(1),y=r.rolling(h).sum().shift(-h-skip)/(v*h**.5))).dropna();x['c']=x.z*np.sign((x.z*x.same).cumsum());O.append(x.iloc[23:])
    x=pd.concat(O);R=[]
    for u,v in ((x.c.rank(),x.y.rank()),(x.c,x.y)):
        u,v=(u-u.mean())/u.std(),(v-v.mean())/v.std();q=(u*v).groupby(level=0).agg(['sum','size']);e=q['sum'].sum()/len(x);R.append((round(float(e),3),round(float(((q['sum']-e*q['size'])**2).sum()**.5/len(x)),3)))
    return f'rank {R[0]} plain {R[1]} dates {x.index.nunique()}'
for skip in (0,1,2):print('skip',skip,'| their 12',th2(A,skip),'| 18 others',th2(B,skip),'| all 30',th2(A+B,skip))
import res;from scipy.optimize import brentq
pr=[(.00988,.0314,1),(.01842,.05725,1),(.02115,.02085,0),(.0083,.00887,0)]
def pl(L,b):w=[1/(s*s+(0 if o else b*b)) for _,s,o in L];m=sum(a*k for (a,_,_),k in zip(L,w))/sum(w);e=sum(w)**-.5;return m,e,m+1.645*e
B0=brentq(lambda b:pl(pr,b)[1]-.0138,.001,.1)
for nm,e in (('none',[]),('theirs',[(-.10117,.04009,0)]),('mine, start next session, 30 markets',[(-.031,.039,0)]),('mine, start a session later, 30 markets',[(-.086,.032,0)])):print('true surprise:',nm,'pooled, error, upper end',[round(x,4) for x in pl(pr+e,B0)],'needed .0269 Bitcoin')
