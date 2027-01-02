from lib import *
r=pd.read_csv('my_flows.csv',index_col=0,parse_dates=True).reindex(P.index)
S=lambda p,b=(0,1,2):r[[p+str(x) for x in b]].sum(axis=1)
g=np.random.default_rng(5);IDX=P.index[(P.index>='2013-01-01')]
def ev(days,name):
    o=[]
    for h in(1,5,20):
        R=ret(h)*100
        R=R[IDX].dropna();ym=R.groupby(R.index.year).mean();a=(R-R.index.year.map(ym).values)
        k=[x for x in days if x in a.index];v=a[k].mean()
        yr=pd.Series(k).dt.year.value_counts();N=np.zeros(2000)
        for y,c in yr.items(): N+=g.choice(a[a.index.year==y].values,(2000,c)).sum(1)
        N/=len(k);o.append(f'{h}d {v:+.2f} ({N.std():.2f}) raw {R[k].mean():+.2f} up {(R[k]>0).mean():.0%}')
    print(f'{name:34s} n={len(days)}',' | '.join(o))
def top(x,n=40,gap=10):
    x=x[IDX].sort_values(ascending=False);p=[]
    for d in x.index:
        if all(abs((d-q).days)>=gap for q in p): p.append(d)
        if len(p)==n: break
    return p
def causal(x,gap=10):
    m=x.shift(1).rolling(365,min_periods=300).max();p=[]
    for d in x.index[(x>m)&(x.index>='2013-01-01')]:
        if not p or (d-p[-1]).days>=gap: p.append(d)
    return p
for nm,b in(('1y+',(0,1,2)),('3y+',(1,2)),('5y+',(2,))):
    for k in('tot','del','mov'):
        x=S(k,b)/sup;nx=pd.Timedelta(days=1);hi=P.index[-1]
        # day known = index day; entry one day later
        for lab,ds in((f'{nm} {k} top40',top(x)),(f'{nm} {k} new 1-year high',causal(x))):
            ev([d+nx for d in ds if d+nx<=hi],lab)
