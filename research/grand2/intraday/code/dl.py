"""Download helpers. S3 listing and 1d klines for every USDT perpetual, through 2025-06."""
import requests,re,io,zipfile,sys,json,os,time
from concurrent.futures import ThreadPoolExecutor
D='/home/user/w/data/r2/intraday/'
S3='https://s3-ap-northeast-1.amazonaws.com/data.binance.vision'
BV='https://data.binance.vision/'
import threading
_l=threading.local()
def ses():
    if not hasattr(_l,'s'): _l.s=requests.Session()
    return _l.s
def get(u,n=5,**k):
    for i in range(n):
        try:
            r=ses().get(u,timeout=60,**k)
            if r.status_code==404: return None
            if r.status_code==200: return r.content
        except Exception as e: pass
        time.sleep(1+2*i)
    raise IOError(u)
def listing(prefix,delim='/'):
    out=[];marker=''
    while True:
        t=get(S3,params=dict(delimiter=delim,prefix=prefix,marker=marker)).decode()
        ks=re.findall(r'<Key>([^<]*)</Key>',t);ps=re.findall(r'<CommonPrefixes><Prefix>([^<]*)</Prefix>',t)
        out+=ks+ps
        if '<IsTruncated>true' not in t: return out
        m=re.search(r'<NextMarker>([^<]*)',t); marker=m.group(1) if m else max(ks+ps)
if __name__=='__main__':
    P='data/futures/um/monthly/klines/'
    syms=[p.split('/')[-2] for p in listing(P)]
    print(len(syms),'symbols')
    syms=[s for s in syms if 'USDT' in s and not re.search(r'USDT_\d{6}$',s)]
    print(len(syms),[s for s in syms if not s.endswith('USDT')])
    ex=ThreadPoolExecutor(24)
    L=list(ex.map(lambda s:[k for k in listing(P+s+'/1d/') if k.endswith('.zip') and k[-11:-4]<='2025-06'],syms))
    ks=sum(L,[]); print(len(ks),'files')
    json.dump(dict(zip(syms,[[k[-11:-4] for k in l] for l in L])),open(D+'listing_1d.json','w'))
    def f(k):
        z=zipfile.ZipFile(io.BytesIO(get(BV+k))); s=k.split('/')[-3]
        return ''.join(s+','+x+'\n' for x in z.read(z.namelist()[0]).decode().split('\n') if x and not x.startswith('open'))
    with open(D+'d1/all.csv','w') as fo:
        for i,t in enumerate(ex.map(f,ks)): fo.write(t)
