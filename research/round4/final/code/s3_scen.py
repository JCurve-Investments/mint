"""Catastrophes: every rule re-run on a changed world, from many past start days."""
from sim import *; J2=json.load(open(OUT+'s2.json')); s9=J2['share of the rival']; W_['9']=dict(L=s9,cheap=s9)
M=world(); I=allin(M); base=past(M,I,share9=s9); NN=list(NAMES); R=[]; starts=[DAYS.get_loc(d) for d in pd.date_range('2020-01-15','2024-06-20',freq='33D')]; print(len(starts),'starts')
def hit(d,btc=1.,gold=1.,crash=None,fund=None,days=365):
    Q=NS(**vars(M)); i=24*d+1
    if btc!=1: Q.p=M.p.copy(); Q.p[i:]*=btc; Q.L=M.L.copy(); Q.H=M.H.copy(); Q.L[i:]*=btc; Q.H[i:]*=btc; Q.L[i-1]=min(Q.p[i-1],Q.p[i]); Q.H[i-1]=max(Q.p[i-1],Q.p[i])
    if gold!=1: Q.g=M.g.copy(); Q.g[DAYS[d]:]*=gold
    if crash is not None: Q.kd=M.kd.copy(); Q.kd[d]=crash
    if fund is not None: Q.fund=M.fund.copy(); Q.fund[d:d+days]=fund
    return Q
SC={'Bitcoin -50% in an hour':(dict(btc=.5),{}),'the same with gold -15%':(dict(btc=.5,gold=.85),{}),'the same with the crash book full and halved':(dict(btc=.5,gold=.85,crash=-.5),{}),'the same and one exchange fails':(dict(btc=.5,gold=.85,crash=-.5),dict(phi=.5,evK=1/3)),'the same and both exchanges fail':(dict(btc=.5,gold=.85,crash=-.5),dict(phi=1.,evK=2/3)),'one exchange fails, prices as they were':({},dict(phi=.5,evK=1/3)),'both exchanges fail, prices as they were':({},dict(phi=1.,evK=2/3)),'crash book full and halved, alone':(dict(crash=-.5),{}),'broker frozen 182 days':({},dict(fz=182)),'funding -5% for a year':(dict(fund=-.05),{})}
o={(s,n):[] for s in SC for n in NN}; closed={s:0 for s in SC}
for d in starts:
    for s,(w,e) in SC.items():
        Q=hit(d,**w) if w else M; I2=allin(Q) if ('btc' in w or 'gold' in w) else I; e=dict(e); 
        if 'fz' in e: e=dict(fa=24*d,fb=24*(d+e['fz']))
        elif e: e['ev']=24*d+2
        P=past(Q,I2,share9=s9,ev=e)
        if hasattr(P['5'],'R'): closed[s]+=P['5'].R.closed.iloc[-1]>0
        for n in NN:
            a=P[n].r.values; b=base[n].r.values; f=lambda h:100*(np.prod(1+a[d:d+h])/np.prod(1+b[d:d+h])-1); o[s,n].append((f(2),f(182),f(365),fall(a[d:d+365])))
T_=[]
for (s,n),v in o.items(): v=np.array(v); T_.append(dict(scenario=s,candidate=NAMES[n],id=n,first_two_days_mean=v[:,0].mean(),first_two_days_worst=v[:,0].min(),after_half_year_mean=v[:,1].mean(),after_half_year_worst=v[:,1].min(),after_a_year_mean=v[:,2].mean(),after_a_year_worst=v[:,2].min(),fall_in_the_year_median=np.median(v[:,3]),fall_in_the_year_worst=v[:,3].max(),short_closed_starts=closed[s] if n=='5' else np.nan))
# three-year worlds: 28-day blocks of real hours since 2020 (weekdays kept), Bitcoin's total forced, gold's at the T-bill rate
N3=1092; WU=420; a0=DAYS.get_loc(T('2020-01-06')); hourR=np.diff(np.log(M.p)).reshape(ND,24); hh=np.log(M.H/M.p[:-1]).reshape(ND,24); ll=np.log(M.L/M.p[:-1]).reshape(ND,24); gc=M.g.reindex(pd.date_range(M.g.index[0],DAYS[-1])).ffill().reindex(DAYS).values; gr=np.r_[0,np.diff(np.log(gc))]; ses=DAYS.isin(M.g.index); s0=ND-N3
def made(rng,tot):
    nb=N3//28; b=a0+28*rng.integers(0,(ND-a0)//28-1,nb)+0; j=(b[:,None]+np.arange(28)).ravel(); wu=a0+7*rng.integers(0,(ND-a0-WU)//7-1)+np.arange(WU); ix=np.r_[np.arange(ND-N3-WU),wu,j]; ix[:ND-N3-WU]=np.arange(ND-N3-WU); r=hourR[ix].copy(); q=r[-N3:]; q+=(np.log(tot)-q.sum())/q.size; g=gr[ix].copy(); u=g[-N3:]; u[ses[ix][-N3:]]+=(M.ir[ix][-N3:].sum()-.004*3-u.sum())/ses[ix][-N3:].sum()
    Q=NS(**vars(M)); Q.p=M.p[0]*np.exp(np.r_[0,np.cumsum(r.ravel())]); Q.H=Q.p[:-1]*np.exp(hh[ix].ravel()); Q.L=Q.p[:-1]*np.exp(ll[ix].ravel()); Q.H=np.maximum(Q.H,np.maximum(Q.p[1:],Q.p[:-1])); Q.L=np.minimum(Q.L,np.minimum(Q.p[1:],Q.p[:-1])); gp=pd.Series(gc[0]*np.exp(np.cumsum(g)),DAYS); Q.g=pd.concat([M.g[:D0-pd.Timedelta('1D')],gp[ses[ix]]]); Q.ir=M.ir[ix]
    for k in('kd','km','sh','res','cat','glow'): setattr(Q,k,getattr(M,k)[ix])
    Q.sh=np.where(np.arange(ND)>=s0,Q.sh-M.sh[a0:].mean()+.9/.25*100/36500*1.,Q.sh); return Q       # new contracts at their planned level: .9 a year at .25% each
rng=np.random.default_rng(3); dts=str(DAYS[s0].date())
for nm,tot in(('three years, Bitcoin ends where it began',1.),('three years, Bitcoin ends 60% lower',.4)):
    v={n:[] for n in NN}
    for _ in range(150):
        Q=made(rng,tot); P=past(Q,share9=s9); 
        for n,d in FLOOR.items(): P[n]=floored(P['5'],Q.ir,d,a=dts)
        for n in NN: x=P[n].r.values[s0:]; v[n].append((cagr(x),fall(x)))
    for n in NN: z=np.array(v[n]); T_.append(dict(scenario=nm,candidate=NAMES[n],id=n,return_a_year_median=np.median(z[:,0]),return_a_year_1in10=np.quantile(z[:,0],.1),chance_of_loss=100*(z[:,0]<0).mean(),fall_median=np.median(z[:,1]),fall_1in10=np.quantile(z[:,1],.9)))
S=shapes(M,I); o=run(S,[W_['5' if n=='5b' else n] for n in NN],FL=[FLOOR.get(n,0) for n in NN],mode='dead',B=3000,sd=0.,mid=0.)
for n,q in zip(NN,o): T_.append(dict(scenario='trend dead from the start, 5.5 years',candidate=NAMES[n],id=n,return_a_year_median=np.median(q[:,0]),return_a_year_1in10=np.quantile(q[:,0],.1),chance_of_loss=100*(q[:,0]<0).mean(),fall_median=np.median(q[:,1]),fall_1in10=np.quantile(q[:,1],.9)))
Q=pd.DataFrame(T_); Q.to_csv(OUT+'scenarios.csv',index=False,float_format='%.2f'); pd.set_option('display.width',250,'display.max_rows',400,'display.max_columns',30); print(Q.drop(columns='candidate').round(1).to_string()); print(closed)
