from core_a import *
H,g,T=prices(),gold(),bills(); O={}
def go(kb={},kg={},**c):
    WB=btc_weights(H,**kb); WG,dv=gold_weights(g,**kg); return account(H,g,T,WB,WG,dv,**c)
B=go(); O['engine reading']=st(B.r); pub=cut(pd.read_parquet('/tmp/e8/raw/t3/best.parquet')).best
O['corr with published btc half']=float(np.corrcoef(B.b['2020':'2025-06-26'],cut(pd.read_parquet('/tmp/e8/raw/t3/best.parquet')).eval('btc+carry')['2020':'2025-06-26'])[0,1])
N=dict(netbrake=True); P=dict(halfafter=True)
O['docs: net brake, half after cap']=st(go(N|P,P).r); O['+ price-only brake']=st(go(P,P).r); O['+ half before cap only']=st(go(N,{}).r)
tr={}
for t in (None,.08,.10,.12,.13,.14,.15,.16,.17,.18,.20,.22,.25,.3): k=dict(trig=t); tr[str(t)]=st(go(k,k).r)|{'2016-19':st(go(k,k).r,'2016-01-01','2019-12-31')['cagr']}
O['brake trigger']=tr
O['start 2019-10']=st(go(dict(start='2019-10-01'),dict(start='2019-01-01')).r); O['start 2018']=st(go(dict(start='2017-11-01'),dict(start='2017-01-01')).r); O['costs x2']=st(B.r-B.r+go(cm=2.).r)
O['one book 00']=st(go(dict(hours=(0,))).r); O['2016-2025']=st(B.r,'2016-01-01')
B.to_parquet('/tmp/work/devil_a/base.parquet'); put('verify_rebuild',O); print(json.dumps(O,indent=0))
# best five trades
WB=btc_weights(H); p6=H[H.index.hour%6==0]['2015-07-20':]; w=WB.reindex(p6.index).ffill().mean(axis=1); r6=p6.pct_change().fillna(0); h=w.shift(1).fillna(0)['2020-01-01':'2025-06-26'].values; r=r6['2020-01-01':'2025-06-26'].values
def trades(h,r): on=h>1e-9; k=np.cumsum(on&~np.r_[False,on[:-1]]); return np.bincount(k[on],(h*r)[on])[1:]
t=np.sort(trades(h,r))[::-1]; o=dict(n=len(t),share5=t[:5].sum()/t.sum(),win=(t>0).mean(),total=t.sum()); R=np.random.default_rng(3); s=[]; a=[]
for i in range(1500):
    q=np.sort(trades(np.roll(h,R.integers(100,len(h)-100)),r))[::-1]; a.append(q[:5].sum()); s.append(q[:5].sum()/q.sum() if q.sum()>.55 else np.nan)
o['shift share5 5/50/95']=np.nanpercentile(s,[5,50,95]).tolist(); o['fraction of shifts kept']=float(np.isfinite(s).mean()); o['best5 size percentile vs shifts']=float((np.array(a)<t[:5].sum()).mean()); put('best_five',o); print(o)
