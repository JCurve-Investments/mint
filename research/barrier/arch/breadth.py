"""devil no. 4: a break in one currency or in all. python3 breadth.py dev|exam"""
import sys; PH=sys.argv[1]
from drivers import *
a,b=(T('2000-06-01'),T('2013-01-01')) if PH=='dev' else (T('2013-01-01'),T('2025-07-01')); R=[]
G=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c'],filters=[('m','==','GC=F')]); g=G.set_index('date').c; g.index=g.index.astype('datetime64[ns]'); g=g[(g.index<T('2025-07-01'))&(g>0)]; v=np.sqrt((g.pct_change()**2).ewm(halflife=20).mean())
SR={m:(P[m].p,P[m].v) for m in COM}; SR['GC=F']=(g,v)
for m,(p,v) in SR.items():
    p=p[p.index<b]; r=np.log(p).diff().clip(-.25,.25); up=(p>=p.rolling(20).max())&(p.rolling(20).count()==20); new=up&(up.shift(1).rolling(10).sum()==0); q=breadth(p); f=FX.reindex(p.index,method='ffill'); bas=np.log(f).diff().mean(axis=1)          # dollar's rise
    for h in(5,20):
        y=r.rolling(h).sum().shift(-h)/(v*h**.5); yb=(r+bas).rolling(h).sum().shift(-h)/(v*h**.5)
        for d in p.index[new.values]:
            if a<=d<b and q[d]==q[d] and y[d]==y[d]: R.append((m,d,h,q[d],y[d],yb[d]))
R=pd.DataFrame(R,columns=['m','d','h','q','y','yb']); R['hy']=R.d.dt.year*2+(R.d.dt.month>6)
def link(x,y,bk):
    x=(x-x.mean())/x.std(); y=(y-y.mean())/y.std(); s=(x*y).groupby(bk).sum(); return s.sum()/len(x),((s-(x**2).groupby(bk).sum()*(s.sum()/len(x)))**2).sum()**.5/len(x)
for h in(5,20):
    z=R[R.h==h]; 
    for c,l in(('y','dollar result'),('yb','result in the basket of currencies')): print(PH,h,'days',l,'breaks',len(z),'link %+.3f (%.3f)'%link(z.q,z[c],z.hy),'| mean result: breadth under .5 %+.3f (n %d), all 12 %+.3f (n %d)'%(z[c][z.q<.5].mean(),(z.q<.5).sum(),z[c][z.q==1].mean(),(z.q==1).sum()))
    for l,w in(('gold',z.m=='GC=F'),('metals',z.m.isin(['GC=F','SI=F','HG=F','PL=F','PA=F']))): print('    ',l,w.sum(),'link %+.3f (%.3f)'%link(z.q[w],z.y[w],z.hy[w]))
