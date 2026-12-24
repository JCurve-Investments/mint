from acct import *
print(G.head(3)); print(G['2024-12-20':'2025-01-08']); print(sess.index[-5:],GPX[-3:])
d=json.load(open(f"{TM}/replay_hybrid_gold.json"))["days"]
for i in range(0,6): print(d[i][:3],d[i][6])
gp=pd.Series([x[1] for x in d],pd.to_datetime([x[0] for x in d]))
for s in (0,1): 
    a=GPX.copy(); a.index=a.index-D*s; j=pd.concat([gp,a],axis=1).dropna(); print('shift',s,(j.iloc[:,0]/j.iloc[:,1]).describe()[['std','min','max']].round(4).to_dict())
X=pd.read_parquet("/tmp/audit/engine_series.parquet"); X['best']=.5*(X.btc+X.carry+X.gold)
for a,b in (('2020-01-01','2025-06-26'),('2016-01-01','2025-06-30')):
    print(a,{k:round(v,2) for k,v in STATS(X.best[a:b].values).items()})
    for s in (-1,1,-2): 
        y=.5*(X.btc+X.carry+X.gold.shift(s).fillna(0)); print('  gold shift',s,{k:round(v,2) for k,v in STATS(y[a:b].values).items()})
