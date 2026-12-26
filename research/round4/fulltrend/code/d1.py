"""Pick the 30 crash days and fetch Binance minute bars (day before, day, day after) of the 100 leading pairs of the month before."""
from base4 import *; from base4 import _raw; import io,zipfile,urllib.request,urllib.error,re,time
from concurrent.futures import ThreadPoolExecutor
M=world(.03); r=ret(go(M,W(M))); e=(1+r[A:Z]).cumprod(); lev=e/np.maximum(e.cummax(),1)-1; f=_raw[A:Z]; f=f[f!=0].index
hr=(hh.l/hh.c.shift(1)-1); hr=hr.groupby(hr.index.floor('D')).min(); a=lev[f].sort_values().index[:15]; b=[d for d in hr.reindex(f).sort_values().index if d not in a][:15]; ADD=[pd.Timestamp(q) for q in('2024-03-05','2022-11-08','2024-04-12','2024-04-13','2024-12-09','2022-05-11','2020-12-23')]; DAYS=sorted(set(list(a)+b+ADD))   # ADD: after the first look, days where the assumed mark of the crash book would have set a figure
print(len(f),'crash days;',[str(d.date()) for d in DAYS])
STABLE=set('USDC BUSD TUSD PAX USDP USDS USDSB FDUSD DAI SUSD AEUR EURI XUSD USD1 BFUSD EUR GBP AUD BRL TRY RUB UAH NGN ZAR IDRT BIDR BKRW BVND VAI'.split()); ok=lambda s:s[:-4] not in STABLE and not(re.search(r'(UP|DOWN|BULL|BEAR)$',s[:-4]) and s[:-4] not in('JUP','SYRUP','SUPER'))
c=pd.read_parquet(RAW+'/income/coins.parquet',columns=['s','date','qv']); c['date']=pd.to_datetime(c.date); c=c[c.date<END]; c['m']=c.date.dt.to_period('M'); g=c.groupby(['m','s']).agg(q=('qv','sum'),n=('qv','size')); g=g[g.n>=20].q; U={d:[s for s in g[(d.to_period('M')-1)].sort_values(ascending=False).index if s.isascii() and ok(s)][:100] for d in DAYS}
need=sorted({(s,str((d+pd.Timedelta(days=k)).date())) for d in DAYS for s in U[d] for k in(-1,0,1) if d+pd.Timedelta(days=k)<END}); print(len(need),'files'); os.makedirs(ND+'m1',exist_ok=True)
def get(x):
    s,d=x; o=f'{ND}m1/{s}_{d}.npy'
    if os.path.exists(o): return 1
    for k in range(5):
        try: b=urllib.request.urlopen(f'https://data.binance.vision/data/spot/daily/klines/{s}/1m/{s}-1m-{d}.zip',timeout=40).read(); break
        except urllib.error.HTTPError as q:
            if q.code==404: return 0
        except Exception: pass
        time.sleep(1+k)
    else: return -1
    z=zipfile.ZipFile(io.BytesIO(b)); t=z.read(z.namelist()[0]).decode().splitlines(); t=t[1:] if not t[0][:1].isdigit() else t; a=np.array([[float(v) for v in l.split(',')[:6]] for l in t]); ts=a[:,0]/(1e6 if a[0,0]>1e14 else 1e3); i=((ts-pd.Timestamp(d).timestamp())//60).astype(int); O_=np.full((1440,5),np.nan,'f4'); k=(i>=0)&(i<1440); O_[i[k]]=a[k,1:6]; np.save(o,O_); return 1
with ThreadPoolExecutor(12) as ex: R=list(ex.map(get,need))
import collections; print(collections.Counter(R)); json.dump({str(d.date()):U[d] for d in DAYS},open(ND+'m1_universe.json','w'))
