from my import *
# ---- R3 own version on coins
A=pd.read_parquet(RAW+"/allcoins/coins.parquet",columns=["date"]); assert pd.to_datetime(A.date).max()<LOCK; A=pd.read_parquet(RAW+"/allcoins/coins.parquet"); A["date"]=pd.to_datetime(A.date); A=A.sort_values(["s","date"]); print("symbols",A.s.nunique(),sorted(A.s.unique())[:12]); gap=(A.groupby("s").date.diff().dt.days>=3).groupby(A.s).cumsum(); A["s"]=A.s+"#"+gap.astype(str)
days=pd.date_range(A.date.min(),"2025-06-30"); C=A.pivot(index="date",columns="s",values="c").reindex(days); Qv=A.pivot(index="date",columns="s",values="qv").reindex(days); med90=Qv.rolling(90,min_periods=90).median(); age=Qv.notna().cumsum(); eval_=pd.date_range("2018-01-01","2025-06-30"); W=pd.DataFrame(0.,eval_,C.columns)
for m in pd.date_range("2018-01-01","2025-06-01",freq="MS"): y=m-D; v=med90.loc[y][(age.loc[y]>=200)&Qv.loc[y].notna()].dropna().nlargest(30); W.loc[(W.index>=m)&(W.index<m+pd.offsets.MonthBegin(1)),v.index]=1/max(len(v),1)
W=W.loc[:,(W>0).any()]; px=C[W.columns].ffill(); R=px.pct_change(fill_method=None).fillna(0); on=(px>px.shift(30))
vol=np.sqrt((R.where(C[W.columns].notna())**2).ewm(halflife=20,adjust=False).mean()*365); base=on*np.clip(.4/vol,0,.85).fillna(0)
o=on.values; P=px.values; f=np.zeros(P.shape); e0=np.full(P.shape[1],np.nan); was=np.zeros(P.shape[1],bool)
for i in range(len(P)): e0=np.where(o[i]&~was,P[i],e0); f[i]=np.where(o[i],np.where(P[i]<e0,.5,1),0); was=o[i]
sh=lambda x:x.mean()/x.std()*365**.5; gn=lambda a,b:100*(sh(b)-sh(a))*a.std()*365**.5
def pnl(w,c): h=w.shift(1).fillna(0); return ((h*R-h.diff().abs().fillna(0)*c-h*.03/365).reindex(eval_)*W).sum(axis=1)
half=pd.DataFrame(f,px.index,px.columns)
for c in (0,.0015,.003): a,b=pnl(base,c),pnl(base*half,c); print("R3 coins, no brake/band, cost",c,"gain",round(gn(a,b),2),"base sharpe",round(sh(a),2))
beh=(half==.5)&(W.reindex(px.index).fillna(0)>0); ah=(half==1)&(W.reindex(px.index).fillna(0)>0); nx=R.shift(-1); print("next-day return %: behind",round(100*np.nanmean(nx.values[beh.values]),3),"ahead",round(100*np.nanmean(nx.values[ah.values]),3),"share behind",round(beh.values.sum()/(beh.values.sum()+ah.values.sum()),2))
# ---- R7 own version
q=pd.read_csv(RAW+"/etf22b.csv",index_col=0,parse_dates=True).ffill(limit=5); assert q.index.max()<LOCK; r=q.pct_change(fill_method=None); a50,a200=q.rolling(50).mean(),q.rolling(200).mean(); ok=a200.notna(); iv=(1/r.rolling(60).std()).where(ok); w0=(iv.div(iv.sum(axis=1),axis=0)*(a50>a200)).fillna(0); st_=((a50/a200-1)/(r.rolling(200).std()*10)).clip(0,1).fillna(0); w1=(iv*st_).fillna(0); r0=r.fillna(0)
tb={2008:1.4,2009:.15,2010:.13,2011:.05,2012:.08,2013:.05,2014:.03,2015:.05,2016:.3,2017:.95,2018:1.95,2019:2.1,2020:.36,2021:.04,2022:2.0,2023:5.1,2024:5.0,2025:4.2}; cash=pd.Series([tb.get(y,3)/100/252 for y in q.index.year],q.index)
lv=[];w1s=w1*0; gross=[]
for i in range(260,len(q)):
    S=np.cov(r0.values[i-59:i+1].T); lv.append(np.sqrt(w0.values[i]@S@w0.values[i])); z=w1.values[i]; sd=np.sqrt(z@S@z)
    if sd>0: w1s.iloc[i]=z*min(np.mean(lv)/sd,1.5/z.sum())
def go(w,c): h=w.shift(2).fillna(0); return ((h*r0).sum(axis=1)-h.diff().abs().sum(axis=1)*c+(1-h.sum(axis=1))*cash)["2008-01-01":]
s2=lambda x:x.mean()/x.std()*252**.5
for c in (0,.001,.002): a,b=go(w0,c),go(w1s,c); print("R7 cost",c,"gain (raw Sharpe)",round(100*(s2(b)-s2(a))*a.std()*252**.5,2),"vol base/new",round(100*a.std()*252**.5,2),round(100*b.std()*252**.5,2),"gross",round(w0['2008':].sum(axis=1).mean(),2),round(w1s['2008':].sum(axis=1).mean(),2),"share of days at 1.5 cap",round((w1s['2008':].sum(axis=1)>1.499).mean(),2))
