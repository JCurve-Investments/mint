"""Frontier with the audited spread (14, 5.8): sizes of 2, 5, 6 with T-bills; typical, 1-in-5 and 1-in-20 falls."""
import sys; sys.path.insert(0,'/home/user/mint/research/round4/final/code'); sys.dont_write_bytecode=True
from sim import *
OX=REP+'engineer/core/out/'; M=world(); S=shapes(M); SG=np.round(np.arange(.04,1.001,.04),2); fam={'refined MINT + T-bills':lambda s:dict(M=s,cheap=s),'full trend + T-bills':lambda s:dict(L=s,cheap=s),'full trend, corrected brake, crash orders in proportion':lambda s:dict(E=s,cheap=s,crash=s)}
Ws=[f(s) for f in fam.values() for s in SG]; o=run(S,Ws,B=6000,mid=14.,sd=5.8); rows=[]; F=(1,2,3,5,7.5,10,15); n=len(SG)
for i,k in enumerate(fam):
    z=o[i*n:(i+1)*n]; med=np.median(z[:,:,0],1); p10=np.quantile(z[:,:,0],.1,1); p90=np.quantile(z[:,:,0],.9,1)
    for nm,q in(('typical',.5),('1 in 5',.8),('1 in 20',.95)):
        f=np.maximum.accumulate(np.quantile(z[:,:,1],q,axis=1))
        for t in F: s=np.interp(t,f,SG); rows.append((k,nm,t,s if f[0]<=t<=f[-1] else np.nan,np.interp(t,f,med) if f[0]<=t<=f[-1] else np.nan,np.interp(t,f,p10),np.interp(t,f,p90),f[0]))
R=pd.DataFrame(rows,columns='family judged target size central pess opt smallest_fall'.split()); R.to_csv(OX+'frontier.csv',index=False,float_format='%.2f'); print(R.pivot_table(index=['family','judged'],columns='target',values='central').round(1).to_string()); print(R.pivot_table(index=['family','judged'],columns='target',values='size').round(2).to_string())
