# universe of every Binance USDT perpetual ever listed: monthly 1d files + funding, with first/last month
import re,sys,json;sys.path.insert(0,'/home/user/mint/research/grand2/forced2/code')
from common import fetch
from universe import ls
from concurrent.futures import ThreadPoolExecutor
B='https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix='
P=[];mk=''
while 1:
    x=fetch(B+'data/futures/um/monthly/klines/'+('&marker='+mk if mk else '')).decode();q=re.findall(r'<CommonPrefixes><Prefix>data/futures/um/monthly/klines/([^/]+)/</Prefix>',x);P+=q
    if '<IsTruncated>true' not in x: break
    m=re.findall(r'<NextMarker>([^<]+)',x);mk=m[0]
S=[s for s in P if s.endswith('USDT') and s.isascii()]
print(len(P),len(S))
with ThreadPoolExecutor(16) as ex: K=list(ex.map(lambda s:[k for k in ls(f'data/futures/um/monthly/klines/{s}/1d/') if k[-11:-4]<='2025-06'],S))
D={s:k for s,k in zip(S,K) if k};json.dump(D,open('um1d.json','w'));print(len(D),sum(map(len,D.values())));
import collections;print(sorted(collections.Counter(min(x[-11:-4] for x in v)[:4] for v in D.values()).items()))
