"""Size table again if future returns are lower than the past (about 14% a year at full size, FUNDAMENTAL-1): a constant is taken off every day. Added after the report."""
import sys; sys.path.insert(0,"/home/user/mint/research/dd"); from dd import *
M=real(); V=pd.read_parquet(f"{RAW}/dd/versions.parquet"); r=rf(M).reindex(V.index).values; x=V["MINT"].values; j=boot(len(V),4000,seed=21)
def shift(t):
    lo,hi=0.,.003
    for _ in range(50):
        m=(lo+hi)/2
        if cagr(x-m)>t: lo=m
        else: hi=m
    return m
for t in (None,.22,.14,.09):
    y=x if t is None else x-shift(t)
    ex=y-r; print("full-size cagr",t,"sharpe over cash %.2f"%(ex.mean()/ex.std()*(len(x)/((V.index[-1]-V.index[0]).days/365.25))**.5))
    for k in (.3,.4,.5,.6,.8,1.,1.5,1.8,2.):
        Y=scale(y[j],r[j],k); f=mdd(Y); g=cagr(Y)
        print(k,"ret %.1f typ %.1f 1in20 %.1f p<10 %.3f A %.3f B %.3f C %.3f"%(100*cagr(scale(y,r,k)),100*np.median(f),100*np.quantile(f,.95),(f<.1).mean(),((f<.1)&(g>=.25)).mean(),((f<.075)&(g>=.25)).mean(),((f<.05)&(g>=.25)).mean()))
