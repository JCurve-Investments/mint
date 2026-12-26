"""Unregistered look at one descriptive line that had the same sign twice: on Fed days go with Bitcoin's first minute and hold a day."""
from design3 import *
F=fed(); A=arr('BTC'); i=ix(F.t); O={}; rg=np.random.default_rng(3)
for c in ('BTC','ETH','PAXG'):
    B=arr(c); f1=ret(A,i,0,1)
    for h in (30,60,240,720,1440,2880):
        x=np.sign(f1)*ret(B,i,1,1+h); k=np.isfinite(x)&(f1!=0); a=cl(x[k],F.t[k]); O[f'{c}_{h}']=[float(v) for v in a]; print(c,h,np.round(a,1),end=' | ')
    print()
x=np.sign(ret(A,i,0,1))*ret(A,i,1,1441); r=ret(A,i,1,1441); y=np.sort(x); print('drop best 3',cl(np.sort(x)[:-3],F.t[:-3])[:2],'median',np.median(x),'hit',(x>0).mean())
s=np.array([(rg.choice([-1,1],len(r))*r).mean() for _ in range(20000)]); O['sign_flip_p']=float((s>=x.mean()).mean()); O['drop_best3']=float(y[:-3].mean()); O['hit']=float((x>0).mean()); print('p',O['sign_flip_p']); print(pd.Series(x).groupby(F.t.dt.year).agg(['mean','size']).round(0).T.to_string())
f1=ret(A,i,0,1); print('by size of first move <10,10-30,>30',[np.round(cl(x[q],F.t[q]),0) for q in (np.abs(f1)<10,(np.abs(f1)>=10)&(np.abs(f1)<30),np.abs(f1)>=30)])
# ordinary days at 14:00: every day without a release
d=pd.date_range('2017-09-01','2025-06-28',freq='D'); t=(d+pd.Timedelta(hours=14)).tz_localize('America/New_York').tz_convert('UTC'); t=t[~np.isin(t.date,list(F.t.dt.date))&(t.dayofweek<5)]; j=ix(t); z=np.sign(ret(A,j,0,1))*ret(A,j,1,1441); O['ordinary_days']=[float(v) for v in cl(z,t)]; print('ordinary weekdays 14:00',np.round(cl(z,t),1))
json.dump(O,open('out/fedcheck.json','w'),indent=0)
g=np.sign(ret(A,i,0,1)); print('share long',(g>0).mean(),'Fed day drift',np.round(cl(r,F.t),1),'long side',np.round(cl(r[g>0],F.t[g>0]),1),'short side',np.round(cl(-r[g<0],F.t[g<0]),1)); pm=np.array([(rg.permutation(g)*r).mean() for _ in range(20000)]); O['permute_sign_p']=float((pm>=x.mean()).mean()); print('permuted signs p',O['permute_sign_p'])
D=x-11; O['net_mean']=float(D.mean()); O['sharpe']=float(D.mean()/D.std(ddof=1)*(len(D)/7.8)**.5); O['points_a_year']=float(D.sum()/7.8/100); O['long_side']=[float(v) for v in cl(r[g>0],F.t[g>0])]; O['short_side']=[float(v) for v in cl(-r[g<0],F.t[g<0])]; O['delay']={d:[float(v) for v in cl(g*ret(A,i,d,d+1440),F.t)] for d in (2,5,15,30,60)}; print({k:np.round(v,0) for k,v in O['delay'].items()},O['sharpe'],O['points_a_year'])
px=A[3]; q=i-i%1440; mom=px[q]>px[np.clip(q-43200,0,None)]; print('days MINT trend long',mom.mean(),'trade corr with MINT day return',np.corrcoef(x,np.where(mom,r,0))[0,1])
json.dump(O,open('out/fedcheck.json','w'),indent=0)
