import json,pandas as pd,numpy as np,urllib.request
R='/tmp/e8/raw/r4_review_b/'; CUT=pd.Timestamp('2025-07-01')
def load(j,w='allTime'):
    p=dict(j['portfolio'])[w]; f=lambda k:pd.Series({pd.Timestamp(t,unit='ms'):float(v) for t,v in p[k]})
    d=pd.DataFrame(dict(a=f('accountValueHistory'),p=f('pnlHistory'))); d=d[d.index<CUT]; assert not len(d) or d.index.max()<CUT; return d
j=json.load(open(R+'hlp_mine.json')); d=load(j)
tb=pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0].pipe(pd.to_numeric,errors='coerce').ffill(); tb=tb[tb.index<CUT]
r=d.p.diff().shift(-1)/d.a; dt=pd.Series(d.index[1:]-d.index[:-1],d.index[:-1]).dt.total_seconds()/86400
q=pd.DataFrame(dict(r=r.iloc[:-1],dt=dt,a=d.a.iloc[:-1],dp=d.p.diff().shift(-1).iloc[:-1],end=d.index[1:])); q['rf']=[tb.asof(t)/100*x/365 for t,x in zip(q.index,q.dt)]; q['x']=q.r-q.rf
q['x_avg']=q.dp/((d.a.values[:-1]+d.a.values[1:])/2)-q.rf
print(d.iloc[[0,1,2,3,-2,-1]]); print(q.dt.describe())
def yr(s,k='x'):
    n=s.dt.sum()/365; return 100*s[k].sum()/n
def se(s,k='x'):
    b=((s.index-s.index[0]).days//91); g=s.groupby(b).agg(x=(k,'sum'),n=('dt','sum')); m=s[k].sum()/s.dt.sum(); e=g.x-m*g.n; N=len(g); return 100*365*np.sqrt((e**2).sum()*N/(N-1))/s.dt.sum()
o={}
for nm,a,b in [('all','2023-07-01','2025-07-01'),('y1','2023-07-01','2024-07-01'),('y2','2024-07-01','2025-07-01'),('h1 2024','2024-01-01','2024-07-01'),('h2 2024','2024-07-01','2025-01-01'),('h1 2025','2025-01-01','2025-07-01')]:
    s=q[(q.index>=pd.Timestamp(a)-pd.Timedelta(days=7))&(q.end<b)]; o[nm]=[round(v,1) for v in (yr(s),se(s),yr(s,'x_avg'),100*(s.dp.sum()/(s.a*s.dt/365).sum()-s.rf.sum()/(s.dt.sum()/365)),s.dp.sum()/1e6,s.a.mean()/1e6)]+[len(s)]
print('extra above T-bills %/yr: simple sum on start value | se91 | on average value | money-weighted | profit $m | mean size $m | n'); [print(k,v) for k,v in o.items()]
s=q[q.index>='2023-06-24']; print('best 3 removed',yr(s.drop(s.x.nlargest(3).index)),'worst',100*s.r.min(),s.r.idxmin(), 'top intervals',s.x.nlargest(5).round(3).to_dict())
# size against time
z=q[q.index>='2024-01-01']; y=z.x/z.dt*36500; L=np.log2(z.a); T=(z.index-z.index[0]).days/365
def ols(X): X=np.c_[np.ones(len(y)),X]; b=np.linalg.lstsq(X,y,rcond=None)[0]; e=(y-X@b).values; g=((z.index-z.index[0]).days//91).values; A=np.linalg.inv(X.T@X); S=sum(np.outer(X[g==k].T@e[g==k],X[g==k].T@e[g==k]) for k in set(g)); return b.round(1),np.sqrt(np.diag(A@S@A)).round(1)
print('size only',ols(np.c_[L]));print('time only',ols(np.c_[T]));print('both',ols(np.c_[L,T]),'corr size,time',np.corrcoef(L,T)[0,1]); print('median rate small/large half since 2024',y[L<=L.median()].median(),y[L>L.median()].median())
for a in ('2024-07-01',): z=q[q.index>=a]; y=z.x/z.dt*36500; L=np.log2(z.a);T=(z.index-z.index[0]).days/365; print('since Jul24 both',ols(np.c_[L,T]),'size',ols(np.c_[L]))
print('dollar profit per yr by half ($m)',{str(k):round(v,1) for k,v in q.dp.groupby(q.index.to_period('Q')).sum().div(1e6).items()})
# children
ch=j['relationship']['data']['childAddresses']; tot=0
for c in ch:
    b=json.dumps(dict(type='vaultDetails',vaultAddress=c)).encode(); x=json.load(urllib.request.urlopen(urllib.request.Request('https://api.hyperliquid.xyz/info',b,{'Content-Type':'application/json'}),timeout=60))
    e=load(x); k=(e.p.iloc[-1] if len(e) else 0)/1e6; tot+=k; print(c[:10],x['name'],'closed',x['isClosed'],'first',e.index.min() if len(e) else '-','profit to cut $m',round(k,1))
print('children',round(tot,1),'vault',round(d.p.iloc[-1]/1e6,1),'unexplained',round(d.p.iloc[-1]/1e6-tot,1)); q.to_csv(R+'vault_mine.csv'); json.dump(o,open('/home/user/mint/research/round4/review_b/out/vault.json','w'))
