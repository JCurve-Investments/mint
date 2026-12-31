import numpy as np,pandas as pd
b=pd.read_parquet('/tmp/bk/flows/btc.parquet'); print(b.columns.tolist(),b.index[0],b.index[-1],b.index.tz)
Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m']); D=pd.DatetimeIndex(sorted(pd.to_datetime(Y[Y.m=='SPY'].date))).as_unit('ns'); D=D[(D>='2023-06-20')&(D<'2025-07-01')]
def u(d,h,m): return (pd.Timestamp(d.year,d.month,d.day,h,m,tz='America/New_York')).tz_convert('UTC').tz_localize(None)
hi=[c for c in b.columns if c in('h','high')]; lo=[c for c in b.columns if c in('l','low')]
if not hi:
    import zipfile,glob; P=[]
    for f in sorted(glob.glob('/tmp/bk/flows/btc/*.zip')):
        n=f.split('/')[-1][:7]
        if n<'2023-06' : continue
        z=zipfile.ZipFile(f); x=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[0,1,2,3,4]); x=x[pd.to_numeric(x[0],errors='coerce').notna()].astype(float); t=x[0].where(x[0]<1e14,x[0]/1000); x.index=pd.to_datetime(t,unit='ms'); P.append(x[[1,2,3,4]])
    b=pd.concat(P); b.columns=['o','h','l','c']; b=b[~b.index.duplicated()].sort_index(); b=b[b.index<'2025-07-01']
o,h,l=b.o,b['h'],b['l']; R=[]; prev=None
for d in D:
    try: p16=o[u(d,16,0)]; p55=o[u(d,15,55)]; e=o[u(d,16,1)]; x=o[u(d,17,0)]; q=o[u(d,16,50)]; e11=o[u(d,16,11)]
    except KeyError: prev=None; continue
    if prev:
        s=-np.sign(np.log(p55/prev)); 
        a=slice(u(d,16,1),u(d,16,10)); z=slice(u(d,16,50),u(d,16,59))
        fi=(h[a].max()>e) if s<0 else (l[a].min()<e); fo=(l[z].min()<q) if s<0 else (h[z].max()>q)   # exit is the other side
        X=q if fo else x; g=lambda p:s*np.log(X/p)*1e4
        R.append((d,s,s*np.log(x/e)*1e4,fi,fo,g(e) if fi else 0.,g(e) if fi else g(e11)))
    prev=p16
r=pd.DataFrame(R,columns='d s R3 fi fo R1 R2'.split()).set_index('d')
def st(g): k=(g-g.mean()).groupby(g.index.to_period('M')).sum(); return f'{g.mean():+.1f} ({(k**2).sum()**.5/len(g):.1f})'
for a in('2023-06-27','2024-01-11'):
    q=r[a:]; print(a,'days',len(q),'R3',st(q.R3),'R1',st(q.R1),'R2',st(q.R2),'entry filled',q.fi.mean().round(3),'exit filled',q.fo.mean().round(3),'| R3 on filled',st(q.R3[q.fi]),'on missed',round(q.R3[~q.fi].mean(),1),'| short days',st(q.R1[q.s<0]),'long days',st(q.R1[q.s>0]),'sd day',round(q.R1.std(),1))
    for n,c in dict(A=12,B=6,C=3,D=1).items(): 
        z=q.R1-c*q.fi; print('  cost',n,c,'net a day',st(z),'points a year on the money used',round(z.mean()*252/100,1),'ratio',round(z.mean()/z.std()*252**.5,2))
r.to_csv('days.csv')
from scipy.stats import norm
# worth beside fused MINT at a planned 10%: formula of years (T-bills 4%, MINT yearly swing 16.5, plan 14 -> 15.4 at 4%)
def ch(w,S,sw): m=.04+w*(np.log(1.154)-.04+.165**2/2)+S*sw-((w*.165)**2+sw**2)/2; v=(w*.165)**2+sw**2; dbt=(w*.058)**2+(.3*sw)**2; return np.expm1(m),norm.cdf(-m/np.sqrt(v+dbt))
for S in(0,.3,.5,.75,1.):
    best=min(((ch(w,S,sw)[1],w,sw) for w in np.arange(.05,1,.01) for sw in np.arange(0,.09,.005) if abs(ch(w,S,sw)[0]-.10)<.0012),default=None); print('reward',S,'chance of a losing year',np.round(best,3))
