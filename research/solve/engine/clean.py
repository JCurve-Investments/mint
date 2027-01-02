"""Description: old US funds with days left out on which the fund moved over 2% away from what the 10-year yield implies (size set by past link). Such days are unrecorded payouts, whatever month they fall in."""
import sys; sys.path.insert(0,'/home/user/mint/research/solve/engine'); from mend import *
y=pd.read_csv('/tmp/third_raw/f_DGS10.csv',index_col=0,parse_dates=True,na_values='.').iloc[:,0].dropna()/100; D=(1-(1+y/2)**-20)/y; yr=-D.shift()*y.diff(); O={}
for s in L:
    r=mended(s)[:'2002-07-31']; q=yr.reindex(r.index).fillna(0); be=r.clip(-.02,.02).cov(q)/q.var(); bad=(r-be*q).abs()>.02; print(s,'days left out',int(bad.sum()),[str(d.date()) for d in r.index[bad]][:12]); O[s]=ev(r.where(~bad,be*q),.0004)
u=pd.DataFrame(O).mean(axis=1)['1986':'2002-07']; g=full(); g['us_old']=u.reindex(g.index); print('US old clean',f(u),' T3 clean',f(g.mean(axis=1)),'abroad alone',f(g.drop(columns='us_old').dropna(how='all').mean(axis=1)))
g2=full(2); g2['us_old']=(u-0).reindex(g2.index); O2=u; print('by fund',{s:f(O[s]['1986':]) for s in O})
V={}
for s in L:
    r=mended(s)[:'2002-07-31']; q=yr.reindex(r.index).fillna(0); be=r.clip(-.02,.02).cov(q)/q.var(); V[s]=ev(r.where((r-be*q).abs()<=.02,be*q),.0008)
g2=full(2); g2['us_old']=pd.DataFrame(V).mean(axis=1)['1986':'2002-07'].reindex(g2.index); x=g.mean(axis=1); print('double cost clean',f(g2.mean(axis=1)),'since 2015',f(x['2015':])); x.to_csv(E0+'monthly_T3_clean.csv')
print('worst months',(100*u).nsmallest(3).round(1).to_dict())
