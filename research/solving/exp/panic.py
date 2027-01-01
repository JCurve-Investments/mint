import pandas as pd,numpy as np
P='/mnt/project-files/';R='/home/user/solve/raw/refine/e8/raw/b1/'
def rd(f,c):
    d=pd.read_csv(P+f);d.index=pd.to_datetime(d.iloc[:,0]);return d[c].astype(float) if isinstance(c,str) else d.iloc[:,1].astype(float)
S={'MINT':rd('final109/fund_momentum.csv','mint'),'share strength':rd('final109/fund_momentum.csv','book_return_after_costs')}
for n,f in {'carry':'track2_Q8-CARRY','index dips':'track2_INDEX-DIPS','bitcoin dips':'track2_BTC-DIPS','coin momentum':'track2_COIN-MOMENTUM','month end':'track2_V2-MONTHEND','breadth trend':'track2_BREADTH1','catastrophe':'track3_CATASTROPHE-SHRIX','mergers':'track3_MERGER-MERFX','floating notes':'track3_FLOATING-FLOT','funding gap':'track3_FG-XFUND_kc'}.items(): S[n]=rd('track3/'+f+'.csv',0)
sp=pd.read_csv(R+'SPY.csv',parse_dates=['date']).set_index('date')['adj'];
b=pd.read_csv('/home/user/solve/raw/refine/ext/coinbase_btcusd_1h.csv');print(b.columns.tolist())
tc=b.columns[0];t=pd.to_datetime(b[tc],utc=True).dt.tz_localize(None)
bt=pd.Series(b['close'].values.astype(float),index=t).resample('D').last()
lim='2025-06-30'
W=pd.DataFrame({k:np.log1p(v[:lim]).resample('W-FRI').sum(min_count=1) for k,v in S.items()})
W['SPY']=np.log(sp[:lim].resample('W-FRI').last()).diff();W['BTC']=np.log(bt[:lim].resample('W-FRI').last()).diff()
W=W['2015-09-25':'2025-06-27'];W.to_csv('solve/exp/weekly.csv')
inc=[c for c in W if c not in('SPY','BTC')];rng=np.random.default_rng(1);out=[]
def stat(x,y):
    m=x.mean();s=x.std();z=(x-m)/s;v=(y-y.mean())/y.std();q=v<=np.quantile(v,.1);c=np.corrcoef(z,v)[0,1];return c,z[q].mean(),z[q].mean()-c*v[q].mean()
for n in inc:
  for y in('SPY','BTC'):
    d=W[[n,y]].dropna().values;N=len(d);a=stat(d[:,0],d[:,1]);B=[]
    for _ in range(2000):
        i=((rng.integers(0,N,N//8+1)[:,None]+np.arange(8))%N).ravel()[:N];
        if d[i,0].std()>0:B.append(stat(d[i,0],d[i,1]))
    B=np.array(B);se=B.std(0);from_=a[1]/se[1]
    from math import erfc
    out.append([n,y,N,a[0],se[0],a[1],se[1],a[2],se[2],erfc(abs(from_)/2**.5)])
o=pd.DataFrame(out,columns='income yard weeks corr corr_se panic_z panic_se beyond_line beyond_se p'.split())
s=o.p.sort_values();h=(s*np.arange(len(s),0,-1)).cummax().clip(upper=1);o['holm']=h
o.round(3).to_csv('solve/exp/panic.csv',index=False);print(o.round(2).to_string())
def enb(X):
    C=X.corr().values;e=np.linalg.eigvalsh(C);return e.sum()**2/(e**2).sum(),len(C)**2/C.sum()
for lab,cols in {'long history':['MINT','share strength','carry','index dips','month end','catastrophe','mergers','breadth trend','floating notes'],'all, since 2020':inc}.items():
    X=W[cols].dropna();sel=X[W.SPY.loc[X.index]<=W.SPY.loc[X.index].quantile(.2)]
    k=[c for c in cols if sel[c].std()>0];print(lab,len(cols),len(X),'all',np.round(enb(X),1),'SPY worst fifth',np.round(enb(sel[k]),1),len(k))
print(W[inc].corr().round(2).to_string())
v='2020-03-06 2020-03-13 2020-03-20 2022-06-17 2022-11-11 2024-08-09'.split()
print(((W-W.mean())/W.std()).loc[v].round(1).T.to_string())
