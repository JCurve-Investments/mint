"""Contract premium (1 min) and open interest (5 min) near every touched order, and real liquidations of coin-margined contracts on event days."""
from base import *
import glob
from concurrent.futures import ThreadPoolExecutor
E=pd.concat([pd.read_parquet(f,columns=['sym','ts','tx','m']).assign(k=os.path.basename(f)[0]) for f in sorted(glob.glob(R3+'evt/*'))]);E['d']=pd.to_datetime(E.ts,unit='ms').dt.strftime('%Y-%m-%d')
um=set(open(RUN+'futures.txt').read().split())
def con(s): return next((n for n in(s,'1000'+s,'1000000'+s,'1M'+s) if n in um),None)
def one(a):
    s,d,W=a;n=con(s)
    if n is None: return None
    O=[]
    b=fetch(f"{BASE}futures/um/daily/premiumIndexKlines/{n}/1m/{n}-1m-{d}.zip") if d>='2020' else None
    if b is not None:
        x=pd.read_csv(io.BytesIO(rows(b)),header=None,usecols=[0,1,4],names=['ms','o','prem'],engine='c') if 0 else pd.read_csv(io.BytesIO(rows(b)),header=None).iloc[:,[0,4]];x.columns=['ms','v'];k=np.zeros(len(x),bool)
        for lo,hi in W: k|=(x.ms>=lo-1800000)&(x.ms<=lo+900000)
        O.append(x[k].assign(w='prem'))
    b=fetch(f"{BASE}futures/um/daily/metrics/{n}/{n}-metrics-{d}.zip") if d>='2020-09' else None
    if b is not None:
        z=zipfile.ZipFile(io.BytesIO(b));x=pd.read_csv(z.open(z.namelist()[0]));x=pd.DataFrame(dict(ms=pd.to_datetime(x.create_time).values.astype('datetime64[ms]').astype('i8'),v=x.sum_open_interest));k=np.zeros(len(x),bool)
        for lo,hi in W: k|=(x.ms>=lo-5400000)&(x.ms<=lo+1800000)
        O.append(x[k].assign(w='oi'))
    return pd.concat(O).assign(sym=s) if O else None
J=[(s,d,list(zip(g.ts,g.tx))) for (s,d),g in E.groupby(['sym','d'])];print(len(J),flush=True)
with ThreadPoolExecutor(10) as ex: R=list(ex.map(one,J))
R=[r for r in R if r is not None and len(r)];pd.concat(R).drop_duplicates().to_parquet(D3+'aux.parquet');print('aux',len(R),time.strftime('%X'),flush=True)
P=[u[0] for u in json.load(open(D3+'uni3.json'))['d']['2024-01']];ds=sorted(d for d in E.d.unique() if '2023-06-25'<=d<='2024-10-14')
def liq(a):
    s,d=a;b=fetch(f"{BASE}futures/cm/daily/liquidationSnapshot/{s}/{s}-liquidationSnapshot-{d}.zip")
    if b is None: return None
    x=pd.read_csv(io.BytesIO(rows(b)),header=None).drop_duplicates();x=x.iloc[:,[0,1,6,9]];x.columns=['ms','side','px','q'];x['usd']=x.q*(100 if s.startswith('BTC') else 10);return x.assign(sym=s)[['ms','side','usd','sym']]
with ThreadPoolExecutor(10) as ex: L=[x for x in ex.map(liq,[(s,d) for s in P for d in ds]) if x is not None]
L=pd.concat(L);L.to_parquet(D3+'liq.parquet');print('liq',len(ds),'days',len(L),L.groupby('side').usd.sum())
