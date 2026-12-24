from core import *
px,_=btc_hourly(); d,B=published(px,parts=True); G=gold_book()
f=funding(); fd=f.groupby(f.index.normalize()).sum(); k=.03/(fd.mean()*365); ds=published(px,real=fd*k)
g6=pd.date_range('2015-12-01','2025-06-30 18:00',freq='6h'); p6=px.reindex(g6); W=pd.concat([b.w.reindex(g6).ffill() for b in B],axis=1).mean(axis=1)
C=sum(b.cost.reindex(g6).fillna(0) for b in B)/4
fwd=W*(p6.shift(-1)/p6-1)-C                      # keyed by interval start
def cut(o): return fwd.groupby((g6-pd.Timedelta(hours=o)).normalize()).sum()
b=pd.concat([x.net.rename(i).set_axis(x.index.normalize()) for i,x in enumerate(B)],axis=1)
def lab(H0): # stagger label: book hour>=H0 ends on d, other start
    return sum((b[i].shift(1) if i*6>=H0 else b[i]) for i in range(4))/4
for n,x in[(f'cut{o}',cut(o)) for o in(-6,-12,-18,0,6,12)]+[(f'lab{h}',lab(h)) for h in(6,12,18)]:
  for gn,g in(('g',G.net),('g-1',G.net.shift(-1)),('g+1',G.net.shift(1))):
    out=[]
    for w in(W1,W2):
        c=ds.carry if n!='x' else 0; s=stat((.5*(x+c+g)).loc[w[0]:w[1]]); out+=[float(s['cagr']),float(s['sharpe']),float(s['mdd'])]
    print(n,gn,out)
