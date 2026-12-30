from spec import *; import real,json,runw
def full(r,l,c,yr,d):
    x=r-c; dn=np.sqrt((np.minimum(x,0)**2).mean()); e=np.r_[1,np.cumprod(1+r)]; pk=np.maximum.accumulate(e); low=100*(1-(e[:-1]*(1+l))/pk[:-1]).max(); u=e<pk*(1-1e-12); i=np.arange(len(e)); last=np.maximum.accumulate(np.where(~u,i,0)); y={int(k):100*float(np.prod(1+r[d.year==k])-1) for k in sorted(set(d.year))}
    return dict(ret=cagr(r,yr),fall=fall(r),inside=max(low,fall(r)),sharpe=x.mean()/x.std()*yr**.5,sortino=x.mean()/dn*yr**.5,recovery_months=(i-last).max()/yr*12,years=y,losing_months=100*float((pd.Series(r,d).resample('ME').apply(lambda z:np.prod(1+z)-1)<0).mean()))
O={}
K={}
for a,W in(('btc',real.btc()),('gold',real.gld())):
    w,V=weights(W); r,l=one(W,w['E1'],V); d=W['days']; yr=YR[a]; c=W['ir']/yr; W2=dict(W); W2['hurt']=W['hurt']*0; r0,_=one(W2,w['E1'],V); K[a]=(r,l,c,d)
    for s in('2015-10-01','2020-01-01'): i=np.asarray(d>=s)&np.asarray(d<='2025-06-26'); O[a+s[:4]]=full(r[i],l[i],c[i],yr,d[i])|dict(cost=cagr(r0[i],yr)-cagr(r[i],yr),invested=100*float(np.abs(w['E1'][::PPD[a]][:len(i)][i]).mean()))
r,l,c,d=K['btc']; g=pd.Series(K['gold'][0],K['gold'][3]).reindex(d).fillna(0).values; gl=pd.Series(K['gold'][1],K['gold'][3]).reindex(d).fillna(0).values
for s in('2015-10-01','2020-01-01'): i=np.asarray(d>=s)&np.asarray(d<='2025-06-26'); O['both'+s[:4]]=full((.5*r+.5*g)[i],(.5*l+.5*gl)[i],c[i],365.,d[i])
for k,v in O.items(): print(k,{a:(round(b,2) if not isinstance(b,dict) else {y:round(z,1) for y,z in b.items()}) for a,b in v.items()})
json.dump(O,open('out_stats.json','w'),default=float)
