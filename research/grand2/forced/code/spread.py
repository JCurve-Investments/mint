"""Quoted half spread (bp) and money at the best bid around 5% five-minute falls in 2023 (bookTicker). Only spreads, no returns."""
import pandas as pd,numpy as np,urllib.request,io,zipfile,json
P='/home/user/w/data/r2/intraday/panel/';H=[]
for m in ('2023-06','2023-07','2023-08','2023-09','2023-10','2023-11','2023-12'):
    x=pd.read_parquet(P+m+'.parquet',columns=['ts','sym','low','close','rank']);x=x[x['rank']>0];x['d']=x.low/x.groupby('sym').close.shift(1)-1;H.append(x[x.d<-.0505])
H=pd.concat(H);H['day']=pd.to_datetime(H.ts).dt.strftime('%Y-%m-%d');print(H.day.value_counts().head(8).to_dict())
rng=np.random.default_rng(3);R=[]
for day in H.day.value_counts().index[:6]:
    g=H[H.day==day].drop_duplicates('sym');g=g.sample(min(7,len(g)),random_state=3)
    for s,ts in zip(g.sym,pd.to_datetime(g.ts)):
        u=f'https://data.binance.vision/data/futures/um/daily/bookTicker/{s}/{s}-bookTicker-{day}.zip'
        try: b=urllib.request.urlopen(u,timeout=60)
        except Exception as e: print('none',s,day);continue
        if int(b.headers['content-length'])>150e6: print('big',s);continue
        z=zipfile.ZipFile(io.BytesIO(b.read()));t0=ts.value//10**6;S=[]
        for ch in pd.read_csv(z.open(z.namelist()[0]),usecols=[1,2,3,4,6],chunksize=2_000_000):
            ch.columns=['bid','bq','ask','aq','ms'];ch=ch[(ch.ms>=t0-3600000)&(ch.ms<t0+15000000)]
            if len(ch): S.append(ch[(ch.ms//1000).diff(-1)!=0])
        if not S: continue
        S=pd.concat(S);h=((S.ask-S.bid)/(S.ask+S.bid)*1e4).values;q=(S.bid*S.bq).values;mi=(S.ms.values-t0)/60000
        for n,a,b2 in(('hour before',-60,0),('the 5 minutes',0,5),('5-15',5,15),('about 1 h',55,65),('about 4 h',235,245)):
            k=(mi>=a)&(mi<b2)
            if k.any(): R.append((day,s,n,h[k].mean(),np.quantile(h[k],.95),h[k].max(),np.median(q[k])))
r=pd.DataFrame(R,columns='day sym when half p95 max bestbid_usd'.split());r.to_csv('../out/crash_spreads.csv',index=False,float_format='%.3g')
print(r.groupby('when')[['half','p95','max','bestbid_usd']].agg(['median','mean']).round(1).to_string(),r.sym.nunique())
