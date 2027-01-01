from my import *
def settle(d,end):
    D=pd.bdate_range(d.index[0].normalize(),d.index[-1].normalize()); start=shift(end,-30)
    c=px(d,D,end); ok=c.notna()
    s1=px(d,D,shift(end,-31)); a=px(d,D,start); D2=D[(c.notna()&a.notna()&s1.notna())]
    c,s1,a=c[D2],s1[D2],a[D2]; sig=np.log(s1/c.shift()); gap=pd.Series(D2,D2).diff().dt.days; sig[gap>5]=np.nan
    sw=((sig**2).shift().rolling(60,min_periods=40).mean())**.5
    p=np.sign(sig)*np.log(c/a)*1e4; z=sig.abs()/sw
    return pd.DataFrame(dict(p=p,z=z,sig=sig))
