from own import *
M=mint(); G=px().gold; E=pd.read_parquet(f"{RAW}/t3/exposure.parquet").gold
g=pd.read_csv(f"{RAW}/b1/GLD.csv",index_col=0,parse_dates=True) if os.path.exists(f"{RAW}/b1/GLD.csv") else None
S=[d for d in G.index if G[d]!=0 and d>=pd.Timestamp("2015-07-20")]
a=pd.DataFrame(dict(m=M.gold.shift(-1).reindex(S),x=(E*G).reindex(S),h=E.reindex(S),hp=E.shift(1).reindex(S),r=G.reindex(S))).dropna(); a=a[a.h>0]
a["res"]=a.m-a.x; print("corr",a.m.corr(a.x),"slope",np.polyfit(a.x,a.m,1)); print(a.loc[a.res.abs().nlargest(12).index].round(5))
print("share of sessions where booked = holding x GLD within 2bp:",float((a.res.abs()<2e-4).mean()))
by=a.groupby(a.index.year).apply(lambda q:pd.Series(dict(corr=q.m.corr(q.x),match=(q.res.abs()<2e-4).mean(),mint=36500*q.m.sum()/365/ (len(q)/252),mine=36500*q.x.sum()/365/(len(q)/252)))); print(by.round(3))
