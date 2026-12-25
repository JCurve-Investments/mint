"""Claim 2: own evidence and a one-step two-level model"""
from eng import *
D=build(1.,goldk='gld'); days=D['days']; O={}; T=pd.Series(D['T'],days)
c=pd.read_parquet('/tmp/e8/raw/income/coins.parquet',columns=['s','date','c','qv']); c['date']=pd.to_datetime(c.date); c=c[c.date<END]
C=c.pivot_table(index='date',columns='s',values='c').astype(float); V=c.pivot_table(index='date',columns='s',values='qv').astype(float)
bad=[k for k in C if any(k.startswith(z) for z in('USDC','TUSD','BUSD','PAX','DAI','FDUSD','USDP','USDS','EUR','GBP','AUD','TRY','BRL','UST','SUSD','AEUR','EURI','XUSD','USD1','WBTC','WBETH','BNSOL','BTC','PAXG','XAUT')) or any(z in k for z in('UPUSDT','DOWNUSDT','BULLUSDT','BEARUSDT')) and k not in('JUPUSDT','SYRUPUSDT')]; C=C.drop(columns=bad)
def bk(p,cost=.0015,fund=0.):
    v=ew(p,LAM); s=np.zeros(len(p)); s[30:]=p[30:]>p[:-30]; w=book(p,np.nan_to_num(s*np.minimum(.4/np.maximum(v*365**.5,1e-6),1)),np.zeros(len(p),bool),1.,.2,.85,.15,.5,0); r=np.r_[0,p[1:]/p[:-1]-1]; pw=np.r_[0,w[:-1]]; return pw*r-np.abs(np.diff(w,prepend=0))*cost-pw*.03/365
R={}; jump=[]
for k in C:
    p=C[k].dropna(); 
    r=p.pct_change(); gap=p.index.to_series().diff().dt.days; br=np.flatnonzero((r>5)|(r<-.97)|(gap>5).values)     # relaunch: cut there, keep the longest piece
    e=np.r_[0,br,len(p)]; i=int(np.argmax(np.diff(e))); p=p.iloc[e[i]:e[i+1]]
    if len(p)>=500: R[k]=pd.Series(bk(p.values),p.index)
R=pd.DataFrame(R); n=R.shape[1]; sh=R.mean()/R.std()*365**.5
B=pd.concat([pd.Series(bk(D['q'][h::4]),days) for h in range(4)],axis=1).mean(axis=1); Rg=R['2018':]; b=B.reindex(Rg.index)
def boot(X,L=91,B_=1000,seed=2):
    n=len(X); i=np.random.default_rng(seed).integers(0,n-L+1,(B_,n//L)); return (i[...,None]+np.arange(L)).reshape(B_,-1)
A=Rg.values; J=boot(A); ms=[]; bs=[]
for j in J: z=A[j]; m=np.isfinite(z).sum(0)>300; z=z[:,m]; ms.append(np.nanmean(np.nanmean(z,0)/np.nanstd(z,0))*365**.5); q=b.values[j]; bs.append(q.mean()/q.std()*365**.5)
ms,bs=np.array(ms),np.array(bs); w=(V.reindex(columns=R.columns).iloc[:].median()); big=w.nlargest(50).index
first=V.reindex(columns=R.columns).apply(lambda s:s.dropna().iloc[:90].median())       # size in the first 90 days: known at the time
O['coins']=dict(n=n,mean=float(sh.mean()),se=float(ms.std()),btc_same_time=float(b.mean()/b.std()*365**.5),btc_se=float(bs.std()),link_errors=float(np.corrcoef(ms,bs)[0,1]),raw_spread=float(sh.std()),large_today=float(sh[big].mean()),large_at_start=float(sh[first.nlargest(50).index].mean()),small_at_start=float(sh[first.nsmallest(50).index].mean()),basket=float(Rg.mean(axis=1).mean()/Rg.mean(axis=1).std()*365**.5))
# true spread between coins: observed variance of Sharpe less the sampling variance of the coin-specific part
yrs=R.notna().sum()/365; common=ms.std()**2; O['coins']['spread_true']=float(max(0,sh.var()-(1/yrs).mean()*(1-.4))**.5)
x15=slice('2015-10-01',None); a=account(D,parts=True); bt=a[1]; g=a[2]
btc=pd.Series(day(2*bt),days); gol=pd.Series(2*g,days); ex=btc-T; exg=gol-T
for nm,z in(('btc half',ex[x15]),('gold half',exg[x15]),('btc half 2020',ex['2020':'2025-06-26']),('gold half 2020',exg['2020':'2025-06-26'])):
    s=z.values; i=boot(s); q=s[i]; O[nm]=dict(sharpe=float(s.mean()/s.std()*365**.5),se=float((q.mean(1)/q.std(1)*365**.5).std()),vol=float(100*s.std()*365**.5),mean=float(s.mean()*36500))
O['T mean 2015']=float(T[x15].mean()*36500); O['corr halves']=float(np.corrcoef(ex[x15],exg[x15])[0,1]); tot=pd.Series(day(account(D)),days)[x15]; O['mint']=dict(vol=float(tot.std()*36500/365**.5),cagr=cagr(tot),exc=float((tot-T[x15]).mean()*36500))
wb=pd.Series(D['wb'][::4],days)[x15].mean(); O['mean wb']=float(wb); O['mean gold']=float(pd.Series(D['pw'],days)[x15].mean())
# gold rule before 2015
g0=gold('gcf'); O['gold future from']=str(g0.index[0]); 
print(json.dumps(O,indent=1,default=float)); json.dump(O,open(OUT+'b1_evidence.json','w'),indent=1,default=float)
