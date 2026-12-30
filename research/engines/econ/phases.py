"""Base rates of up / down / sideways phases for ECON.md. Descriptive only; data cut at 30 June 2025."""
import pandas as pd,numpy as np
D='/tmp/econ_lit/'
g=pd.read_csv(D+'gold_m.csv',parse_dates=['Date'],index_col=0).Price['1971-08':'2025-06']
b=pd.read_csv(D+'btc_d.csv',parse_dates=['time'],index_col=0).p[:'2025-06-30']
def swings(p,x):
    """alternate highs and lows: an up phase ends once price is x under its high, a down phase once price is x/(1-x) over its low. Returns turning dates and the day each was confirmed"""
    v=p.values;T=[];hi=lo=0;d=0
    for i in range(len(v)):
        if d>=0 and v[i]>=v[hi]:hi=i
        if d<=0 and v[i]<=v[lo]:lo=i
        if d>=0 and v[i]<=v[hi]*(1-x):
            T.append((p.index[hi],v[hi],p.index[i],'high'));d=-1;lo=i;continue
        if d<=0 and v[i]>=v[lo]/(1-x):
            T.append((p.index[lo],v[lo],p.index[i],'low'));d=1;hi=i
    return T
def show(n,p,x):
    T=swings(p,x);print('\n==',n,p.index[0].date(),p.index[-1].date(),'threshold',x,'turns',len(T));print('  start',round(p.iloc[0],2))
    for a,v,c,k in T:print('  ',k,a.date(),round(v,2),'confirmed',c.date(),'after',round((c-a).days/30.4,1),'months')
    R=[(q[3],(q[0]-r[0]).days/30.4,q[1]/r[1]-1) for r,q in zip(T,T[1:])]
    for k,l in(('high','up'),('low','down')):
        s=[z for z in R if z[0]==k]
        if s:print('  finished',l,len(s),'median months',round(np.median([z[1] for z in s]),1),'range',round(min(z[1] for z in s),1),round(max(z[1] for z in s),1),'median move',round(np.median([z[2] for z in s]),2))
    d=[(c-a).days/30.4 for a,v,c,k in T];print('  confirm delay median',round(np.median(d),1),'max',round(max(d),1))
def year(n,p,k,x):
    r=(p/p.shift(k)-1).dropna();print(n,'12-month change: up>',x,round((r>x).mean(),2),'down<-',x,round((r<-x).mean(),2),'between',round((abs(r)<=x).mean(),2),'n',len(r),'non-overlapping',len(p)//k)
show('gold monthly averages',g,.20);show('btc daily from 2013',b['2013':],.5);show('btc weekly',b['2013':].iloc[::7],.3)
year('gold',g,12,.10);year('btc',b,365,.30);year('btc since 2014',b['2013':],365,.30)
h=b/b.cummax()-1;print('btc days >50% under high',round((h['2013':]<-.5).mean(),2),'>20%',round((h['2013':]<-.2).mean(),2))
h=g/g.cummax()-1;print('gold months >20% under high',round((h<-.2).mean(),2),'>40%',round((h<-.4).mean(),2));z=h[h<0]
for a,e in(('1980-01','2001-04'),('2001-04','2011-08'),('2011-08','2015-12'),('2015-12','2025-06')):print(a,e,float(g.loc[a+'-01']),float(g.loc[e+'-01']),round(float(g.loc[e+'-01']/g.loc[a+'-01'])-1,3))
print('month above 1980-01 avg again',g['1981':][g['1981':]>g.loc['1980-01-01']].index[0],'above 2011 high',g['2012':][g['2012':]>g[:'2011-12'].max()].index[0])
# volatility persists, direction does not: non-overlapping months
def pers(n,p,k):
    r=np.log(p).diff().dropna();m=[r.iloc[i:i+k] for i in range(0,len(r)-k+1,k)];v=pd.Series([x.std() for x in m]);s=pd.Series([x.sum() for x in m]);print(n,'blocks',len(m),'corr of swing with next',round(v.corr(v.shift(),method='spearman'),2),'corr of return with next',round(s.corr(s.shift(),method='spearman'),2),'error about',round(len(m)**-.5,2))
G=pd.read_csv('/tmp/e8/raw/y_GLD.csv',index_col=0,parse_dates=True).close.dropna()[:'2025-06-30']
pers('btc since 2013, 30d',b['2013':],30);pers('btc since 2018',b['2018':],30);pers('GLD 21 sessions '+str(G.index[0].date()),G,21)

# efficiency: how many 90-day (gold 63-session) spans go nowhere, i.e. net move under one quarter of the path walked in weekly steps
def flat(n,p,k,w):
    q=np.log(p.values);z=np.array([abs(q[i+k]-q[i])/np.abs(np.diff(q[i:i+k+1:w])).sum() for i in range(0,len(q)-k,k)]);print(n,'spans',len(z),'going nowhere (<.25)',round((z<.25).mean(),2))
flat('btc 91d',b['2013':],91,7);flat('GLD 65 sessions',G,65,5)
f=pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv',parse_dates=['time'],index_col=0).last_funding_rate[:'2025-06-30']
t=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce')[:'2025-06-30']
for y in range(2020,2026):x=f[str(y)];print('funding %a year',y,round(x.sum()*100*365*3/len(x),1),'share of days negative',round((x.resample('D').sum()<0).mean(),2),'bill',round(t[str(y)].mean(),1))
