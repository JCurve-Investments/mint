"""Cleveland Fed nowcast path and Kalshi implied mean, strictly before the release day / the 8:25 close."""
import json,pandas as pd,numpy as np,calendar,time,collections,os
P='/home/user/w/data/r2/releases/'
def cle(days):
    """days: list of (release day 'YYYY-MM-DD'); month = the calendar month before. Returns last value and value 5 readings before, headline and core m/m"""
    d={}
    for x in json.load(open('/home/user/w/data/r2/cle_month.json')):
        y,m=map(int,x['chart']['subcaption'].split('-')); d[(y,m)]=x
    out=[]
    for r in days:
        R=pd.Timestamp(r); q=(R.replace(day=1)-pd.Timedelta(days=1)); x=d.get((q.year,q.month)); row={'day':r}
        if x:
            for s in x['dataset']:
                k={'CPI Inflation':'nc','Core CPI Inflation':'ncc'}.get(s['seriesname'])
                if not k: continue
                v=[]
                for z in s['data']:
                    if not z['value']: continue
                    mo,da=map(int,z['tooltext'].split('{br}')[1].split('/')); yr=q.year+(mo<q.month)
                    t=pd.Timestamp(yr,mo,da)
                    if t<R: v.append((t,float(z['value'])))
                v.sort()
                if v: row[k]=v[-1][1]; row[k+'5']=v[-6][1] if len(v)>5 else np.nan; row[k+'_age']=(R-v[-1][0]).days
        out.append(row)
    return pd.DataFrame(out)
def kal(series,step,lag_h=(0,24,120)):
    """implied mean from 'above K' prices: last hourly mid ending before close minus lag; monotone, tails one step wide"""
    m=json.load(open(P+f'kal/{series}.json')); c=json.load(open(P+f'kal/{series}_c.json')); ev=collections.defaultdict(list)
    for x in m:
        t=x['ticker']
        if '-T' in t and t in c and c[t]: ev[x['event_ticker']].append((float(t.rsplit('-T',1)[1]),x['close_time'],c[t]))
    out=[]
    for e,L in ev.items():
        ct=max(z[1] for z in L); T=calendar.timegm(time.strptime(ct[:19],'%Y-%m-%dT%H:%M:%S')); row={'ev':e,'close':ct}
        for h in lag_h:
            q=[]
            for K,_,cs in sorted(L,key=lambda z:z[0]):
                g=[z for z in cs if z['end_period_ts']<=T-h*3600+60]
                if not g: continue
                z=g[-1]; b=float(z['yes_bid']['close'] or 0); a=float(z['yes_ask']['close'] or 1); 
                if a-b>.4: continue
                q.append((K,(a+b)/2))
            if len(q)<3: continue
            K=np.array([z[0] for z in q]); p=np.minimum.accumulate(np.clip([z[1] for z in q],0,1)); 
            if p[0]<.6 or p[-1]>.4: continue
            row[f'k{h}']=K[0]+step/2*1-(1-p[0])*step+np.sum(p[1:]*np.diff(K))+p[-1]*step if False else float(K[0]*1+step*p[0]+np.sum(p[1:]*np.diff(K)) )   # published values sit on a step grid: P(X>K)
        out.append(row)
    return pd.DataFrame(out)
