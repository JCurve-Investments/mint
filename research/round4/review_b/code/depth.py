# capacity: Binance bookDepth on day 3 (the hours after entry) of 60 random contracts listed since 2023
import sys; sys.path.insert(0,'/home/user/mint/research/round4/review_b/code')
from fetch import *
B=pd.read_parquet(R+'ev2.parquet'); B=B[B.d0>='2023'].sample(60,random_state=5); o=[]
def one(r):
    day=(r.i+pd.Timedelta(days=1)); assert day<CUT; b=get(f'{B0}{r.s}/{r.s}-bookDepth-{day:%Y-%m-%d}.zip')
    if b is None: return None
    z=zipfile.ZipFile(io.BytesIO(b)); d=pd.read_csv(io.BytesIO(z.read(z.namelist()[0]))); d['timestamp']=pd.to_datetime(d.timestamp); d=d[d.timestamp<day+pd.Timedelta(hours=1)]
    p=d.percentage.astype(float).round(2); g=lambda q:d[p==q].notional.median(); return dict(s=r.s,b1=g(-1),b2=g(-2),b5=g(-5),a1=g(1),qv=r.qv)
B0='https://data.binance.vision/data/futures/um/daily/bookDepth/'
with ThreadPoolExecutor(12) as p: o=[x for x in p.map(one,list(B.itertuples())) if x]
T=pd.DataFrame(o); print(len(T),'contracts with depth; bids within 1/2/5% in $1000, 10th, median, 90th'); print((T[['b1','b2','b5','a1']]/1e3).quantile([.1,.25,.5,.9]).round(0)); print('volume $m',(T.qv/1e6).median())
for a in (1e5,1e6,1e7,3e7): x=a*.0025; print(f'account {a:,.0f}: stake {x:,.0f}, share of contracts where it is over 10% of bids within 1%:',(x>.1*T.b1).mean().round(2),'.5% stake',(2*x>.1*T.b1).mean().round(2))
