"""Why do calls lose? Size of false rises against the price of the call."""
from trend import *
for a in('btc','gold'):
    X=surface(a); r0=twin(X,a); u,s=spells(X); y=YR[a]; T=30/365; out=[]
    for k in np.unique(s[u]):
        i=np.flatnonzero(s==k); S0=X.close.iloc[i[0]]; path=np.r_[X.close.values[i],X.close.values[i[-1]]*(1+X.ret.values[i[-1]])]/S0-1; out.append(dict(days=X.day.values[i].sum(),pnl=r0[i].sum(),end=path[-1],low=path.min(),prem=bs(1+X.carry.iloc[i[0]]*T,1,X.a30.iloc[i[0]],T)*np.ceil(X.day.values[i].sum()/28),prem1=bs(1+X.carry.iloc[i[0]]*T,1,X.a30.iloc[i[0]],T),worstday=X.ret.values[i].min()))
    D=pd.DataFrame(out); b=D.pnl<0; print(a,'false',b.sum(),'true',(~b).sum()); print(D.groupby(b).agg(['median','mean']).round(3).T.unstack().to_string()); print(' false rises whose coin loss passed the price of one call:',int((-D.end[b]>D.prem1[b]).sum()),'of',int(b.sum()),'| worst day inside any false rise',round(D.worstday[b].min(),3)); print(' share of false rises over inside 20 days',round((D.days[b]<=20).mean(),2),'true',round((D.days[~b]<=20).mean(),2))
    iv=X.a30; rv=np.sqrt((np.log(X.close).diff()**2)[::-1].rolling(30 if a=='btc' else 21).mean()[::-1].shift(-1)*y); on=X.u>.05; print(' implied minus later swing, points: engine on %.1f, off %.1f; first 20 days %.1f'%(100*(iv-rv)[on].mean(),100*(iv-rv)[~on].mean(),100*(iv-rv)[on&((on.groupby((on!=on.shift()).cumsum()).cumcount()<20))].mean()))
