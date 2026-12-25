"""Own statistics from out/daily.csv; CORE against the scaled rival; company shares day by day."""
import pandas as pd,numpy as np,json
P='/home/user/w/r/research/grand3/portfolio/';d=pd.read_csv(P+'out/daily.csv',index_col=0,parse_dates=True);assert d.index.max()<pd.Timestamp('2025-07-01');t=d['T-bills'];O={'days':len(d)}
def S(x):
    e=np.r_[1,(1+x).cumprod()];pk=np.maximum.accumulate(e);dd=1-e/pk;y=len(x)/365;ex=(x-t[x.index]);run=mx=0
    for v in dd[1:]: run=run+1 if v>1e-12 else 0;mx=max(mx,run)
    yr=[100*((1+v).prod()-1) for _,v in x.groupby(x.index.year)];r=100*(e[-1]**(1/y)-1);r365=pd.Series(e).pct_change(365).dropna()
    mo=(1+x).resample('ME').prod()-1
    return dict(ret=round(r,1),fall=round(100*dd.max(),1),sharpe=round(ex.mean()/ex.std()*365**.5,2),sortino=round(ex.mean()*365/((np.minimum(ex,0)**2).mean()**.5*365**.5),2),calmar=round(r/(100*dd.max()),2),worst_year=round(min(yr),1),worst_12_months=round(100*r365.min(),1),recovery=mx,tail1=round(-100*np.sort(x.values)[:len(x)//100].mean(),2),worst_day=round(-100*x.min(),1),worst_month=round(-100*mo.min(),1),swing=round(100*ex.std()*365**.5,1))
for c in ['MINT','MINT + 200-day','CORE','GROWTH','D5 (SPREAD)']: O[c]=S(d[c]);print(c,O[c])
def sc(b,k): return t+k*(b-t)
def cg(x): return 100*((1+x).prod()**(365/len(x))-1)
def fl(x): e=np.r_[1,(1+x).cumprod()];return 100*(1-e/np.maximum.accumulate(e)).max()
M=d['MINT + 200-day'];C=d['CORE'];a=(C-t).std()/(M-t).std()
O['rival']={f'size {k:.2f}':[round(cg(sc(M,k)),1),round(fl(sc(M,k)),1),S(sc(M,k))['sharpe']] for k in(.62,.6237,round(a,3))};O['size of equal swing']=round(a,3)
def boot(f,n=len(d),B=4000,L=91,seed=3):
    g=np.random.default_rng(seed);i=((g.integers(0,n,(B,n//L+1))[:,:,None]+np.arange(L))%n).reshape(B,-1)[:,:n];return np.array([f(j) for j in i])
m,c,tt=M.values,C.values,t.values
def gap(j,which='swing'):
    e=c[j]-tt[j];r=m[j]-tt[j];k=e.std()/r.std();return (e.mean()-k*r.mean())*36500
z=boot(gap);O['CORE less rival at equal swing, points']=[round(gap(np.arange(len(d))),2),round(z.std(),2)]
def eqf(j):
    lo,hi=0,2
    for _ in range(25):
        k=(lo+hi)/2;lo,hi=(k,hi) if fl(pd.Series(tt[j]+k*(m[j]-tt[j])))<fl(pd.Series(c[j])) else (lo,k)
    return cg(c[j])-cg(tt[j]+lo*(m[j]-tt[j]))
z=boot(eqf,B=400);O['CORE less rival at equal fall, points']=[round(eqf(np.arange(len(d))),2),round(z.std(),2),[round(q,1) for q in np.quantile(z,[.05,.95])]]
for s in('2022',): 
    j=np.flatnonzero(d.index>=s);O['since 2022 at equal swing']=round(gap(j),2);O['since 2022: CORE, rival at 62%']=[round(cg(C[s:]),1),round(fl(C[s:]),1),round(cg(sc(M,.62)[s:]),1),round(fl(sc(M,.62)[s:]),1)]
O['link CORE, MINT+200']=round((C-t).corr(M-t),2);print(json.dumps({k:v for k,v in O.items() if k not in d},indent=0));json.dump(O,open('../out/port.json','w'),indent=1)
