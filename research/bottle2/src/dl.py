import re,sys,os,requests,concurrent.futures as cf
S=requests.Session(); a=requests.adapters.HTTPAdapter(pool_maxsize=32,max_retries=3); S.mount('https://',a)
L='https://s3-ap-northeast-1.amazonaws.com/data.binance.vision'
def ls(p,d=True):
    out=[]; m=''
    while 1:
        r=S.get(L,params=dict(delimiter='/',prefix=p,marker=m),timeout=60).text
        x=re.findall(r'<Prefix>([^<]+/)</Prefix>',r)[1:] if d else re.findall(r'<Key>([^<]+\.zip)</Key>',r)
        out+=x
        if '<IsTruncated>true' not in r or not x: return out
        m=re.findall(r'<NextMarker>([^<]+)',r)[0] if '<NextMarker>' in r else x[-1]
P='data/futures/um/monthly/klines/'
sy=[x.split('/')[-2] for x in ls(P)]; bad={'USDCUSDT','BTCDOMUSDT','DEFIUSDT','PAXGUSDT','XAUUSDT','FDUSDUSDT','TUSDUSDT','BUSDUSDT','FOOTBALLUSDT','BLUEBIRDUSDT','EURUSDT'}
sy=[s for s in sy if s.endswith('USDT') and s not in bad and '_' not in s]; print(len(sy),flush=True)
def keys(s): return [k for k in ls(f'{P}{s}/1h/',False) if '2020-01'<=k[-11:-4]<='2025-06']
def get(k):
    f='/tmp/bk/um/zip/'+k.split('/')[-1]
    if os.path.exists(f): return 1
    try:
        r=S.get('https://data.binance.vision/'+k,timeout=60)
        if r.ok: open(f,'wb').write(r.content); return 1
    except Exception as e: pass
    return 0
with cf.ThreadPoolExecutor(24) as ex:
    K=[k for x in ex.map(keys,sy) for k in x]; print(len(K),flush=True); print(sum(ex.map(get,K)),'done',flush=True)
