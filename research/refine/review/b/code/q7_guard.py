"""Q7: one false print without a guard, and the proposed guard (median of three venues, 2% alarm, memory rebuilt from the medians), simulated. Holdings from the seen price, profit from the true one."""
from lib import *
M=D.real(); t6=pd.DatetimeIndex(M.t6); p=M.p6; n4=4*M.n; wg=D.gold_hold(M)
def h1(f,c='open_time'): s=pd.read_csv(f,parse_dates=[c]).drop_duplicates(c).set_index(c).close.astype(float); s.index=s.index.floor('h')+pd.Timedelta('1h'); return s[~s.index.duplicated()]
cb=h1('/tmp/ext/coinbase_btcusd_1h.csv'); bn=h1('/tmp/ext/binance_btcusdt_1h.csv'); q=pd.read_csv('/tmp/e8/raw/refine_review_b/deribit_1h.csv'); de=pd.Series(q.close.values.astype(float),pd.to_datetime(q.open_ms,unit='ms')+pd.Timedelta('1h'))
V=pd.DataFrame(dict(coinbase=cb,binance=bn,deribit=de)).reindex(t6); assert V.index.max()<=D.END; O={'marks missing since September 2018':V['2018-09':].isna().sum().to_dict()}
ST='2018-09-01'; lo=int(np.flatnonzero(M.days>=ST)[0]); med=V.median(axis=1).where(lambda s:s.notna(),pd.Series(p,t6)); med=np.where(t6>=ST,med.values,p)
off=(V[ST:].div(V[ST:].median(axis=1),axis=0)-1).abs(); yrs=(off.index[-1]-off.index[0]).days/365
O['days a year on which some venue is off the median by']={f'{100*x:g}%':dict(all=float(pd.Series(off.index[(off>x).any(axis=1)].normalize()).nunique()/yrs),since2021=float(pd.Series(off['2021':].index[(off['2021':]>x).any(axis=1)].normalize()).nunique()/4.5)) for x in(.005,.01,.02,.03)}; O['largest distance from the median']={k:[float(off[k].max()),str(off[k].idxmax())] for k in off}; b2=(V.coinbase/V.binance-1).abs(); O['last mark with a venue over 2% off']=str(off.index[(off>.02).any(axis=1)][-1]) if (off>.02).any().any() else None
@njit(cache=True)
def nb(px):
    n=len(px); w=np.zeros(n); l=.5**(1/20); v=np.nan; h=0.; eq=pk=1.
    for t in range(n):
        if t: x=px[t]/px[t-1]-1; v=x*x if v!=v else l*v+(1-l)*x*x; eq*=1+h*x; pk=max(pk,eq)
        q=0.
        if t>=30 and px[t]>px[t-30]: q=min(min(.4/(v*365)**.5,1.)*(.5 if eq<.85*pk else 1.),.85)
        if abs(q-h)>.2 or (q==0 and h>0): h=q
        w[t]=h
    return w
assert np.allclose(nb(p[:-1:4]),book(p[:-1:4])[0])
def hold(seen):
    W=np.zeros((4,n4)); z=seen[:-1]
    for h in range(4): W[h]=np.repeat(np.r_[0.,nb(z[h::4])],4)[4-h:][:n4]
    return W.mean(0)
def path(seen): r=D.account(M,dict(wb=hold(seen),wg=wg),start=None).values; return np.cumprod(1+r)
base=path(p); basem=path(med)
def gap(e,b,d): i=max(d-1,0); j=min(d+90,M.n-1); return 100*((e[j]/e[i])/(b[j]/b[i])-1)
g=np.random.default_rng(12); N=300; 
def summ(x): x=np.array(x); a=np.abs(x); return dict(average=float(a.mean()),error=float(a.std()/len(a)**.5),mean=float(x.mean()),worst_twentieth=float(np.sort(a)[-max(1,len(a)//20):].mean()),worst=float(x.min()),best=float(x.max()),unchanged=float((a<1e-9).mean()))
for nm,L0 in(('dates since 2016',int(np.flatnonzero(M.days>='2016-01-01')[0])),('dates since September 2018',lo)):
    ds=g.integers(L0,M.n-100,N); hs=g.integers(0,4,N)
    for f in(.5,10.,.9,1.1):
        R=[]
        for d,h in zip(ds,hs): z=p.copy(); z[4*d+h]*=f; R.append(gap(path(z),base,d))
        O[f'no guard, false print x{f:g}, {nm}']=summ(R); print(nm,f,clean(O[f'no guard, false print x{f:g}, {nm}']),flush=True)
# guard. The venue table is damaged, then the guard runs: drop a venue more than 2% from the median (alarm), take the median of the rest; the whole seen history is rebuilt from the table each time
T0=V.values.copy(); m0=int(np.flatnonzero(t6>=ST)[0])
def guard(tab,alarm=.02):
    s=p.copy(); X=tab[m0:]; md=np.nanmedian(X,axis=1); ok=(np.abs(X/md[:,None]-1)<=alarm)|np.isnan(X); Y=np.where(ok,X,np.nan); two=(~np.isnan(X)).sum(1)<=2; 
    with np.errstate(all='ignore'):
        import warnings; warnings.simplefilter('ignore'); r=np.nanmedian(Y,axis=1)
    bad=np.isnan(r)|(two&~ok.all(1)); r=np.where(np.isnan(r),md,r); fl=np.zeros(len(p),bool); fl[m0:]=bad; s[m0:]=np.where(np.isnan(r),s[m0:],r); return s,fl,(~ok&~np.isnan(X)).any(1)
def hold_stop(s,fl):                                                         # where fewer than two venues agree: no decision, last good price stays in memory
    z=s.copy(); 
    for i in np.flatnonzero(fl): z[i]=z[i-1]
    w=hold(z); return w
s0,fl0,_=guard(T0); assert np.allclose(s0,np.where(np.arange(len(p))<m0,p,med),rtol=2e-2); bg=np.cumprod(1+D.account(M,dict(wb=hold_stop(s0,fl0),wg=wg),start=None).values)
r1=D.account(M,dict(wb=hold(p),wg=wg),start=ST); r2=D.account(M,dict(wb=hold_stop(s0,fl0),wg=wg),start=ST); dd_=(r2-r1).values; J=blocks(len(dd_)); O['living with the guard, no fault, points a year']=[36500*float(dd_.mean()),36500*float(dd_[J].mean(1).std())]
ds=g.integers(lo+5,M.n-100,N); hs=g.integers(0,4,N); vs=g.integers(0,3,N)
def F(kind):
    R=[]; AL=[]
    for d,h,v in zip(ds,hs,vs):
        i=4*d+h; t=T0.copy(); L=1
        if kind.startswith('x'): t[i,v]*=float(kind[1:])
        elif kind=='10% low for a day': t[i:i+4,v]*=.9
        elif kind=='1.5% high for 7 days': t[i:i+28,v]*=1.015
        elif kind=='frozen 72 h': t[i:i+12,v]=t[i-1,v]
        elif kind=='one venue missing 30 days, another x0.5 once': t[i-60:i+60,(v+1)%3]=np.nan; t[i,v]*=.5
        elif kind=='two venues x0.5 at once': t[i,v]*=.5; t[i,(v+1)%3]*=.5
        elif kind=='two venues 5% low for a day': t[i:i+4,v]*=.95; t[i:i+4,(v+1)%3]*=.95
        s,fl,al=guard(t); e=np.cumprod(1+D.account(M,dict(wb=hold_stop(s,fl),wg=wg),start=None).values); R.append(gap(e,bg,d)); AL.append(al[i-m0:i-m0+28].any())
    return summ(R)|dict(alarm=float(np.mean(AL)))
for k in('x0.5','x10','x0.9','x1.1','10% low for a day','1.5% high for 7 days','frozen 72 h','one venue missing 30 days, another x0.5 once','two venues x0.5 at once','two venues 5% low for a day'): O['guard, '+k]=F(k); print('guard',k,clean(O['guard, '+k]),flush=True)
print(clean({k:v for k,v in O.items() if 'guard, ' not in k and 'no guard' not in k})); save('q7_guard',O)
