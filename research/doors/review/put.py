"""Own rebuild: one share always covered by yearly puts at the forward price, bought at the ask in daily slices, held to expiry, marked at mid. T-bills: financing of share and of puts charged once each."""
import sys; sys.dont_write_bytecode=True
import numpy as np,pandas as pd
m=sys.argv[1]; ylo=2008 if m!='qqq' else 2011
U=pd.read_parquet(f'/tmp/opt/{m}.U.ok'); U.index=pd.to_datetime(U.date); U=U.sort_index(); U=U[~U.index.duplicated()][:'2025-06-30']; S=U.close.astype(float)
r=(S*U.split_coefficient.astype(float).fillna(1)+U.dividend_amount.astype(float).fillna(0))/S.shift(1)-1
if m=='iwm': r=S.pct_change()+.0125/252
t=pd.to_numeric(pd.read_csv('/tmp/core/t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna()/100; tb=t.reindex(S.index,method='ffill').shift(1); gap=pd.Series(S.index,S.index).diff().dt.days; bill=(tb*gap/360).fillna(0)
ix=S.index[S.index>=f'{ylo}-01-01']; Q=[]; 
for y in range(ylo,2026):
    d=pd.read_parquet(f'/tmp/optfull/{m}.{y}.ok'); d=d[(d.date>=ix[0])&(d.date<='2025-06-30')&((d.expiration-d.date).dt.days<=430)]; d=d.drop_duplicates(['date','expiration','strike','call']); d['S']=d.date.map(S); d=d[((d.strike/d.S).between(.5,1.9))]; 
    for c in('strike','bid','ask'): d[c]=d[c].astype('float32')
    Q.append(d)
# entries: expiry nearest 365 days (260..430), strike nearest the parity forward
E=[]
for d in Q:
    n=(d.expiration-d.date).dt.days; e=d[(n>=260)&(d.ask>d.bid)&(d.bid>0)].assign(n=n); e['g']=(e.n-365).abs(); e=e[e.g==e.groupby('date').g.transform('min')]
    e['mid']=(e.bid+e.ask)/2; k=['date','expiration','strike']; a=e[e.call].merge(e[~e.call],on=k,suffixes=('','p')); a['x']=(a.mid-a.midp).abs(); a=a.loc[a.groupby('date').x.idxmin()]; F=pd.Series((a.strike+(a.mid-a.midp)*np.exp(a.date.map(tb)*a.n/365)).values,a.date.values)
    p=e[~e.call].copy(); p['F']=p.date.map(F); p['z']=(p.strike-p.F).abs(); p=p.loc[p.dropna(subset=['z']).groupby('date').z.idxmin()]; E.append(p[(p.z/p.F<.03)])
E=pd.concat(E).drop_duplicates('date').set_index('date').sort_index(); print(m,'entries',len(E),'of',len(ix),'median half spread % of price',round(100*((E.ask-E.bid)/2/E.S).median(),3),'put cost % of S',round(100*(E.ask/E.S).median(),2))
keys=set(zip(E.expiration,E.strike)); W=[]
for i,d in enumerate(Q):
    d=d[~d.call]; kk=pd.MultiIndex.from_frame(d[['expiration','strike']]); d=d[kk.isin(list(keys))&(d.ask>0)]; W.append(d.assign(mid=(d.bid+d.ask)/2)[['date','expiration','strike','mid']]); Q[i]=None
W=pd.concat(W); P=W.pivot(index='date',columns=['expiration','strike'],values='mid').reindex(ix)
days=ix.values; s=S.reindex(ix).values; bl=bill.reindex(ix).values
def run(late=0,mult=1.,fee=.0065):
    o=np.zeros(len(ix)); cov=np.zeros(len(ix)); half=np.zeros(len(ix)); miss=0
    for d,e in E.iterrows():
        i=ix.get_loc(d)+late
        if i>=len(ix)-1: continue
        x=e.expiration; j=np.searchsorted(days,np.datetime64(x),side='right')-1; N=j-ix.get_loc(d) if x<=ix[-1] else round((x-d).days*252/365); j=min(j,len(ix)-1); K=float(e.strike); v=P[(x,e.strike)].values[i:j+1].astype(float).copy(); intr=np.maximum(K-s[i:j+1],0); miss+=np.isnan(v).sum(); v=(pd.Series(v-intr).ffill()+intr).values.copy()
        if late and np.isnan(v[0]): continue
        if x<=ix[-1]: v[-1]=intr[-1]
        h=mult*(e.ask-e.bid)/2+fee; o[i+1:j+1]+=(np.diff(v)-v[:-1]*bl[i+1:j+1])/s[i:j]/N; o[i]-=h/s[i]/N; cov[i:j]+=1/N; half[i:j]+=h/s[i:j]/N
    return pd.Series(o,ix),pd.Series(cov,ix),pd.Series(half,ix)
ex=(r-bill).reindex(ix)
def size(u,half):
    w=(.10/(u.ewm(halflife=20).std()*252**.5)).clip(upper=1); w.iloc[:60]=0; h=np.zeros(len(w)); c=0.
    for i,x in enumerate(w.values):
        if x==x and abs(x-c)>.2*max(x,1e-9): c=x
        h[i]=c
    h=pd.Series(h,u.index); H=h.shift(1).fillna(0); return H*u-h.diff().abs().fillna(0)*(.0005+half)-H*.001*gap.reindex(ix)/365
sr=lambda x:x.mean()/x.std()*252**.5
def gapse(a,b,B,n=3000):
    R=np.random.default_rng(2); T=len(a); i=((R.integers(0,T,(n,T//B+1,1))+np.arange(B)).reshape(n,-1)[:,:T])%T; f=lambda x:x.values[i].mean(1)/x.values[i].std(1)*252**.5; return (f(a)-f(b)).std()
f=size(ex,0*ex); out={}
for nm,kw in(('base',{}),('one day late',dict(late=1)),('double spread',dict(mult=2.))):
    o,cov,hf=run(**kw); e=size(ex+o,hf); out[nm]=e
    for a,b in((f'{ylo+1}-07-01','2016-12-31'),('2017-01-03','2025-06-30'),(f'{ylo+1}-07-01','2025-06-30')):
        x,y=e[a:b],f[a:b]; z=(x.index.year!=2020); ya=' '.join(f'{100*(x[x.index.year==q].sum()-x.std()/y.std()*y[x.index.year==q].sum()):+.1f}' for q in sorted(set(x.index.year))) if nm=='base' else ''
        print(f'{m} {nm} {a[:7]}-{b[:7]} cover {cov[a:b].mean():.2f} pkg {sr(x):.2f} plain {sr(y):.2f} gap {sr(x)-sr(y):+.2f} errors 63/126/252: {gapse(x,y,63):.2f}/{gapse(x,y,126):.2f}/{gapse(x,y,252):.2f} without 2020 {sr(x[z])-sr(y[z]):+.2f} | cost of puts {-25200*o[a:b].mean():.2f} a year | {ya}',flush=True)
A=pd.read_csv('/home/user/mint/research/doors/options/daily_M.csv',index_col=0,parse_dates=True); x=out['base'].reindex(A.index); print('link of days with author pkg',round(x.corr(A[m+'_pkg']),4),'plain',round(f.reindex(A.index).corr(A[m+'_plain']),4)); q=slice('2020-02-20','2020-03-23'); k=x.std()/f['2017':].std(); print('mar20',round(100*out['base'][q].sum(),1),round(100*k*f[q].sum(),1),' calls check: parity only'); pd.DataFrame(dict(p=out['base'],f=f)).to_pickle(f'/tmp/rv/put_{m}.pkl')
