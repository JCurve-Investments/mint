from sim import *
S=idx
f=pd.read_csv(R+'solve/funding/daily_pair.csv',index_col=0,parse_dates=True)['T1_0.4'].loc[:END]/.4
t=pd.read_csv(R+'solve/monthend/daily_TLT_rule.csv',index_col=0,parse_dates=True).iloc[:,0].loc['2015-10-01':END]
M=.5*(XB+XG);held=.5*(HB+HG);P=f.reindex(S).fillna(0).values;T=t.reindex(S).fillna(0).values;tb=b.tb.values
C=cr.reindex(S).fillna(0).values*.6;on=T!=0
mo=lambda x,i:pd.Series(x,index=i).resample('ME').sum()
def crash(k,mode):
    """k mask; after interest at the T-bill rate of the day"""
    x=C[k];live=(S[k]>='2018-01-01');i=.06*tb[k]*live
    if mode=='recorded':return x-i
    u=np.maximum(x,0);d=np.minimum(x,0);tgt=.003/365*live.sum()
    return u*(tgt+i.sum()-d.sum())/u.sum()+d-i
rng=np.random.default_rng(7)
def gain(x,y):return (x.mean()-x.std()/y.std()*y.mean())*36500
for nm,start in (('Oct 2015 on','2015-10-01'),('Jan 2020 on','2020-01-01')):
  k=S>=start;i=S[k];m=M[k]
  for mode in ('plan','recorded'):
    parts={'pair':.25*P[k],'month end':np.clip(.69-.5*held[k],0,.4)*on[k]*T[k],'crash orders':crash(k,mode)}
    pay=sum(parts.values());D=pd.DataFrame({'MINT full':mo(m,i),**{n:mo(x,i) for n,x in parts.items()},'together':mo(pay,i)})*100
    w=D['MINT full'].sort_values().index[:10];sw=D.std()*12**.5;tot=D.loc[w].sum()
    print('=====',nm,'crash at',mode)
    if mode=='plan':print(D.loc[w].round(2))
    print(pd.DataFrame({'sum of ten':tot,'yearly swing':sw,'ratio':tot/sw,'a year':D.mean()*12,'link MINT':D.corr()['MINT full']}).round(2))
    yrs=len(i)/365.25
    def st(x):
        v=np.cumprod(1+x+tb[k]);return v[-1]**(1/yrs)-1,(1-v/np.maximum.accumulate(np.r_[1,v])[1:]).max()
    for lab,x in (('mix',.5*m+pay),('mix without crash orders',.5*m+pay-parts['crash orders'])):
        n=len(x);bo=[]
        for _ in range(4000):
            ix=((rng.integers(0,n,n//91+1)[:,None]+np.arange(91))%n).ravel()[:n];bo.append(gain(x[ix],m[ix]))
        r,d=st(x);ms=brentq(lambda z:st(z*m)[0]-r,.1,2)
        print(f'  {lab}: {100*r:.1f}% a year fall {100*d:.1f}; MINT {ms:.2f} same return fall {100*st(ms*m)[1]:.1f}; equal swing (MINT {x.std()/m.std():.2f}) gain {gain(x,m):+.2f} ({np.std(bo):.2f})')
