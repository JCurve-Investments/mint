from own import *
M=mint(); P=px(); T=tb()
print("parts sum to best:",float((.5*(M.btc+M.carry+M.gold)-M.best).abs().max()))
print("MINT a year %:",36500*M.best.mean(),"risk",100*M.best.std()*365**.5,"tbill",36500*T.reindex(M.index).mean())
# does any part contain interest on idle cash?
for a,h,r in (("btc","hb",P.btc),("gold","hg",P.gold.shift(1))):
    r=r.reindex(M.index).fillna(0); flat=M[h]==0; print(a,"share flat",float(flat.mean()),"mean return on flat days %/yr",36500*float(M[a][flat].mean()))
    k=M[h]>0; q=np.linalg.lstsq(np.c_[(M[h]*r)[k],M[h][k]],M[a][k],rcond=None)[0]; print("   fit on held days: slope",q[0],"charge per unit held %/yr",36500*q[1])
    j=k&(M[h].diff().abs()<1e-9)&(M[h].shift(-1).sub(M[h]).abs()<1e-9); e=(M[a]-M[h]*r)[j]/M[h][j]; print("   on days with unchanged holding: median residual %/yr",36500*e.median(), "n",int(j.sum()))
for l in range(0,4): print("gold lag",l,round(float((M.gold).corr((pd.read_parquet(f'{RAW}/t3/exposure.parquet').gold.shift(l)*P.gold.shift(l)).reindex(M.index))),4))
wk=M.gold.groupby(M.index.dayofweek).agg(lambda s:(s.abs()>5e-5).mean()); print("gold part non-zero by weekday (0=Mon)",wk.round(2).to_dict())
print("carry non-zero before July 2020?",float((M.carry[:'2020-06-30']+.01/365).abs().max()),36500*M.carry[:'2019-12-31'].mean(),36500*M.carry['2020-07-01':].mean())
print("last days"); print(M.tail(3).to_string())
