from a1lib import *; from a1sum import *
# which half-years make the joint value
for n,R,W in(('unread',U,WU),('doors',D,WD)):
    N=sum(w*series(R,['SB','SG'],k)[0]/max(series(R,['SB','SG'],k)[1].sum(),1) for k,w in W.items())/sum(W.values()); o=np.argsort(-np.abs(N))[:10]; print(n,[(float(yr[i]),round(float(N[i]),2)) for i in o],'without 2008-9 %.2f'%est(R,['SB','SG'],W,(yr<2008)|(yr>=2010))[0],'%.2f'%est(R,['SB','SG'],W,(yr<2008)|(yr>=2010))[1])
# by form since 2013 and 2019
for n,R,W in(('unread',U,WU),('doors',D,WD)):
    for f in('SB','SG'): print(n,f,'to 2012 %.2f (%.2f)'%est(R,[f],W,yr<2013)[:2],'2013 on %.2f (%.2f)'%est(R,[f],W,yr>=2013)[:2],'2019 on',est(R,[f],W,yr>=2019))
# MINT's own markets
b=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',parse_dates=['open_time']); b=b[b.open_time<'2025-07-01'].set_index('open_time').close.resample('D').last().dropna()
g=pd.read_csv('/tmp/solve_fund/yh/GLD.csv',parse_dates=['date']).set_index('date'); g=g[g.index<END].adj
rng=np.random.default_rng(3)
for nm,p,coin,form in(('Bitcoin',b,True,'B'),('gold',g,False,'G')):
    ix=p.index; r,ex=excess(ix,'x',p.values.astype(float),9.); ppy=365. if coin else 252.; e=ew(r**2,20); sw=np.sqrt(e*ppy); med=pd.Series(sw).expanding(60).median().values; c=np.cumprod(1+r); u=trend(c,ppy,form); tgt=.4 if coin else .12
    size=np.minimum(tgt/np.maximum(sw,1e-4),.85); u=np.r_[0,u[:-1]]; size=np.r_[0,size[:-1]]; i=np.flatnonzero(u>0); m=size[i]; 
    for a in(ix[0],pd.Timestamp('2019-01-01')):
        q=ix[i]>=a; T=(ix>=a).sum(); s=lambda x:x[q].sum()/T/math.sqrt((x[q]**2).sum()/T-(x[q].sum()/T)**2)*math.sqrt(ppy)*10
        y=u[i]*ex[i]; n=len(i); tw=[s(y*np.roll(m,int(z))) for z in rng.integers(min(260,.35*n),n-30,300)]; print(nm,form,'from',a.date(),'by swing %.2f constant %.2f random %.2f (%.2f) share of random below %.2f'%(s(y*m),s(y),np.mean(tw),np.std(tw),np.mean(np.array(tw)<s(y*m))))
