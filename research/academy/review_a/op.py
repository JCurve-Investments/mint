from mysim import *
M=realM('real'); on=(DAYS>='2020-01-01')&(DAYS<='2025-06-26'); f=M['ir'][on]; a=pd.Series(M['fund']).rolling(30,min_periods=1).mean().shift(1).fillna(.03).values; s=np.where(a>M['ir']*365,.375,.30); print('switches',(np.diff(s[on])!=0).sum(),'days at .30',(s[on]==.3).sum(),'mean of funding less bills (day of) while at .30, %',100*(M['fund']-M['ir']*365)[on][s[on]==.3].mean(),'gross gain a year',-.075*100*((M['fund']-M['ir']*365)[on]*(s[on]==.3)).mean())
for m in(1.,0.):
    b,cb,_,_=run(M,mult=m); x,cx,_,_=run(M,op=True,mult=m); print('mult',m,'raw',cagr(x[on])-cagr(b[on]),'equal',equal(x[on],b[on],f),'cost diff',100*365*(cx-cb)[1:][on].mean()); y=pd.Series(100*(x-b)[on],DAYS[on]).groupby(lambda t:t.year).sum(); print(y.round(2).to_dict())
    n=len(f); g=np.random.default_rng(3); ix=((g.integers(0,n,(1500,n//91+1))[...,None]+np.arange(91))%n).reshape(1500,-1)[:,:n]; print('err',equal(x[on][ix],b[on][ix],f[ix]).std())
