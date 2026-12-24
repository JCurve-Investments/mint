"""All-cost baseline at flat 3% funding; the coins' average Sharpe that the forecast is pulled toward; what it does to the centre."""
from a3_tax import *
O={}
x=run(flat=.03,cf=.0008); d=x['E'][x['E'].index.hour==0]; r=d.pct_change().dropna(); r.index=r.index-pd.Timedelta(days=1); O['flat 3% funding, .08% coins, .09% perp, .40% gold fee']=st(r)|dict(end=round(x['end']))
x=run(lowf=1.,cf=.0008); d=x['E'][x['E'].index.hour==0]; r=d.pct_change().dropna(); r.index=r.index-pd.Timedelta(days=1); O['full Binance funding']=st(r)
for n,kw in{'same, with the documents trade costs (.15% perp and coins, .33% gold)':dict(flat=.03,cf=.0015,pc=.0015,gc=.0033),'documents costs, pair resized only when 40% off':dict(flat=.03,cf=.0015,pc=.0015,gc=.0033,band=.4)}.items():
    x=run(**kw); d=x['E'][x['E'].index.hour==0]; r=d.pct_change().dropna(); r.index=r.index-pd.Timedelta(days=1); O[n]=st(r)|dict(end=round(x['end']))
c=pd.read_parquet('/tmp/e8/raw/income/coins.parquet',columns=['s','date','c','qv']); c=c[c.date<END]; bad={'BTC','USDC','BUSD','TUSD','PAX','USDP','FDUSD','DAI','UST','USTC','SUSD','AEUR','EURI','EUR','GBP','AUD','PAXG','WBTC','BTCST','XUSD','USD1','WBETH','BNSOL','USDS','USDSB'}; S=[]
for m,x in c.groupby('s'):
    b=m[:-4]
    if b in bad or(b.endswith(('UP','DOWN','BULL','BEAR')) and b not in('JUP','SYRUP')) or len(x)<600 or x.qv.rolling(30).median().max()<5e6: continue
    p=x.set_index('date').c; p=p.reindex(pd.date_range(p.index[0],p.index[-1])).ffill(); r=p.pct_change(); r=r.where(~(r>=4),0.); dv=evol(r.values); raw=np.nan_to_num(np.where((p>p.shift(30)).values,np.minimum(1,.4/(dv*365**.5)),0.)); w=book(raw,np.nan_to_num(r.values)); w=pd.Series(w,p.index); f=(w.shift(1)*(r-T.shift(1).reindex(p.index)/365)-w.diff().abs()*.0015).iloc[250:]; S.append((f.mean()/f.std()*365**.5 if f.std()>0 else 0.,len(f)/365))
S=np.array(S); O['other coins, Bitcoin rule']=dict(coins=len(S),mean_sharpe=round(S[:,0].mean(),2),sd=round(S[:,0].std(),2),years=round(S[:,1].mean(),1),weighted_by_years=round(float(np.average(S[:,0],weights=S[:,1])),2))
print(json.dumps(O,default=float,indent=0)); put('rest',O)
