"""Reconcile the Sharpe needed for 30% a year with a worst fall below 1%.
Made-up normal markets only; no market data read. S x wobble = drift; the three teams differ in drift, horizon and pass mark."""
import numpy as np, csv, sys
rng=np.random.default_rng(7); N=4000; rows=[]
def run(S,yrs,kind,df=None,n=N,steps=1):
    # kind 'makers': 30% added each year without compounding; 'funds': growth ln(1.3), wobble ln(1.3)/S; 'true': yearly mean return over cash 30-4, plus cash
    k=int(252*yrs*steps); P=252*steps
    x=rng.standard_normal((n,k),dtype=np.float32) if df is None else (rng.standard_t(df,(n,k))/np.sqrt(df/(df-2))).astype(np.float32)
    if kind=='makers': m,v=.30,.30/S
    elif kind=='funds': m=np.log(1.3); v=m/S
    elif kind=='cash4': m=np.log(1.3); v=(m-np.log(1.04))/S
    c=np.cumsum(m/P+x*np.float32(v/P**.5),1); c=np.concatenate([np.zeros((n,1),np.float32),c],1)
    d=(np.maximum.accumulate(c,1)-c).max(1); return d if kind=='makers' else 1-np.exp(-d)
def out(lab,S,yrs,kind,df=None,steps=1,n=N):
    d=run(S,yrs,kind,df,n,steps); r=(lab,S,yrs,'fat tails' if df else 'normal',steps,round(100*np.median(d),2),round(100*(d<.01).mean(),1)); rows.append(r); print(*r)
for S in (8,10): out('makers sum',S,3,'makers')
for S in (8,10): out('funds sum',S,3,'funds')
for S in (8,10): out('funds sum',S,5.5,'funds')
for S in (8,10): out('funds sum',S,5.5,'funds',4)
for S in (8,): out('funds sum',S,1,'funds')
for S in (8,): out('funds sum, 10 looks a day',S,3,'funds',None,10,800)
for S in (8,): out('Sharpe above 4% cash',S,3,'cash4')
# Sharpe needed for a given chance, by bisection
def need(yrs,kind,df,q):
    lo,hi=3.,25.
    for _ in range(9):
        m=(lo+hi)/2
        if (run(m,yrs,kind,df,2000)<.01).mean()<q: lo=m
        else: hi=m
    return round((lo+hi)/2,1)
T=[]
for kind in('funds','makers'):
  for yrs in (1,3,5.5,10):
    for df in (None,4):
        T.append((kind,yrs,'fat tails' if df else 'normal',need(yrs,kind,df,.5),need(yrs,kind,df,.9))); print(*T[-1],flush=True)
if __name__=='__main__':
    o=sys.argv[1]
    w=csv.writer(open(o+'/sharpe_cases.csv','w')); w.writerow('case,sharpe,years,days_shape,looks_per_day,typical_worst_fall_pct,chance_below_1pct'.split(',')); w.writerows(rows)
    w=csv.writer(open(o+'/sharpe_needed.csv','w')); w.writerow('growth_rule,years,days_shape,sharpe_for_even_chance,sharpe_for_9_in_10'.split(',')); w.writerows(T)
