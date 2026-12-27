"""Quoted spreads and tick sizes on 2023 bookTicker days; bookDepth for size."""
import io,zipfile,json,numpy as np,pandas as pd,sys
from dl import get,BV,D
U=json.load(open(D+'universe.json'))
rows=[]
days=['2023-06-14','2023-08-16','2023-11-08']
for day in days:
    m=day[:7]
    pick=[U[m][i][0] for i in (0,1,4,9,14,19,24,29,39,49,59,69,79,89,98) if i<len(U[m])]
    for s in pick:
        import requests
        u=BV+f'data/futures/um/daily/bookTicker/{s}/{s}-bookTicker-{day}.zip'
        h=requests.head(u,timeout=30)
        if h.status_code!=200: print('none',s,day);continue
        mb=int(h.headers['content-length'])/1e6
        if mb>260: print('big',s,mb);continue
        z=zipfile.ZipFile(io.BytesIO(get(u)));sm=0;W=0;sp=[];n=0;ticks=[]
        # time weighted: sample last quote of each second
        for ch in pd.read_csv(z.open(z.namelist()[0]),usecols=[1,3,6],header=0,names=['x0','bid','bq','ask','aq','tt','ev'] if False else None,chunksize=2_000_000):
            ch.columns=['bid','ask','ms'];g=ch[(ch.ms//1000).diff(-1)!=0];sp.append(((g.ask-g.bid)/(g.ask+g.bid)*2e4).to_numpy());ticks.append(((g.ask-g.bid)[g.ask>g.bid]).min());mid=(g.bid.iloc[-1])
        sp=np.concatenate(sp);rows.append(dict(sym=s,day=day,mb=mb,spread_bp=float(sp.mean()),med=float(np.median(sp)),p90=float(np.quantile(sp,.9)),tick_bp=float(min(ticks)/mid*1e4),secs=len(sp)))
        print(rows[-1],flush=True);pd.DataFrame(rows).to_csv(D+'bt/spreads.csv',index=False)
