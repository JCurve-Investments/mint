import pandas as pd,numpy as np,sys; sys.path.insert(0,'review'); rng=np.random.default_rng(0); END=pd.Timestamp('2025-07-01')
G=pd.read_csv('base_gold.csv',index_col=0,parse_dates=True)
h=pd.read_excel('/tmp/bk/gld_holdings.xlsx',sheet_name='US GLD Historical Archive').iloc[:,[0,2]]; h.columns=['d','oz']; h['d']=pd.to_datetime(h.d,format='%d-%b-%Y',errors='coerce'); h=h[h.d<END].dropna(); oz=pd.to_numeric(h.set_index('d').oz,errors='coerce').dropna()
D=G.index[(G.index>='2020-01-24')&(G.index<END)]; gld=G.close.reindex(D); gold=gld/oz.shift(1).reindex(D,method='ffill')
def at(x,hh,stale=3):
    x=x.assign(e=x.t+pd.Timedelta(hours=1)); t=(pd.DatetimeIndex(D)+pd.Timedelta(hours=hh)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None); i=np.searchsorted(x.e.values,t.values.astype(x.e.values.dtype),'right')-1; age=(t.values-x.e.values[np.maximum(i,0)])/np.timedelta64(1,'h'); return pd.Series(np.where((i>=0)&(age<=stale),x.c.values[np.maximum(i,0)],np.nan),D)
x=pd.read_parquet('/tmp/bk/bfx/xaut.parquet'); x=x[x.v>0]; p16,p17=at(x,16),at(x,17); hd=G.held.reindex(D).fillna(0).values
def sig(m=60): z=np.log(p16/gold); return z-z.rolling(m,min_periods=30).median()
def run(g,th=.005,fee=.001,lag=0,T=20,fund=.0002):
    g=g.shift(lag).values; tk=np.log(p17.values); gl=np.log(gld.values); o=np.zeros(len(D)); s=0; tr=[]; miss=0
    for i in range(len(D)):
        ok=tk[i]==tk[i]
        if s and ok:   # mark from the last traded point
            r=w*((tk[i]-mt)-(gl[i]-mg)); o[i]+=r; tr[-1][2]+=r; mt,mg=tk[i],gl[i]
        if s and (g[i]>=0 or i-t0>=T or hd[i]==0):
            if ok: o[i]-=w*(fee+fund); tr[-1][2]-=w*(fee+fund); tr[-1][1]=i; s=0
            else: miss+=1
        elif not s and hd[i]>0 and g[i]<-th:
            if ok: s=1; t0=i; w=hd[i]; mt,mg=tk[i],gl[i]; o[i]-=w*(fee+fund); tr.append([i,i,-w*(fee+fund),w])
            else: miss+=1
    return pd.Series(o,D),tr,miss
def m(r): k=r.groupby(r.index.to_period('M')).sum(); return '%+.2f (%.2f)'%(25200*r.mean(),25200*k.std()*len(k)**.5/len(r))
g=sig(); f=g.first_valid_index(); A=slice(f,None); print('usable from',f.date(),'token price present',p17[A].notna().mean().round(3),'gap swing %.2f%%'%(100*g.std()),'under -.5%% on %.0f%% of days'%(100*(g[A]<-.005).mean()))
r,tr,ms=run(g); print('MAIN',m(r[A]),'| trades',len(tr),'won',np.mean([a[2]>0 for a in tr]).round(2),'mean %.2f%%'%(100*np.mean([a[2]/a[3] for a in tr])),'missed',ms)
print('before 12 Oct 2020',m(r[f:'2020-10-11']),'after',m(r['2020-10-12':]),'| to 2022',m(r[f:'2022']),'2023 on',m(r['2023':])); print('years',{k:round(100*v,2) for k,v in r.groupby(r.index.year).sum().items()})
for n,k in(('fee .20',dict(fee=.002)),('fee .25',dict(fee=.0025)),('fee .40',dict(fee=.004)),('day late',dict(lag=1)),('th .3',dict(th=.003)),('th .8',dict(th=.008)),('th 1.2',dict(th=.012))): print(n,m(run(g,**k)[0][A]),end=' | ')
print('\nmiddle 30',m(run(sig(30))[0][A]),'90',m(run(sig(90))[0][A])); z=[25200*run(pd.Series(np.roll(g.values,k),D))[0][A].mean() for k in range(60,len(D)-60,25)]; print('shifted copies mean %.2f swing %.2f best %.2f'%(np.mean(z),np.std(z),max(z)))
import os; c=os.getcwd(); os.chdir('review')
from s2rev import load,signal,run as rr
O=load('bin'); xp=signal(O); a,s,trp,_=rr(O,xp); os.chdir(c); print('gap link with PAXG',g.corr(xp.reindex(D)).round(2),'daily gains link',r.corr(a.reindex(D)).round(2)); inP=s.reindex(D).fillna(0).values>0; dec=xp.reindex(D)<-.005
n=[(D[t[0]].date(),round(100*t[2]/t[3],2)) for t in tr if not inP[t[0]:t[1]+1].any()]; print('trades with no PAXG trade at the time',len(n),'mean',np.mean([v for _,v in n]).round(2) if n else None,n)
print('entry prices when stale-free, dollar volume at 17h candle median',(x.v*x.c)[x.t.dt.hour.isin([20,21])].groupby(x.t.dt.year).median().round(0).to_dict())
r.to_csv('xaut_daily.csv')
print('\nS6'); F=pd.read_parquet('/tmp/bk/bfx/fusd_p2.parquet').set_index('t'); F=F.reindex(pd.date_range(F.index[0],F.index[-1])); B=pd.read_csv('base_btc.csv',index_col=0,parse_dates=True); T=pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; T=pd.to_numeric(T,errors='coerce')[:'2025-06-30'].reindex(F.index,method='ffill')/100/365
rate=F.c.ffill(limit=3); print('daily rate median %/yr',{y:round(36500*v,1) for y,v in rate.groupby(rate.index.year).median().items()},'missing',F.c.isna().mean().round(3)); q=(rate.clip(upper=rate.rolling(30,min_periods=5).median()*10).shift(1)*.85-T).dropna()
def mm(r): k=r.groupby(r.index.to_period('Q')).sum(); return '%+.2f (%.2f)'%(36500*r.mean(),36500*k.std()*len(k)**.5/len(r))
print('over T-bills: to 2021',mm(q[:'2021']),'exam 2022 on',mm(q['2022':]),'80% lent',mm((.8*(q+T)-.8*T)['2022':])); print({y:round(100*v,1) for y,v in q.groupby(q.index.year).sum().items()}); fl=np.minimum(rate,F.l.ffill(limit=3)).shift(1)*.85-T; print('at the day lowest rate, exam',mm(fl.dropna()['2022':]))
j=B.join(q.rename('q'),how='inner')['2018':]; e=j['2022':]; print('link with E1',j.q.corr(j.e1).round(3)); print({c:(round(36500*j.q[j[c].astype(bool)].mean(),1),round(36500*e.q[e[c].astype(bool)].mean(),1)) for c in('sideways','false','rally_decline')},'(since 2018, since 2022)')
# real fills: trades with the aggressor's side, first $1,000 (and $5,000) after 17:00, up to four hours
import requests,time,pickle
fn='/tmp/bk/bfx/fills.pkl'; C=pickle.load(open(fn,'rb')) if os.path.exists(fn) else {}
def tape(d):
    if d not in C:
        t=int(pd.Timestamp(d.date()).tz_localize('America/New_York').replace(hour=17).timestamp()*1000); 
        while 1:
            q=requests.get('https://api-pub.bitfinex.com/v2/trades/tXAUT:USD/hist',params=dict(start=t,end=t+4*3600000,limit=10000,sort=1),timeout=30)
            if q.status_code==429: time.sleep(15); continue
            break
        C[d]=q.json(); time.sleep(4.1)
    return C[d]
def fill(d,side,usd):
    got=val=0
    for _,ts,a,p in tape(d):
        if side*a>0: k=min(abs(a)*p,usd-val); val+=k; got+=k/p
        if val>=usd-1e-6: return val/got
    return np.nan
g0=g.values; print('\nreal fills, trades of the main form')
for usd in(1000,5000):
    R=[];miss=0
    for i,o,_,w in tr:
        a,b=fill(D[i],1,usd),fill(D[o],-1,usd)
        if a!=a or b!=b: miss+=1; continue
        R.append((D[i],w*(np.log(b/a)-np.log(gld.iloc[o]/gld.iloc[i])-.0024),w))
    q=pd.Series([x[1] for x in R],[x[0] for x in R]).reindex(D).fillna(0)[A] if R else pd.Series(0.,D)[A]; print(f'${usd}: filled {len(R)} of {len(tr)}, won {np.mean([x[1]>0 for x in R]):.2f}, mean %.2f%%, gain'%(100*np.mean([x[1]/x[2] for x in R])),m(q))
pickle.dump(C,open(fn,'wb'))
