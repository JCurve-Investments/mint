"""usage: fetch.py kind ; kinds: cmf cm1h um1h sp1h cmp spot1d  -> parquet per kind. One process, threads for waiting only."""
import sys,io,re,zipfile,requests,pandas as pd,numpy as np
from concurrent.futures import ThreadPoolExecutor
L='https://s3-ap-northeast-1.amazonaws.com/data.binance.vision'; V='https://data.binance.vision/'; S=requests.Session(); A=requests.adapters.HTTPAdapter(pool_maxsize=24,max_retries=4); S.mount('https://',A)
def ls(prefix,tag):
    o=[];m=''
    while True:
        t=S.get(L,params=dict(delimiter='/',prefix=prefix,marker=m),timeout=60).text; x=re.findall(r'<Key>([^<]*)',t) if tag=='k' else re.findall(r'<Prefix>([^<]*)',t)[1:]; o+=x
        if '<IsTruncated>true' not in t: return o
        n=re.findall(r'<NextMarker>([^<]*)',t); m=n[0] if n else x[-1]
def get(k):
    for a in range(4):
        try:
            r=S.get(V+k,timeout=60)
            if r.status_code==404: return None
            r.raise_for_status(); z=zipfile.ZipFile(io.BytesIO(r.content)); b=z.read(z.namelist()[0]); h=b[:1].isalpha(); d=pd.read_csv(io.BytesIO(b),header=0 if h else None); return d
        except Exception as e: err=e
    print('FAIL',k,err,flush=True)
kind=sys.argv[1]; C=[x.split('/')[-2] for x in ls('data/futures/cm/monthly/fundingRate/','p')]; base=[c.split('USD_')[0] for c in C]
root=dict(cmf='data/futures/cm/monthly/fundingRate/',cm1h='data/futures/cm/monthly/klines/',um1h='data/futures/um/monthly/klines/',sp1h='data/spot/monthly/klines/',cmp='data/futures/cm/monthly/premiumIndexKlines/',spot1d='data/spot/monthly/klines/')[kind]
if kind in('cmf','cm1h','cmp'): names=C
elif kind in('um1h','sp1h'): names=[b+'USDT' for b in base]
else: names=[x.split('/')[-2] for x in ls(root,'p')]; names=[n for n in names if n.endswith('USDT')]; print(len(names))
iv=dict(cmf='',spot1d='1d/').get(kind,'1h/')
with ThreadPoolExecutor(20) as ex:
    K=[k for x in ex.map(lambda n:ls(root+n+'/'+iv,'k'),names) for k in x if k.endswith('.zip')]; K=[k for k in K if k[-11:-4]<='2025-06']; print(kind,len(K),'files',flush=True)
    R=[]
    for k,d in zip(K,ex.map(get,K)):
        if d is None: continue
        s=k.split('/')[-1].split('-')[0]
        if kind=='cmf': d=d.iloc[:,[0,-1]]; d.columns=['t','f']; d['iv']=0
        else: d=d.iloc[:,[0,1,2,3,4,7 if 'c'!=kind[0] else 7]]; d.columns=['t','o','h','l','c','q']
        d.insert(0,'s',s); R.append(d)
D=pd.concat(R,ignore_index=True); D['t']=D.t.astype('int64'); D.loc[D.t>10**14,'t']//=1000; D['t']//=1000; D=D[D.t<pd.Timestamp('2025-07-01').value//10**9]; D['s']=D.s.astype('category')
D.to_parquet(f'/tmp/bk/structure/{kind}.parquet'); print(kind,D.shape,D.s.nunique(),pd.to_datetime(D.t.min(),unit='s'),pd.to_datetime(D.t.max(),unit='s'))
