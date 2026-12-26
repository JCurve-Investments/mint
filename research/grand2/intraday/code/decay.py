"""Why the premium edge shrank: how spread out the premiums are, and how much return follows each bp."""
from ridge import *
R=[]
for m in months('2020-03',__import__('sys').argv[1]):
    d=get(m);r=np.nan_to_num(d['ret']).astype(float);K,N=r.shape;ok=d['ok'];p=np.where(ok,d['raw_prem']*1e4,np.nan);p=p-np.nanmedian(p,1,keepdims=True)
    k=np.arange(0,K-24,4);y=np.where(ok[k],fwd(d,24,k),np.nan)*1e4;y-=np.nanmean(y,1,keepdims=True)*d['beta'];q=np.clip(p[k],-20,20);g=np.isfinite(q)&np.isfinite(y)
    X=xrank(d['raw_prem'][k],ok[k]);w=neutral(X,d['beta'])
    R.append((m,np.nanmean(np.nanstd(np.clip(p,-50,50),1)),(q[g]*y[g]).sum()/(q[g]**2).sum(),-(w*np.nan_to_num(y)).sum(1).mean(),np.nanmedian(np.nanstd(y,1)),(w*np.nan_to_num(p[k])).sum(1).mean()))
z=pd.DataFrame(R,columns=['m','prem_sd_bp','slope_ret_per_bp','edge_24h_bp','xs_vol_24h_bp','prem_gap_long_short']);z.to_csv(OUT+'decay_monthly.csv',index=False);x=z.assign(y=lambda x:x.m.str[:4]+'H'+((x.m.str[5:].astype(int)+5)//6).astype(str)).groupby('y').mean(numeric_only=True).round(2);print(x.to_string());x.to_json(OUT+'decay.json')
