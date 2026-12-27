import pandas as pd,numpy as np
R="/tmp/e8/raw/";END=pd.Timestamp("2025-07-01")
p=pd.read_parquet(R+"income/perp.parquet");print(p.dtypes.to_dict(),p.shape,p.date.max())
f=pd.read_parquet(R+"income/funding.parquet");print(f.shape,pd.to_datetime(f.t,unit="s").max(),pd.to_datetime(f.t%86400,unit="s").dt.hour.value_counts().to_dict())
print(pd.read_csv(R+"t3/dtb3.csv").tail(3))
g=pd.read_csv(R+"y_GLD.csv",parse_dates=["t"]).set_index("t").close;g=g[g.index<END]
q=pd.read_parquet(R+"dd/gold_day.parquet");q=q[q.index<END]
for s in (0,1):
  a=q[q.dec].px.copy();a.index=a.index-pd.Timedelta(days=s);j=pd.concat([a,g],axis=1).dropna();print(s,len(a),len(j),j.pct_change().corr().iloc[0,1], (j.iloc[:,0]/j.iloc[:,1]).iloc[[0,1000,-1]].tolist())
b=pd.read_parquet(R+"dd/btc6.parquet").px;b=b[b.index<END]
c=pd.read_parquet(R+"income/coins.parquet");c=c[(c.s=="BTCUSDT")&(c.date<END)].set_index("date").c
x=b[b.index.hour==0];x.index=x.index-pd.Timedelta(days=1);j=pd.concat([x,c],axis=1).dropna();print("btc diff",(j.iloc[:,0]/j.iloc[:,1]-1).abs().describe())
print("btc6 gaps",b.index.to_series().diff().value_counts().head(3).to_dict())
