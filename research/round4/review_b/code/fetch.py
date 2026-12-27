# Universe from the archive's own listing; hourly, mark-price hourly, daily klines and funding. Run: python3 fetch.py list|daily|event
import sys,os,re,io,zipfile,json,urllib.request,urllib.parse,time
from concurrent.futures import ThreadPoolExecutor
import pandas as pd, numpy as np
R='/tmp/e8/raw/r4_review_b/'; S='https://s3-ap-northeast-1.amazonaws.com/data.binance.vision'; B='https://data.binance.vision/'
CUT=pd.Timestamp('2025-07-01')
def get(u,n=4):
    for i in range(n):
        try: return urllib.request.urlopen(urllib.parse.quote(u,safe=':/?&=%'),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code==404: return None
            time.sleep(1+i)
        except Exception: time.sleep(1+i)
    raise RuntimeError(u)
def ls(p,delim=True):
    out=[];m=''
    while 1:
        x=get(f'{S}?prefix={p}&marker={m}'+('&delimiter=/' if delim else '')).decode()
        k=re.findall(r'<Prefix>([^<]+)</Prefix>',x)[1:] if delim else re.findall(r'<Key>([^<]+)</Key>',x)
        out+=k
        if '<IsTruncated>true' not in x or not k: return out
        m=k[-1]
def rd(u,cols):
    b=get(u)
    if b is None: return None
    z=zipfile.ZipFile(io.BytesIO(b)); t=z.read(z.namelist()[0]).decode()
    d=pd.read_csv(io.StringIO(t),header=None)
    if not str(d.iloc[0,0]).isdigit(): d=d.iloc[1:]
    d=d.iloc[:,:len(cols)]; d.columns=cols
    return d
K=['t','o','h','l','c','v','ct','qv','n','tb','tq','ig']
def kl(sym,ms,itv,kind='klines'):
    fr=[]
    for m in ms:
        d=rd(f'{B}data/futures/um/monthly/{kind}/{sym}/{itv}/{sym}-{itv}-{m}.zip',K)
        if d is not None: fr.append(d)
    if not fr: return None
    d=pd.concat(fr)[['t','o','h','l','c','qv','n']].apply(pd.to_numeric); d['t']=pd.to_datetime(d.t,unit='ms')
    d=d[d.t<CUT].drop_duplicates('t').sort_values('t'); d['s']=sym; return d
def fu(sym,ms):
    fr=[]
    for m in ms:
        d=rd(f'{B}data/futures/um/monthly/fundingRate/{sym}/{sym}-fundingRate-{m}.zip',['t','iv','f'])
        if d is not None: fr.append(d)
    if not fr: return None
    d=pd.concat(fr).apply(pd.to_numeric); d['t']=pd.to_datetime(d.t,unit='ms').dt.round('h'); d=d[d.t<CUT]; d['s']=sym; return d
if __name__=='__main__':
    a=sys.argv[1]
    if a=='list':
        M=ls('data/futures/um/monthly/klines/'); D=ls('data/futures/um/daily/klines/')
        sy=sorted({x.split('/')[-2] for x in M+D}); sy=[s for s in sy if s.endswith('USDT')]
        def months(s):
            f=[x for x in ls(f'data/futures/um/monthly/klines/{s}/1h/',False) if x.endswith('.zip')]
            g=[x for x in ls(f'data/futures/um/daily/klines/{s}/1h/',False) if x.endswith('.zip')] if not f else []
            return s,sorted(re.search(r'(\d{4}-\d\d)\.zip',x)[1] for x in f),len(g)
        with ThreadPoolExecutor(24) as p: r=list(p.map(months,sy))
        json.dump(r,open(R+'univ.json','w')); print(len(M),len(D),len(sy)); 
        print('only daily',[(s,g) for s,m,g in r if not m][:50])
    U=json.load(open(R+'univ.json')); U=[(s,[m for m in ms if m<'2025-07']) for s,ms,_ in U]; U=[u for u in U if u[1]]
    if a=='daily':
        with ThreadPoolExecutor(24) as p:
            k=[x for x in p.map(lambda u:kl(u[0],u[1],'1d'),U) if x is not None]
            f=[x for x in p.map(lambda u:fu(*u),U) if x is not None]
        pd.concat(k).to_parquet(R+'d1.parquet'); pd.concat(f).to_parquet(R+'fund.parquet'); print(len(k),len(f))
    if a=='event':
        with ThreadPoolExecutor(24) as p:
            k=[x for x in p.map(lambda u:kl(u[0],u[1][:5],'1h'),U) if x is not None]; pd.concat(k).to_parquet(R+'h1.parquet')
            k=[x for x in p.map(lambda u:kl(u[0],u[1][:3],'1h','markPriceKlines'),U) if x is not None]; pd.concat(k).to_parquet(R+'mk.parquet')
