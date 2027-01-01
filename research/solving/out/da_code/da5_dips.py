import io,contextlib,warnings;warnings.filterwarnings('ignore')
with contextlib.redirect_stdout(io.StringIO()): from da3_panic import *
x=S['index dips'].loc['2015-09-20':]
for k in('index dips','breadth trend','carry','share strength','month end','bitcoin dips'): 
    v=S[k].loc['2015-09-20':];print(k,'share of nonzero days Mon..Sun',(v!=0).groupby(v.index.dayofweek).mean().round(2).tolist())
ds=np.log(spy).diff()
print('index dips link by weekday with same trading day / previous trading day:')
xt=x[x.index.dayofweek<5]
d=pd.concat([xt.rename('x'),ds.rename('s'),ds.shift(1).rename('p')],axis=1).dropna();d=d[d.index.dayofweek<5]
for w,g in d.groupby(d.index.dayofweek):print('  day',w,round(g.x.corr(g.s),2),round(g.x.corr(g.p),2))
y=S['index dips'].copy();y.index=y.index-pd.Timedelta(days=1)
# move to previous trading day properly
td=spy.index;z=S['index dips'].copy();pos=td.searchsorted(z.index)-1;ok=pos>=0;z2=pd.Series(z.values[ok],index=td[pos[ok]]).groupby(level=0).sum()
def wkc(v,a='2015-09-26'):
    w=np.log1p(v).resample('W-FRI').sum();q=np.log(spy).resample('W-FRI').last().diff();e=pd.concat([w,q],axis=1).dropna().loc[a:];n=e.iloc[:,1]<=e.iloc[:,1].quantile(.1);u=(e-e.mean())/e.std();return round(e.iloc[:,0].corr(e.iloc[:,1]),2),round(u.iloc[:,0][n].mean(),2)
print('weekly link, panic z: filed',wkc(S['index dips']),'one calendar day earlier',wkc(y),'one trading day earlier',wkc(z2))
print(S['index dips'].loc['2020-03-06':'2020-03-20'].round(4).to_string());print(ds.loc['2020-03-05':'2020-03-20'].round(4).to_string())
print('index dips v each index, same date / previous trading date:')
for k in('ESF','NQF','GDAXI','FTSE','N225','HSI','AXJO'):
    q=np.log(yf(k)).diff().dropna();e=pd.concat([x.rename('x'),q.rename('a'),q.shift(1).rename('b')],axis=1).dropna();print('  ',k,round(e.x.corr(e.a),2),round(e.x.corr(e.b),2))
W2=W.copy();w=np.log1p(z2).resample('W-FRI').sum();W2['index dips']=w.reindex(W2.index)
for c,n in((LONG,'9 long'),(inc,'12')):print(n,'count filed',pr(W[c].dropna()),'dips one trading day earlier',pr(W2[c].dropna()))
