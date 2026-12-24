from core import *
px,_=btc_hourly(); irx=rd('IRX').close.reindex(pd.date_range('2014-01-02','2025-06-30')).ffill()/36500
f=funding(); fd=f.groupby(f.index.normalize()).sum(); k=.03/(fd.mean()*365); print('scale',k)
def show(n,d):
    for a,b in(W1,W2):
        x=d.loc[a:b].total.dropna(); s=stat(x); e=x-irx.reindex(x.index)
        i=pd.date_range(a,b)
        print(f"{n:28s}{a[:4]} {s['cagr']} ar {s['arith']} sh {s['sharpe']} exSh {e.mean()/x.std()*365**.5:.3f} exSh-0.25 {(e.mean()+.0025/365)/x.std()*365**.5:.3f} rf {irx.reindex(i).mean()*36500:.2f} dd {s['mdd']} n {s['days']} mon {monthly(x):.2f} wk {wk(x):.2f} bus252 {bus(x):.2f}")
def monthly(x):m=(1+x).groupby(x.index.to_period('M')).prod()-1; return m.mean()/m.std()*12**.5
def wk(x):m=(1+x).groupby(x.index.to_period('W')).prod()-1; return m.mean()/m.std()*52**.5
def bus(x): return x.mean()/x.std()*252**.5
show('flat start',published(px)); show('flat end',published(px,label='end'))
show('real scaled',published(px,real=fd*k)); show('real unscaled',published(px,real=fd))
g=gold_book(floor=True); show('int floor0',published(px,gold=g))
show('gold brake off',published(px,gold=gold_book(brake=False)))
