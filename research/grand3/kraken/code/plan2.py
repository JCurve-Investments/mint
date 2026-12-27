"""Which pair and gate block needs Kraken's trades: Binance low against its own reference (Binance data only). Writes the download list."""
from eng import *
import random
J=json.load(open('../out/days.json'));U=json.load(open('../out/universe.json'));NM=json.load(open('../out/names.json'));R=[];M=None
for d in sorted(J['order']):
    m=d[:7]
    if M!=m: Z,b0,src=bin_month(m,[bin_name(NM[k],m) for k in U[m]]);L,age=carry(Z[:,:,3].astype('f8'));M=m
    g=sorted(np.array(J['gate'][d])-b0);bl=[[g[0]]]
    for t in g[1:]: bl[-1].append(t) if t-bl[-1][-1]<=20 else bl.append([t])
    for b,q in enumerate(bl):
        q=np.array(q);j=((q-1)//5)*5-1
        for i,k in enumerate(U[m]):
            x=Z[i,q,2]/L[i,j]-1 if src[i] else np.array([np.nan]);R.append(dict(day=d,block=b,k=k,ws=NM[k],r=i,a=int(q[0])+b0,b=int(q[-1])+b0,n=len(q),dip=float(np.nanmin(x)) if np.isfinite(x).any() else np.nan,vol=float(np.nansum(Z[i,q,4]))))
r=pd.DataFrame(R);r.to_parquet(D+'blocks.parquet');print('blocks',r.groupby(['day','block']).ngroups,'pair-blocks',len(r))
for c in(.03,.04,.05,.08): z=r[(r.dip<=-c)|r.dip.isna()];print(c,len(z),'days',z.day.nunique(),'minutes',int((z.b-z.a+1).sum()),'of',int((r.b-r.a+1).sum()),'BTC/ETH',int(z.r.lt(2).sum()),'not on Binance',int(z.dip.isna().sum()))
