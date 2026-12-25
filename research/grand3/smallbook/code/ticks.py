"""Every fill of form C and base in a dollar pair checked with public trades: dollars sold strictly below our bid in the fill minute. usage: ticks.py TAG"""
import sys,io,zipfile,subprocess,time,pandas as pd,numpy as np
from concurrent.futures import ThreadPoolExecutor
D='/home/user/w/data/r3/smallbook/';tag=sys.argv[1];r=pd.read_parquet(D+f'fills_{tag}.parquet');x=r[(r['mode']=='quote')].copy();x['pair']=x.sym.str[:-4]+x.q;x['day']=pd.to_datetime(x.t*60,unit='s').dt.strftime('%Y-%m-%d')
def one(g):
    (p,d),z=g;u=f'https://data.binance.vision/data/spot/daily/aggTrades/{p}/{p}-aggTrades-{d}.zip'
    for k in range(5):
        b=subprocess.run(['curl','-s','-m','90','-w','%{http_code}',u],capture_output=True).stdout
        if b[-3:]==b'404': return [(i,np.nan,np.nan,np.nan) for i in z.index]
        if b[-3:]==b'200': break
        time.sleep(1+k)
    else: return [(i,np.nan,np.nan,np.nan) for i in z.index]
    q=zipfile.ZipFile(io.BytesIO(b[:-3]));a=pd.read_csv(q.open(q.namelist()[0]),header=None,low_memory=False);a=a[pd.to_numeric(a[0],errors='coerce').notna()];t=a[5].astype('i8').values;t=t//1000 if t[0]>1e14 else t;pr=a[1].astype(float).values;n=a[2].astype(float).values*pr;s=a[6].astype(str).str.lower().values=='true';o=[]
    for i,w in z.iterrows():
        k=(t>=w.t*60000)&(t<w.t*60000+60000);late=(t>=w.t*60000+1000)&k;b=pr<w.limit*(1-1e-9);o.append((i,n[k&b&s].sum(),n[k&b].sum(),n[late&b&s].sum()))
    return o
with ThreadPoolExecutor(12) as ex: R=[y for z in ex.map(one,list(x.groupby(['pair','day']))) for y in z]
o=pd.DataFrame(R,columns=['i','sold','below','late']).set_index('i');x=x.join(o);x.to_parquet(D+f'ticks_{tag}.parquet')
c=x[x.form=='C'];A=10000
for n,z in x.groupby('form'): print(n,len(z),'no trade file',int(z.sold.isna().sum()),'any sold below',round((z.sold>0).mean(),3),'median sold',round(z.sold.median()),'$50 filled by half',round((.5*z.sold>=50).mean(),3),'net where sold',round(100*z.net[z.sold>0].mean(),2),'net without',round(100*z.net[~(z.sold>0)].mean(),2),'bar points',round((100*np.minimum(z.w*A,.5*z.flow)/A*z.net).sum(),2),'trade points',round((100*np.minimum(z.w*A,.5*z.sold.fillna(0))/A*z.net).sum(),2),'one second late',round((100*np.minimum(z.w*A,.5*z.late.fillna(0))/A*z.net).sum(),2))
