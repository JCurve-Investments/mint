"""tests on the event table. usage: i2t.py dev|exam"""
import sys,numpy as np,pandas as pd; MODE=sys.argv[1]; rng=np.random.default_rng(0); X=pd.read_parquet('/tmp/bk/um/X.parquet'); X['mo']=X.t.dt.to_period('M'); X['q']=X.t.dt.year
for c in('r20','r5','r20d'): X[c]=X[c].clip(-5,5)
CL=['dOI','fund','taker','rise','vol','dv','b200']; X=X.dropna(subset=['dOI','fund']).copy(); X['score']=X.groupby('mo').dOI.rank(pct=True)*0+X.dOI.rank(pct=True)*0  # filled below from past-only ranks
def pastrank(x,t,n=400):
    # rank against events of the last year seen before (no future)
    o=np.full(len(x),np.nan); T=t.values; v=x.values
    for i in range(len(x)):
        j=np.searchsorted(T,T[i]); k=max(0,j-n)
        if j-k>=40: o[i]=(v[k:j]<v[i]).mean()
    return o
X=X.sort_values('t').reset_index(drop=True)
for c in CL+['usas']: X['z_'+c]=pastrank(X[c],X.t)-.5
X['score']=X.z_dOI+X.z_fund
def link(d,a,b,within=False):
    d=d[[a,b,'mo']].dropna()
    if within: d=d.assign(**{a:d.groupby('mo')[a].rank(pct=True)-.5,b:d.groupby('mo')[b].rank(pct=True)-.5}); d=d[d.groupby('mo')[a].transform('size')>=5]
    x=d[a].rank().values; y=d[b].rank().values; f=lambda i:np.corrcoef(x[i],y[i])[0,1]; g=[v for v in d.reset_index(drop=True).groupby('mo').indices.values()]
    B=[f(np.concatenate([g[k] for k in rng.integers(0,len(g),len(g))])) for _ in range(500)]; return f'{f(np.arange(len(x))):+.3f} ({np.std(B):.3f})'
def gain(d,a,b='r20'):
    d=d.dropna(subset=[a,b]); m=d[a]>0; g=d.assign(m=m).groupby('mo'); f=lambda x:x[b][x.m].mean()-x[b].mean(); k=[v for _,v in g]; B=[f(pd.concat([k[j] for j in rng.integers(0,len(k),len(k))])) for _ in range(300)]; return f'all {d[b].mean():+.2f}, better half {d[b][m].mean():+.2f}, false {100*(d[b]<0).mean():.0f}% -> {100*(d[b][m]<0).mean():.0f}%, gain {f(d.assign(m=m)):+.2f} ({np.std(B):.2f})'
dev=(X.h==0)&(X.t<'2024-01-01'); ex=(X.h==1)&(X.t>='2024-01-01')
Z=['z_'+c for c in CL]
def ridge(tr,te,l=50.):
    a=tr[Z+['r20']].dropna(); m=a[Z].mean(); A=(a[Z]-m).values; w=np.linalg.solve(A.T@A+l*np.eye(len(Z)),A.T@(a.r20-a.r20.mean())); return ((te[Z]-m)@w),dict(zip(CL,w.round(2)))
# clone: trained inside dev by blocks of time
fold=X.t.dt.to_period('Q').astype(str); X['clone']=np.nan
for q in sorted(fold[dev].unique()):
    te=dev&(fold==q); lo,hi=X.t[te].min()-pd.Timedelta(days=21),X.t[te].max()+pd.Timedelta(days=21); X.loc[te,'clone']=ridge(X[dev&((X.t<lo)|(X.t>hi))],X[te])[0]
W=ridge(X[dev],X)[1]; X.loc[~dev,'clone']=ridge(X[dev],X)[0][~dev]; print('clone weights',W)
cells=[('DEV',dev)]
if MODE=='exam': cells+=[('EXAM',ex),('half B before 2024',(X.h==1)&(X.t<'2024-01-01')),('half A 2024 on',(X.h==0)&(X.t>='2024-01-01'))]
for n,c in cells:
    d=X[c]; print(f'\n== {n}: {len(d)} events, {d.s.nunique()} coins, {d.mo.nunique()} months')
    for a in('score','z_dOI','z_fund','z_taker','clone','z_usas','z_rise'): print(f'{a:8s} 20d {link(d,a,"r20")}  inside month {link(d,a,"r20",True)}  5d {link(d,a,"r5")}  day late {link(d,a,"r20d")}')
    for a in('score','clone','z_usas'): print('  money',a,gain(d,a))
    for s,k in(('bull',d.b200>0),('bear',d.b200<=0),('sideways',d.side)): print(f'  {s:9s} n={k.sum()} score {link(d[k],"score","r20")} dOI {link(d[k],"z_dOI","r20")} fund {link(d[k],"z_fund","r20")} false {100*(d.r20[k]<0).mean():.0f}% mean {d.r20[k].mean():+.2f}')
# planted link of .08
hit=[]; d=X[ex if MODE=='exam' else dev].dropna(subset=['r20']); y=d.r20.rank().values; mo=d.mo.values
for k in range(60):
    x=rng.standard_normal(len(d))+.08*(y-y.mean())/y.std(); r=np.corrcoef(x,y)[0,1]; g=[v for v in d.reset_index(drop=True).groupby('mo').indices.values()]; B=[np.corrcoef(x[i],y[i])[0,1] for i in (np.concatenate([g[j] for j in rng.integers(0,len(g),len(g))]) for _ in range(100))]; hit.append(r>2*np.std(B))
print('planted .08 found',np.mean(hit))
